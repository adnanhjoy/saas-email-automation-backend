from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from repositories.email_account import EmailAccountRepository
from repositories.email import EmailRepository
from integrations.gmail import fetch_emails_from_gmail, get_gmail_auth_url, exchange_gmail_code
from integrations.imap import IMAPClient
from integrations.rabbitmq import publish, QUEUE_EMAIL_PROCESS
from models.email_account import EmailAccount, AccountType
from core.exceptions import ConflictException, NotFoundException
from core.config import settings


class EmailService:
    def __init__(self, db: AsyncSession):
        self.account_repo = EmailAccountRepository(db)
        self.email_repo = EmailRepository(db)

    @staticmethod
    def get_gmail_auth_url() -> str:
        return get_gmail_auth_url()

    async def connect_gmail(self, organization_id: int, authorization_code: str) -> EmailAccount:
        token_json = await exchange_gmail_code(authorization_code)
        import json
        token_data = json.loads(token_json)
        email_address = token_data.get("email", "")

        existing = await self.account_repo.get_by_email(email_address)
        if existing:
            raise ConflictException("Email account already connected")

        account = await self.account_repo.create(
            organization_id=organization_id,
            email_address=email_address,
            account_type=AccountType.GMAIL,
            google_token=token_json,
        )
        return account

    async def connect_imap(
        self,
        organization_id: int,
        email_address: str,
        imap_host: str,
        imap_port: int,
        imap_username: str,
        imap_password: str,
    ) -> EmailAccount:
        existing = await self.account_repo.get_by_email(email_address)
        if existing:
            raise ConflictException("Email account already connected")

        account = await self.account_repo.create(
            organization_id=organization_id,
            email_address=email_address,
            account_type=AccountType.IMAP,
            imap_host=imap_host,
            imap_port=imap_port,
            imap_username=imap_username,
            imap_password=imap_password,
        )
        return account

    async def list_accounts(self, organization_id: int) -> list[EmailAccount]:
        return await self.account_repo.list_active_by_organization(organization_id)

    async def disconnect_account(self, account_id: int, organization_id: int) -> None:
        account = await self.account_repo.get_by_id(account_id)
        if not account or account.organization_id != organization_id:
            raise NotFoundException("Email account not found")
        await self.account_repo.update(account, is_active=False)

    async def fetch_and_store_emails(self, account_id: int) -> int:
        account = await self.account_repo.get_by_id(account_id)
        if not account:
            raise NotFoundException("Email account not found")

        raw_emails = []
        if account.account_type == AccountType.GMAIL:
            raw_emails = await fetch_emails_from_gmail(account.google_token)
        elif account.account_type == AccountType.IMAP:
            client = IMAPClient(
                host=account.imap_host,
                port=account.imap_port,
                username=account.imap_username,
                password=account.imap_password,
            )
            try:
                raw_emails = client.fetch_emails()
            finally:
                client.disconnect()

        stored = 0
        for raw in raw_emails:
            exists = await self.email_repo.get_by_message_id(account_id, raw["message_id"])
            if exists:
                continue
            from datetime import datetime
            received_at = None
            if raw.get("received_at"):
                try:
                    received_at = datetime.fromisoformat(raw["received_at"])
                except Exception:
                    pass
            await self.email_repo.create(
                account_id=account_id,
                message_id=raw["message_id"],
                subject=raw.get("subject"),
                sender=raw.get("sender"),
                recipients=raw.get("recipients"),
                body_text=raw.get("body_text"),
                body_html=raw.get("body_html"),
                received_at=received_at,
                raw_data=raw.get("raw_data"),
            )
            stored += 1
            await publish(QUEUE_EMAIL_PROCESS, {"email_id": raw.get("message_id")})

        await self.account_repo.update(account, last_synced_at=str(datetime.utcnow()))
        return stored

    async def list_emails(self, organization_id: int, skip: int = 0, limit: int = 100) -> list:
        return await self.email_repo.list_booking_emails(organization_id, skip, limit)
