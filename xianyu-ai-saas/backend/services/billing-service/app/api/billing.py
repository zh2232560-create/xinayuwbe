"""
billing-service 计费与用量 API
"""
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user, require_admin
from common.database import get_session
from common.models import Subscription, Tenant, UsageRecord, AILog, ChatMessage

router = APIRouter()


PLAN_LIMITS = {
    "basic": {"shops": 1, "messages": 1000, "tokens": 100_000, "price": 0},
    "pro": {"shops": 5, "messages": 10_000, "tokens": 1_000_000, "price": 99},
    "enterprise": {"shops": 50, "messages": 100_000, "tokens": 10_000_000, "price": 499},
}


@router.post("/subscribe")
async def subscribe(
    plan_type: str,
    user: dict = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """订阅/变更套餐"""
    if plan_type not in PLAN_LIMITS:
        raise HTTPException(status_code=400, detail=f"不支持的套餐: {plan_type}")

    plan = PLAN_LIMITS[plan_type]
    expire_time = datetime.now(timezone.utc) + timedelta(days=30)

    # 查找或创建订阅
    result = await session.execute(
        select(Subscription).where(Subscription.tenant_id == user["tenant_id"])
    )
    sub = result.scalar_one_or_none()

    if sub:
        sub.plan_type = plan_type
        sub.max_shops = plan["shops"]
        sub.max_messages = plan["messages"]
        sub.max_tokens = plan["tokens"]
        sub.expire_time = expire_time
    else:
        sub = Subscription(
            tenant_id=user["tenant_id"],
            plan_type=plan_type,
            max_shops=plan["shops"],
            max_messages=plan["messages"],
            max_tokens=plan["tokens"],
            expire_time=expire_time,
        )
        session.add(sub)

    # 同步到 tenant
    tenant_result = await session.execute(
        select(Tenant).where(Tenant.id == user["tenant_id"])
    )
    tenant = tenant_result.scalar_one_or_none()
    if tenant:
        tenant.plan_type = plan_type
        tenant.expire_time = expire_time

    await session.flush()
    return {"ok": True, "data": {"plan_type": plan_type, "expire_time": expire_time.isoformat()}}


@router.get("/usage")
async def get_usage(
    days: int = 7,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取用量统计"""
    result = await session.execute(
        select(UsageRecord).where(
            UsageRecord.tenant_id == user["tenant_id"],
        ).order_by(UsageRecord.date.desc()).limit(days)
    )
    records = result.scalars().all()

    total_tokens = sum(r.ai_tokens or 0 for r in records)
    total_messages = sum(r.message_count or 0 for r in records)

    # 获取套餐限额
    sub_result = await session.execute(
        select(Subscription).where(Subscription.tenant_id == user["tenant_id"])
    )
    sub = sub_result.scalar_one_or_none()

    return {
        "ok": True,
        "data": {
            "total_tokens": total_tokens,
            "total_messages": total_messages,
            "plan_limits": {
                "max_tokens": sub.max_tokens if sub else 0,
                "max_messages": sub.max_messages if sub else 0,
            },
            "daily": [
                {
                    "date": r.date,
                    "ai_tokens": r.ai_tokens,
                    "message_count": r.message_count,
                }
                for r in records
            ],
        },
    }


@router.get("/subscription")
async def get_subscription(
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取当前订阅信息"""
    result = await session.execute(
        select(Subscription).where(Subscription.tenant_id == user["tenant_id"])
    )
    sub = result.scalar_one_or_none()
    if not sub:
        return {"ok": True, "data": None}
    return {
        "ok": True,
        "data": {
            "plan_type": sub.plan_type,
            "max_shops": sub.max_shops,
            "max_messages": sub.max_messages,
            "max_tokens": sub.max_tokens,
            "expire_time": sub.expire_time.isoformat() if sub.expire_time else None,
        },
    }