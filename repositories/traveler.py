from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.traveler import Traveler
from repositories.base import BaseRepository


class TravelerRepository(BaseRepository[Traveler]):
    def __init__(self, session: AsyncSession):
        super().__init__(Traveler, session)

    async def list_by_organization(self, organization_id: int, skip: int = 0, limit: int = 100) -> list[Traveler]:
        return await self.list(organization_id=organization_id, skip=skip, limit=limit)

    async def list_by_tour(self, organization_id: int, tour_name: str) -> list[Traveler]:
        result = await self.session.execute(
            select(Traveler).where(
                Traveler.organization_id == organization_id,
                Traveler.tour_name == tour_name,
            )
        )
        return list(result.scalars().all())
