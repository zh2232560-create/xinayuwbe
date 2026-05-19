"""
message-service 会话管理 API
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user
from common.database import get_session
from common.models import ChatSession, Shop

router = APIRouter()


@router.get("/sessions")
async def list_sessions(
    shop_id: int | None = None,
    status: str | None = None,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取会话列表"""
    query = (
        select(ChatSession)
        .where(ChatSession.tenant_id == user["tenant_id"])
        .order_by(ChatSession.last_message_time.desc().nullslast())
    )
    if shop_id:
        query = query.where(ChatSession.shop_id == shop_id)
    if status:
        query = query.where(ChatSession.status == status)

    result = await session.execute(query)
    sessions = result.scalars().all()
    return {
        "ok": True,
        "data": [
            {
                "id": s.id,
                "shop_id": s.shop_id,
                "buyer_id": s.buyer_id,
                "status": s.status,
                "need_human": s.need_human,
                "risk_level": s.risk_level,
                "last_message_time": s.last_message_time.isoformat() if s.last_message_time else None,
            }
            for s in sessions
        ],
    }


@router.post("/sessions/{session_id}:mark-human")
async def mark_human(
    session_id: int,
    need_human: bool = True,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """标记需要人工接待"""
    result = await session.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.tenant_id == user["tenant_id"],
        )
    )
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail="会话不存在")
    chat.need_human = need_human
    await session.flush()
    return {"ok": True, "data": {"session_id": session_id, "need_human": need_human}}