import asyncio
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import async_session_factory
from services.session import SessionService
from integrations.rabbitmq import init_rabbitmq, consume, QUEUE_SESSION_CREATE


async def handle_session_create(data: dict):
    traveler_id = data.get("traveler_id")
    organization_id = data.get("organization_id")
    tour_name = data.get("tour_name")
    location = data.get("location")
    travel_date_str = data.get("travel_date")

    if not all([traveler_id, organization_id, tour_name]):
        return

    travel_date = None
    if travel_date_str:
        try:
            travel_date = datetime.fromisoformat(travel_date_str).date()
        except Exception:
            pass

    async with async_session_factory() as session:
        service = SessionService(session)
        sess = await service.auto_create_session(
            organization_id=organization_id,
            tour_name=tour_name,
            location=location,
            travel_date=travel_date,
            created_by=0,
            traveler_id=traveler_id,
        )
        print(f"Session {sess.id} for '{tour_name}' (traveler {traveler_id})")


async def main():
    await init_rabbitmq()
    await consume(QUEUE_SESSION_CREATE, handle_session_create)
    print(f"Session create worker listening on {QUEUE_SESSION_CREATE}")
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
