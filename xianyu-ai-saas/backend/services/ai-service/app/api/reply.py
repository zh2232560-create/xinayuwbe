"""
ai-service AI 回复 API
包含上下文构建、模型调用、策略融合
"""
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user
from common.database import get_session
from common.models import (
    AILog,
    ChatMessage,
    ChatSession,
    Product,
    ReplyStrategy,
    Shop,
    UsageRecord,
)

logger = logging.getLogger(__name__)

router = APIRouter()


def _build_prompt(strategy: ReplyStrategy | None, product: Product | None, history: list[dict]) -> str:
    """构建发给 LLM 的 prompt"""
    system_parts = ["你是一个闲鱼卖家客服助手，请用友好专业的态度回复买家。"]
    if strategy and strategy.persona:
        system_parts.append(f"你的人设：{strategy.persona}")
    system_parts.append("回复规则：")
    system_parts.append("- 保持简短自然，不要太冗长")
    system_parts.append("- 不要主动提价格，除非买家问")
    if strategy:
        system_parts.append(f"- 最低可接受价格：{strategy.min_price}元")
        level_desc = {1: "绝不降价", 2: "最多降5%", 3: "灵活议价", 4: "较大让步", 5: "底价成交"}
        system_parts.append(f"- 议价策略：{level_desc.get(strategy.aggressive_level, '灵活议价')}")
    if product:
        system_parts.append(f"- 商品名称：{product.title}")
        system_parts.append(f"- 商品描述：{product.description}")
        system_parts.append(f"- 售价：{product.price}元")

    messages = [{"role": "system", "content": "\n".join(system_parts)}]
    for h in history[-10:]:  # 取最近10条
        role = "user" if h["sender_type"] == "buyer" else "assistant"
        messages.append({"role": role, "content": h["content"]})
    return messages


@router.post("/reply/{session_id}")
async def ai_reply(
    session_id: int,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """
    AI 自动回复指定会话的最新买家消息
    如果 already_called=True，表示已在 MQ 消费者中调用
    """
    # 获取会话
    chat_result = await session.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.tenant_id == user["tenant_id"],
        )
    )
    chat = chat_result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail="会话不存在")

    if chat.need_human:
        return {"ok": False, "error": "已标记为需要人工接待，AI不回复"}

    # 获取策略
    strategy_result = await session.execute(
        select(ReplyStrategy).where(
            ReplyStrategy.shop_id == chat.shop_id,
            ReplyStrategy.tenant_id == user["tenant_id"],
        )
    )
    strategy = strategy_result.scalar_one_or_none()

    # 获取商品
    product = None
    if chat.product_id:
        prod_result = await session.execute(
            select(Product).where(Product.id == chat.product_id)
        )
        product = prod_result.scalar_one_or_none()

    # 获取最近消息
    history_result = await session.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.desc())
        .limit(20)
    )
    history_rows = list(reversed(history_result.scalars().all()))
    history = [{"sender_type": m.sender_type, "content": m.content} for m in history_rows]

    # 构建 prompt
    messages = _build_prompt(strategy, product, history)

    # ---- 调用 LLM ----
    # 实际使用时替换为真实的 API 调用（OpenAI / DeepSeek 等）
    reply_text = "亲，这个价格已经很优惠了哦～"  # 模拟回复

    # ---- 记录用量 ----
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    token_estimate = sum(len(m["content"]) for m in messages) + len(reply_text)
    cost_estimate = round(token_estimate * 0.002 / 1000, 6)

    ai_log = AILog(
        tenant_id=user["tenant_id"],
        model="deepseek-v3",
        tokens=token_estimate,
        cost=cost_estimate,
    )
    session.add(ai_log)

    # 更新用量记录
    usage_result = await session.execute(
        select(UsageRecord).where(
            UsageRecord.tenant_id == user["tenant_id"],
            UsageRecord.date == date_str,
        )
    )
    usage = usage_result.scalar_one_or_none()
    if not usage:
        usage = UsageRecord(tenant_id=user["tenant_id"], date=date_str)
        session.add(usage)
    usage.ai_tokens = (usage.ai_tokens or 0) + token_estimate

    # 保存AI回复
    reply_msg = ChatMessage(
        session_id=session_id,
        sender_type="ai",
        content=reply_text,
    )
    session.add(reply_msg)
    chat.last_message_time = now
    await session.commit()

    return {
        "ok": True,
        "data": {
            "reply": reply_text,
            "tokens": token_estimate,
            "cost": cost_estimate,
        },
    }