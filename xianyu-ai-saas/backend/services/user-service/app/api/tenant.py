"""
user-service 租户管理 API
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.auth import get_current_user, require_admin
from common.database import get_session
from common.models import Tenant, User

router = APIRouter()


@router.get("/tenant")
async def get_tenant(
    user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """获取租户信息"""
    result = await session.execute(select(Tenant).where(Tenant.id == user["tenant_id"]))
    tenant = result.scalar_one_or_none()
    if not tenant:
        return {"ok": False, "error": "租户不存在"}
    return {
        "ok": True,
        "data": {
            "id": tenant.id,
            "name": tenant.name,
            "plan_type": tenant.plan_type,
            "expire_time": tenant.expire_time.isoformat() if tenant.expire_time else None,
            "status": tenant.status,
        },
    }


@router.get("/users")
async def list_users(
    user: dict = Depends(require_admin),
    session: AsyncSession = Depends(get_session),
):
    """列出租户下所有用户"""
    result = await session.execute(
        select(User).where(User.tenant_id == user["tenant_id"])
    )
    users = result.scalars().all()
    return {
        "ok": True,
        "data": [
            {"id": u.id, "email": u.email, "role": u.role, "status": u.status}
            for u in users
        ],
    }