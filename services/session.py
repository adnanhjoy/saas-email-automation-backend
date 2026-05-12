from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from typing import Optional
import secrets

from repositories.session import SessionRepository, SessionTravelerRepository
from repositories.traveler import TravelerRepository
from models.session import Session, SessionTraveler, SessionStatus
from models.traveler import Traveler
from integrations.rabbitmq import publish, QUEUE_NOTIFICATION_SEND
from core.exceptions import NotFoundException, ConflictException
from core.config import settings


class SessionService:
    def __init__(self, db: AsyncSession):
        self.session_repo = SessionRepository(db)
        self.st_repo = SessionTravelerRepository(db)
        self.traveler_repo = TravelerRepository(db)

    async def auto_create_session(
        self,
        organization_id: int,
        tour_name: str,
        location: Optional[str],
        travel_date: Optional[date],
        created_by: int,
        traveler_id: int,
    ) -> Session:
        existing = await self.session_repo.get_by_tour(organization_id, tour_name)
        if existing:
            await self._add_traveler_to_session(existing.id, traveler_id)
            return existing

        session = await self.session_repo.create(
            organization_id=organization_id,
            tour_name=tour_name,
            location=location,
            travel_date=travel_date,
            status=SessionStatus.HOLD,
            created_by=created_by,
        )
        await self._add_traveler_to_session(session.id, traveler_id)
        return session

    async def _add_traveler_to_session(self, session_id: int, traveler_id: int):
        link = await self.st_repo.create(
            session_id=session_id,
            traveler_id=traveler_id,
            join_token=secrets.token_urlsafe(32),
            has_joined=False,
        )
        return link

    async def activate_session(self, session_id: int, organization_id: int) -> Session:
        session = await self.session_repo.get_by_id(session_id)
        if not session or session.organization_id != organization_id:
            raise NotFoundException("Session not found")
        if session.status != SessionStatus.HOLD:
            raise ConflictException("Session is not in HOLD status")

        session = await self.session_repo.update(session, status=SessionStatus.ACTIVE)
        travelers = await self.st_repo.list_by_session(session_id)
        for st in travelers:
            traveler = await self.traveler_repo.get_by_id(st.traveler_id)
            if traveler and traveler.email:
                join_link = f"{settings.API_PREFIX}/sessions/join/{st.join_token}"
                await publish(QUEUE_NOTIFICATION_SEND, {
                    "type": "join_session",
                    "to_email": traveler.email,
                    "tour_name": session.tour_name,
                    "location": session.location,
                    "travel_date": str(session.travel_date) if session.travel_date else "",
                    "join_link": join_link,
                })
        return session

    async def update_status(self, session_id: int, organization_id: int, status: SessionStatus) -> Session:
        session = await self.session_repo.get_by_id(session_id)
        if not session or session.organization_id != organization_id:
            raise NotFoundException("Session not found")
        session = await self.session_repo.update(session, status=status)
        return session

    async def join_session(self, join_token: str) -> dict:
        st = await self.st_repo.get_by_token(join_token)
        if not st:
            raise NotFoundException("Invalid or expired join link")
        if st.has_joined:
            raise ConflictException("Already joined this session")
        st = await self.st_repo.update(st, has_joined=True)
        session = await self.session_repo.get_by_id(st.session_id)
        return {
            "message": "Successfully joined session",
            "session_id": session.id,
            "tour_name": session.tour_name,
        }

    async def list_sessions(self, organization_id: int, skip: int = 0, limit: int = 100) -> list[dict]:
        sessions = await self.session_repo.list_by_organization(organization_id, skip, limit)
        result = []
        for session in sessions:
            traveler_count = await self.session_repo.count_travelers(session.id)
            result.append({
                "id": session.id,
                "organization_id": session.organization_id,
                "tour_name": session.tour_name,
                "location": session.location,
                "travel_date": session.travel_date,
                "status": session.status.value,
                "traveler_count": traveler_count,
                "created_at": session.created_at,
                "updated_at": session.updated_at,
            })
        return result

    async def get_session_detail(self, session_id: int, organization_id: int) -> dict:
        session = await self.session_repo.get_by_id(session_id)
        if not session or session.organization_id != organization_id:
            raise NotFoundException("Session not found")
        links = await self.st_repo.list_by_session(session_id)
        travelers = []
        for link in links:
            t = await self.traveler_repo.get_by_id(link.traveler_id)
            travelers.append({
                "id": link.id,
                "traveler_id": link.traveler_id,
                "traveler_name": t.name if t else None,
                "traveler_email": t.email if t else None,
                "has_joined": link.has_joined,
            })
        return {
            "id": session.id,
            "tour_name": session.tour_name,
            "location": session.location,
            "travel_date": session.travel_date,
            "status": session.status.value,
            "travelers": travelers,
        }
