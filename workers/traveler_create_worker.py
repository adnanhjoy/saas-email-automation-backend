import asyncio
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import async_session_factory
from repositories.email import EmailRepository
from repositories.email_account import EmailAccountRepository
from services.traveler import TravelerService
from integrations.rabbitmq import init_rabbitmq, consume, QUEUE_TRAVELER_CREATE, publish, QUEUE_SESSION_CREATE


async def handle_traveler_create(data: dict):
    email_id = data.get("email_id")
    organization_id = data.get("organization_id")
    sender = data.get("sender", "")

    if not email_id or not organization_id:
        async with async_session_factory() as session:
            email_repo = EmailRepository(session)
            email = await email_repo.get_by_id(email_id)
            if not email:
                return
            account_repo = EmailAccountRepository(session)
            account = await account_repo.get_by_id(email.account_id)
            if account:
                organization_id = account.organization_id

    if not organization_id:
        return

    async with async_session_factory() as session:
        service = TravelerService(session)
        travel_date = None
        if data.get("travel_date"):
            try:
                if isinstance(data["travel_date"], str):
                    travel_date = datetime.fromisoformat(data["travel_date"]).date()
            except Exception:
                pass

        traveler = await service.create_traveler_from_email(
            email_id=email_id,
            organization_id=organization_id,
            name=data.get("traveler_name"),
            traveler_email=data.get("traveler_email") or sender,
            tour_name=data.get("tour_name"),
            location=data.get("location"),
            travel_date=travel_date,
            booking_id=data.get("booking_id"),
        )
        print(f"Created traveler {traveler.id} from email {email_id}")

        await publish(QUEUE_SESSION_CREATE, {
            "traveler_id": traveler.id,
            "organization_id": organization_id,
            "tour_name": traveler.tour_name,
            "location": traveler.location,
            "travel_date": str(traveler.travel_date) if traveler.travel_date else None,
        })


async def main():
    await init_rabbitmq()
    await consume(QUEUE_TRAVELER_CREATE, handle_traveler_create)
    print(f"Traveler create worker listening on {QUEUE_TRAVELER_CREATE}")
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
