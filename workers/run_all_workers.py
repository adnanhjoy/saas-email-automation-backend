import asyncio
from integrations.rabbitmq import init_rabbitmq, consume
from integrations.rabbitmq import (
    QUEUE_EMAIL_FETCH, QUEUE_EMAIL_PROCESS,
    QUEUE_TRAVELER_CREATE, QUEUE_SESSION_CREATE, QUEUE_NOTIFICATION_SEND,
)
from workers.email_fetch_worker import handle_email_fetch
from workers.email_process_worker import handle_email_process
from workers.traveler_create_worker import handle_traveler_create
from workers.session_create_worker import handle_session_create
from workers.notification_send_worker import handle_notification


async def main():
    await init_rabbitmq()
    await asyncio.gather(
        consume(QUEUE_EMAIL_FETCH, handle_email_fetch),
        consume(QUEUE_EMAIL_PROCESS, handle_email_process),
        consume(QUEUE_TRAVELER_CREATE, handle_traveler_create),
        consume(QUEUE_SESSION_CREATE, handle_session_create),
        consume(QUEUE_NOTIFICATION_SEND, handle_notification),
    )
    print("All workers running. Waiting for messages...")
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
