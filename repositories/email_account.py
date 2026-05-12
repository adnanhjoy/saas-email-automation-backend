from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.email_account import EmailAccount
from repositories.base import BaseRepository


class EmailAccountRepository(BaseRepository[EmailAccount]):
    def __init__(self, session: AsyncSession):
        super().__init__(EmailAccount, session)

    async def get_by_email(self, email: str) -> EmailAccount | None:
        result = await self.session.execute(
            select(EmailAccount).where(EmailAccount.email_address == email)
        )
        return result.scalar_one_or_none()

    async def list_active_by_organization(self, organization_id: int) -> list[EmailAccount]:
        return await self.list(organization_id=organization_id, is_active=True)
