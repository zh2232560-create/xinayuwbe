"""
message-service 消息 API
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user
from common.database import get_session
from common.models import ChatMessage, ChatSession

router = APIRouter()


@router.get("/sessions/{session_id}/messages")
async def list_messages(
    session_id: int,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取会话消息历史"""
    chat_result = await session.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.tenant_id == user["tenant_id"],
        )
    )
    if not chat_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="会话不存在")

    result = await session.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
    )
    messages = result.scalars().all()
    return {
        "ok": True,
        "data": [
            {
                "id": m.id,
                "sender_type": m.sender_type,
                "content": m.content,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
    }


@router.post("/sessions/{session_id}/messages")
async def send_message(
    session_id: int,
    content: str,
    sender_type: str = "seller",
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """发送消息（人工回复）"""
    chat_result = await session.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.tenant_id == user["tenant_id"],
        )
    )
    chat = chat_result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail="会话不存在")

    msg = ChatMessage(
        session_id=session_id,
        sender_type=sender_type,
        content=content,
    )
    session.add(msg)
    chat.last_message_time = datetime.now(timezone.utc)
    await session.flush()
    return {"ok": True, "data": {"message_id": msg.id, "sender_type": sender_type}}