"""
product-service 商品管理 API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user
from common.database import get_session
from common.models import Inventory, Product, Shop

router = APIRouter()


@router.get("/products")
async def list_products(
    shop_id: int | None = None,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取商品列表"""
    query = select(Product).where(Product.tenant_id == user["tenant_id"])
    if shop_id:
        query = query.where(Product.shop_id == shop_id)
    result = await session.execute(query)
    products = result.scalars().all()
    return {
        "ok": True,
        "data": [
            {
                "id": p.id,
                "shop_id": p.shop_id,
                "title": p.title,
                "price": p.price,
                "stock": p.stock,
                "status": p.status,
                "created_at": p.created_at.isoformat(),
            }
            for p in products
        ],
    }


@router.post("/products")
async def create_product(
    shop_id: int,
    title: str,
    price: float,
    description: str = "",
    stock: int = 0,
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """创建商品"""
    # 验证店铺归属
    shop_result = await session.execute(
        select(Shop).where(Shop.id == shop_id, Shop.tenant_id == user["tenant_id"])
    )
    if not shop_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="店铺不存在")

    product = Product(
        tenant_id=user["tenant_id"],
        shop_id=shop_id,
        title=title,
        description=description,
        price=price,
        stock=stock,
        status="active",
    )
    session.add(product)
    await session.flush()
    return {"ok": True, "data": {"id": product.id, "title": product.title}}


@router.post("/products/{product_id}/inventory")
async def add_inventory(
    product_id: int,
    contents: list[str],
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """添加卡密库存"""
    product_result = await session.execute(
        select(Product).where(Product.id == product_id, Product.tenant_id == user["tenant_id"])
    )
    product = product_result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")

    for content in contents:
        inv = Inventory(product_id=product_id, content=content, status="unused")
        session.add(inv)
    product.stock = product.stock + len(contents)
    await session.flush()
    return {"ok": True, "data": {"added": len(contents), "total_stock": product.stock}}


@router.get("/products/{product_id}/inventory")
async def list_inventory(
    product_id: int,
    status: str = "unused",
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """查看库存列表"""
    result = await session.execute(
        select(Inventory).where(
            Inventory.product_id == product_id,
            Inventory.status == status,
        )
    )
    items = result.scalars().all()
    return {
        "ok": True,
        "data": [{"id": i.id, "content": i.content, "status": i.status} for i in items],
    }