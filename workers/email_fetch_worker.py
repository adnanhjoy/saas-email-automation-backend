import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import async_session_factory
from repositories.email_account import EmailAccountRepository
from services.email import EmailService
from integrations.rabbitmq import init_rabbitmq, consume, QUEUE_EMAIL_FETCH


async def handle_email_fetch(data: dict):
    account_id = data.get("account_id")
    if not account_id:
        return
    async with async_session_factory() as session:
        service = EmailService(session)
        count = await service.fetch_and_store_emails(account_id)
        print(f"Fetched {count} emails for account {account_id}")


async def main():
    await init_rabbitmq()
    await consume(QUEUE_EMAIL_FETCH, handle_email_fetch)
    print(f"Email fetch worker listening on {QUEUE_EMAIL_FETCH}")
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
