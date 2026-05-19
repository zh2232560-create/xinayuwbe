"""
risk-service 风控检查 API
"""
import re

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user
from common.database import get_session
from common.models import ChatMessage, ChatSession

router = APIRouter()


# 敏感关键词
SENSITIVE_KEYWORDS = [
    "微信", "QQ", "电话", "手机", "私下交易",
    "外挂", "代练", "诈骗", "违法",
]

# 链接模式
URL_PATTERN = re.compile(r"https?://[^\s]+")


@router.post("/check-message")
async def check_message(
    content: str,
    session_id: int | None = None,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """检查消息是否包含风险"""
    risks = []

    # 关键词检查
    for kw in SENSITIVE_KEYWORDS:
        if kw in content:
            risks.append({"type": "sensitive_keyword", "keyword": kw})

    # 链接检查
    urls = URL_PATTERN.findall(content)
    for url in urls:
        risks.append({"type": "url", "url": url})

    # 是否包含攻击性内容（简单规则）
    if len(content) > 500:
        risks.append({"type": "long_message", "length": len(content)})

    risk_level = "high" if risks else "low"

    # 如果传了会话ID，更新会话风险等级
    if session_id:
        chat_result = await session.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.tenant_id == user["tenant_id"],
            )
        )
        chat = chat_result.scalar_one_or_none()
        if chat:
            if risk_level == "high":
                chat.risk_level = "high"
            elif chat.risk_level == "low":
                chat.risk_level = "low"

    await session.flush()

    return {
        "ok": True,
        "data": {
            "risk_level": risk_level,
            "risks": risks,
            "safe": len(risks) == 0,
        },
    }


@router.get("/sessions/risky")
async def list_risky_sessions(
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取高风险会话列表"""
    result = await session.execute(
        select(ChatSession).where(
            ChatSession.tenant_id == user["tenant_id"],
            ChatSession.risk_level == "high",
            ChatSession.status == "active",
        )
    )
    sessions = result.scalars().all()
    return {
        "ok": True,
        "data": [
            {
                "id": s.id,
                "shop_id": s.shop_id,
                "buyer_id": s.buyer_id,
                "risk_level": s.risk_level,
                "need_human": s.need_human,
            }
            for s in sessions
        ],
    }