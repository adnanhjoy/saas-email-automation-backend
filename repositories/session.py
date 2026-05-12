from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.session import Session, SessionTraveler, SessionStatus
from repositories.base import BaseRepository


class SessionRepository(BaseRepository[Session]):
    def __init__(self, session: AsyncSession):
        super().__init__(Session, session)

    async def list_by_organization(self, organization_id: int, skip: int = 0, limit: int = 100) -> list[Session]:
        return await self.list(organization_id=organization_id, skip=skip, limit=limit)

    async def get_by_tour(self, organization_id: int, tour_name: str) -> Session | None:
        result = await self.session.execute(
            select(Session).where(
                Session.organization_id == organization_id,
                Session.tour_name == tour_name,
            )
        )
        return result.scalar_one_or_none()

    async def count_travelers(self, session_id: int) -> int:
        result = await self.session.execute(
            select(SessionTraveler).where(SessionTraveler.session_id == session_id)
        )
        return len(result.scalars().all())


class SessionTravelerRepository(BaseRepository[SessionTraveler]):
    def __init__(self, session: AsyncSession):
        super().__init__(SessionTraveler, session)

    async def get_by_token(self, token: str) -> SessionTraveler | None:
        result = await self.session.execute(
            select(SessionTraveler).where(SessionTraveler.join_token == token)
        )
        return result.scalar_one_or_none()

    async def list_by_session(self, session_id: int) -> list[SessionTraveler]:
        result = await self.session.execute(
            select(SessionTraveler).where(SessionTraveler.session_id == session_id)
        )
        return list(result.scalars().all())
