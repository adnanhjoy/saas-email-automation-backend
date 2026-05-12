import asyncio
from db.session import async_session_factory
from repositories.email import EmailRepository
from repositories.email_account import EmailAccountRepository
from services.email_parser import EmailParserService
from integrations.rabbitmq import init_rabbitmq, consume, QUEUE_EMAIL_PROCESS, publish, QUEUE_TRAVELER_CREATE


async def handle_email_process(data: dict):
    async with async_session_factory() as session:
        email_repo = EmailRepository(session)
        account_repo = EmailAccountRepository(session)
        parser = EmailParserService()

        emails = await email_repo.list_all_unprocessed(limit=50)
        for email in emails:
            if email.is_processed:
                continue
            subject = email.subject or ""
            body = email.body_text or email.body_html or ""
            is_booking = parser.is_booking_email(subject, body)
            if is_booking:
                account = await account_repo.get_by_id(email.account_id)
                org_id = account.organization_id if account else None
                booking_data = parser.extract_booking_data(subject, body)
                await publish(QUEUE_TRAVELER_CREATE, {
                    "email_id": email.id,
                    "organization_id": org_id,
                    "sender": email.sender,
                    **booking_data,
                })
            email = await email_repo.update(email, is_booking=is_booking, is_processed=True)
            print(f"Processed email {email.id}: booking={is_booking}")


async def main():
    await init_rabbitmq()
    await consume(QUEUE_EMAIL_PROCESS, handle_email_process)
    print(f"Email process worker listening on {QUEUE_EMAIL_PROCESS}")
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
