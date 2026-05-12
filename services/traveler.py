from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from typing import Optional

from repositories.traveler import TravelerRepository
from repositories.email import EmailRepository
from models.email import Email
from core.exceptions import NotFoundException


class TravelerService:
    def __init__(self, db: AsyncSession):
        self.traveler_repo = TravelerRepository(db)
        self.email_repo = EmailRepository(db)

    async def create_traveler_from_email(
        self,
        email_id: int,
        organization_id: int,
        name: Optional[str],
        traveler_email: Optional[str],
        tour_name: Optional[str],
        location: Optional[str],
        travel_date: Optional[date],
        booking_id: Optional[str],
    ):
        email = await self.email_repo.get_by_id(email_id)
        if not email:
            raise NotFoundException("Email not found")

        traveler = await self.traveler_repo.create(
            email_id=email_id,
            organization_id=organization_id,
            name=name,
            email=traveler_email,
            tour_name=tour_name,
            location=location,
            travel_date=travel_date,
            booking_id=booking_id,
        )
        await self.email_repo.update(email, is_booking=True, is_processed=True)
        return traveler

    async def list_travelers(self, organization_id: int, skip: int = 0, limit: int = 100) -> list:
        return await self.traveler_repo.list_by_organization(organization_id, skip, limit)

    async def get_traveler(self, traveler_id: int) -> dict:
        traveler = await self.traveler_repo.get_by_id(traveler_id)
        if not traveler:
            raise NotFoundException("Traveler not found")
        return {
            "id": traveler.id,
            "email_id": traveler.email_id,
            "organization_id": traveler.organization_id,
            "name": traveler.name,
            "email": traveler.email,
            "tour_name": traveler.tour_name,
            "location": traveler.location,
            "travel_date": traveler.travel_date,
            "booking_id": traveler.booking_id,
            "is_processed": traveler.is_processed,
            "created_at": traveler.created_at,
            "updated_at": traveler.updated_at,
        }
