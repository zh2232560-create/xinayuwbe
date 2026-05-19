"""
RabbitMQ 客户端封装
提供消息发布 & 消费的基础设施
"""
import json
import asyncio
from contextlib import asynccontextmanager
from typing import Any, Awaitable, Callable, Optional

import aio_pika
from aio_pika import ExchangeType, Message, RobustConnection

from common.config import RABBIT_URL, MQ_EXCHANGE


class MQClient:
    """RabbitMQ 操作封装"""

    def __init__(self, url: str = RABBIT_URL):
        self._url = url
        self._connection: Optional[RobustConnection] = None
        self._channel: Optional[aio_pika.Channel] = None
        self._exchange: Optional[aio_pika.Exchange] = None

    async def connect(self):
        if self._connection is None or self._connection.is_closed:
            self._connection = await aio_pika.connect_robust(self._url)
            self._channel = await self._connection.channel()
            self._exchange = await self._channel.declare_exchange(
                MQ_EXCHANGE, ExchangeType.DIRECT, durable=True,
            )

    async def close(self):
        if self._connection and not self._connection.is_closed:
            await self._connection.close()

    async def publish(self, routing_key: str, data: Any, priority: int = 0):
        """发布消息到指定 routing_key"""
        await self.connect()
        message = Message(
            body=json.dumps(data, ensure_ascii=False).encode("utf-8"),
            delivery_mode=2,  # 持久化
            priority=priority,
        )
        await self._exchange.publish(message, routing_key)

    async def subscribe(
        self,
        queue_name: str,
        routing_key: str,
        callback: Callable[[dict[str, Any]], Awaitable[None]],
        prefetch_count: int = 10,
    ):
        """订阅队列，callback 接收反序列化后的 dict"""
        await self.connect()
        queue = await self._channel.declare_queue(queue_name, durable=True)
        await queue.bind(self._exchange, routing_key)
        await self._channel.set_qos(prefetch_count=prefetch_count)

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    try:
                        data = json.loads(message.body.decode("utf-8"))
                        await callback(data)
                    except Exception as e:
                        # 记录失败，但不重回队列避免死循环
                        print(f"[MQ] 处理消息失败: {e}")


# 全局单例
mq_client = MQClient()