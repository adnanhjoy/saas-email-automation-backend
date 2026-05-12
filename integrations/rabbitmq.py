import json
import asyncio
from typing import Callable, Awaitable, Any
from aio_pika import connect_robust, Message, IncomingMessage, ExchangeType
from aio_pika.abc import AbstractRobustConnection, AbstractChannel, AbstractQueue
from core.config import settings

connection: AbstractRobustConnection | None = None
channel: AbstractChannel | None = None

QUEUE_EMAIL_FETCH = "email.fetch"
QUEUE_EMAIL_PROCESS = "email.process"
QUEUE_TRAVELER_CREATE = "traveler.create"
QUEUE_SESSION_CREATE = "session.create"
QUEUE_NOTIFICATION_SEND = "notification.send"

QUEUES = [
    QUEUE_EMAIL_FETCH,
    QUEUE_EMAIL_PROCESS,
    QUEUE_TRAVELER_CREATE,
    QUEUE_SESSION_CREATE,
    QUEUE_NOTIFICATION_SEND,
]


async def init_rabbitmq():
    global connection, channel
    connection = await connect_robust(settings.RABBITMQ_URL)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=10)
    for queue_name in QUEUES:
        await channel.declare_queue(queue_name, durable=True)
    return connection


async def close_rabbitmq():
    global connection, channel
    if channel:
        await channel.close()
    if connection:
        await connection.close()


async def publish(queue_name: str, data: dict):
    if channel is None:
        raise RuntimeError("RabbitMQ channel not initialized")
    message = Message(
        body=json.dumps(data).encode(),
        delivery_mode=2,
        content_type="application/json",
    )
    await channel.default_exchange.publish(message, routing_key=queue_name)


async def consume(queue_name: str, callback: Callable[[dict], Awaitable[None]]):
    if channel is None:
        raise RuntimeError("RabbitMQ channel not initialized")
    queue = await channel.declare_queue(queue_name, durable=True)

    async def on_message(message: IncomingMessage):
        async with message.process():
            try:
                data = json.loads(message.body.decode())
                await callback(data)
            except Exception as e:
                print(f"Error processing message from {queue_name}: {e}")
                await message.reject(requeue=False)

    await queue.consume(on_message)
