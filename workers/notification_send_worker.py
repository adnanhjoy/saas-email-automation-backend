import asyncio
from services.notification import NotificationService
from integrations.rabbitmq import init_rabbitmq, consume, QUEUE_NOTIFICATION_SEND


async def handle_notification(data: dict):
    ntype = data.get("type")
    service = NotificationService()
    if ntype == "join_session":
        await service.send_join_session_email(
            to_email=data["to_email"],
            tour_name=data.get("tour_name", ""),
            location=data.get("location", ""),
            travel_date=data.get("travel_date", ""),
            join_link=data.get("join_link", ""),
        )
        print(f"Sent join session email to {data['to_email']}")
    elif ntype == "otp":
        await service.send_otp_email(
            to_email=data["to_email"],
            otp=data["otp"],
        )
        print(f"Sent OTP email to {data['to_email']}")
    elif ntype == "subscription_alert":
        await service.send_subscription_alert(
            to_email=data["to_email"],
            message=data.get("message", ""),
        )
        print(f"Sent subscription alert to {data['to_email']}")


async def main():
    await init_rabbitmq()
    await consume(QUEUE_NOTIFICATION_SEND, handle_notification)
    print(f"Notification send worker listening on {QUEUE_NOTIFICATION_SEND}")
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
