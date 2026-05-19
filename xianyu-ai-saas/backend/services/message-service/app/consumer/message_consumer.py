"""
message-service MQ 消息消费者
从 RabbitMQ 消费平台消息并落库
"""
import asyncio
import json
import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.database import async_session_factory
from common.mq_client import MQClient
from common.config import RABBIT_URL, MQ_XIANYU_MESSAGE
from common.models import ChatMessage, ChatSession

logger = logging.getLogger(__name__)


async def handle_platform_message(data: dict):
    """处理平台消息：查找或创建会话，写入消息"""
    async with async_session_factory() as session:
        tenant_id = data["tenant_id"]
        shop_id = data["shop_id"]
        buyer_id = data["buyer_id"]

        # 查找已有会话
        result = await session.execute(
            select(ChatSession).where(
                ChatSession.tenant_id == tenant_id,
                ChatSession.shop_id == shop_id,
                ChatSession.buyer_id == buyer_id,
                ChatSession.status == "active",
            )
        )
        chat = result.scalar_one_or_none()
        if not chat:
            chat = ChatSession(
                tenant_id=tenant_id,
                shop_id=shop_id,
                buyer_id=buyer_id,
                platform_session_id=data.get("platform_session_id", ""),
                status="active",
            )
            session.add(chat)
            await session.flush()

        # 写入消息
        msg = ChatMessage(
            session_id=chat.id,
            sender_type=data.get("sender_type", "buyer"),
            content=data["content"],
        )
        session.add(msg)
        chat.last_message_time = datetime.now(timezone.utc)
        await session.commit()

        logger.info("消息处理完成 session=%s buyer=%s", chat.id, buyer_id)
        # 可在此发布到 AI 处理队列
        return chat.id


async def start_consumer():
    """启动 MQ 消费者"""
    mq = MQClient(RABBIT_URL)

    async def callback(data: dict):
        try:
            await handle_platform_message(data)
        except Exception as e:
            logger.exception("消息处理失败: %s", e)

    await mq.subscribe("message_consumer", MQ_XIANYU_MESSAGE, callback)
    logger.info("消息消费者已启动，等待平台消息...")
    # 保持运行
    await asyncio.Future()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(start_consumer())