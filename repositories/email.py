from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.email import Email
from repositories.base import BaseRepository


class EmailRepository(BaseRepository[Email]):
    def __init__(self, session: AsyncSession):
        super().__init__(Email, session)

    async def get_by_message_id(self, account_id: int, message_id: str) -> Email | None:
        result = await self.session.execute(
            select(Email).where(
                Email.account_id == account_id,
                Email.message_id == message_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_unprocessed(self, account_id: int, limit: int = 50) -> list[Email]:
        result = await self.session.execute(
            select(Email).where(
                Email.account_id == account_id,
                Email.is_processed == False,
            ).limit(limit)
        )
        return list(result.scalars().all())

    async def list_all_unprocessed(self, limit: int = 100) -> list[Email]:
        result = await self.session.execute(
            select(Email).where(Email.is_processed == False).limit(limit)
        )
        return list(result.scalars().all())

    async def list_booking_emails(self, organization_id: int, skip: int = 0, limit: int = 100) -> list[Email]:
        from models.email_account import EmailAccount
        result = await self.session.execute(
            select(Email)
            .join(EmailAccount, Email.account_id == EmailAccount.id)
            .where(
                EmailAccount.organization_id == organization_id,
                Email.is_booking == True,
            )
            .offset(skip).limit(limit)
            .order_by(Email.received_at.desc())
        )
        return list(result.scalars().all())
