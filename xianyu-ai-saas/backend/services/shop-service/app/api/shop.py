"""
shop-service 店铺管理 API
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user
from common.database import get_session
from common.models import Shop, Subscription

router = APIRouter()


@router.get("/shops")
async def list_shops(
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取店铺列表"""
    result = await session.execute(
        select(Shop).where(Shop.tenant_id == user["tenant_id"])
    )
    shops = result.scalars().all()
    return {
        "ok": True,
        "data": [
            {
                "id": s.id,
                "shop_name": s.shop_name,
                "platform": s.platform,
                "proxy_ip": s.proxy_ip,
                "status": s.status,
                "last_login_time": s.last_login_time.isoformat() if s.last_login_time else None,
                "created_at": s.created_at.isoformat(),
            }
            for s in shops
        ],
    }


@router.post("/shops")
async def bind_shop(
    shop_name: str,
    cookie: str,
    platform: str = "xianyu",
    proxy_ip: str = "",
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """绑定新店铺（检查套餐上限）"""
    # 检查套餐店铺上限
    sub_result = await session.execute(
        select(Subscription).where(Subscription.tenant_id == user["tenant_id"])
    )
    sub = sub_result.scalar_one_or_none()
    if not sub:
        raise HTTPException(status_code=400, detail="请先购买套餐")

    shop_result = await session.execute(
        select(Shop).where(Shop.tenant_id == user["tenant_id"])
    )
    existing = shop_result.scalars().all()
    if len(existing) >= sub.max_shops:
        raise HTTPException(status_code=400, detail=f"套餐最多绑定 {sub.max_shops} 个店铺")

    shop = Shop(
        tenant_id=user["tenant_id"],
        shop_name=shop_name,
        cookie=cookie,
        platform=platform,
        proxy_ip=proxy_ip,
        status="active",
    )
    session.add(shop)
    await session.flush()

    return {"ok": True, "data": {"id": shop.id, "shop_name": shop.shop_name}}


@router.delete("/shops/{shop_id}")
async def unbind_shop(
    shop_id: int,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """解绑店铺"""
    result = await session.execute(
        select(Shop).where(Shop.id == shop_id, Shop.tenant_id == user["tenant_id"])
    )
    shop = result.scalar_one_or_none()
    if not shop:
        raise HTTPException(status_code=404, detail="店铺不存在")
    shop.status = "deleted"
    await session.flush()
    return {"ok": True, "data": {"id": shop_id, "status": "deleted"}}