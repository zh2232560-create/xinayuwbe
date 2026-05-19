"""
order-service 订单管理 API
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user
from common.database import get_session
from common.models import Inventory, Order, Product

router = APIRouter()


@router.get("/orders")
async def list_orders(
    shop_id: int | None = None,
    status: str | None = None,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取订单列表"""
    query = select(Order).where(Order.tenant_id == user["tenant_id"])
    if shop_id:
        query = query.where(Order.shop_id == shop_id)
    if status:
        query = query.where(Order.status == status)
    query = query.order_by(Order.created_at.desc())

    result = await session.execute(query)
    orders = result.scalars().all()
    return {
        "ok": True,
        "data": [
            {
                "id": o.id,
                "shop_id": o.shop_id,
                "product_id": o.product_id,
                "buyer_id": o.buyer_id,
                "amount": o.amount,
                "status": o.status,
                "pay_time": o.pay_time.isoformat() if o.pay_time else None,
                "delivery_time": o.delivery_time.isoformat() if o.delivery_time else None,
                "created_at": o.created_at.isoformat(),
            }
            for o in orders
        ],
    }


@router.post("/orders/{order_id}/deliver")
async def deliver_order(
    order_id: int,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """发货（自动匹配卡密）"""
    result = await session.execute(
        select(Order).where(
            Order.id == order_id,
            Order.tenant_id == user["tenant_id"],
        )
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != "paid":
        raise HTTPException(status_code=400, detail=f"当前状态 {order.status} 不可发货")

    # 找一张未使用的卡密
    inv_result = await session.execute(
        select(Inventory).where(
            Inventory.product_id == order.product_id,
            Inventory.status == "unused",
        ).limit(1)
    )
    inv = inv_result.scalar_one_or_none()
    if not inv:
        raise HTTPException(status_code=400, detail="库存不足，无法发货")

    inv.status = "used"
    inv.used_at = datetime.now(timezone.utc)
    order.status = "shipped"
    order.delivery_time = datetime.now(timezone.utc)
    await session.flush()

    return {
        "ok": True,
        "data": {
            "order_id": order.id,
            "status": "shipped",
            "card_content": inv.content,
        },
    }


@router.post("/orders/{order_id}/status")
async def update_order_status(
    order_id: int,
    status: str,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """更新订单状态（从平台同步）"""
    result = await session.execute(
        select(Order).where(
            Order.id == order_id,
            Order.tenant_id == user["tenant_id"],
        )
    )
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    order.status = status
    if status == "paid" and not order.pay_time:
        order.pay_time = datetime.now(timezone.utc)
    await session.flush()
    return {"ok": True, "data": {"order_id": order_id, "status": status}}