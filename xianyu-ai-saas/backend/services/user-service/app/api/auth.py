"""
user-service 认证 API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.hash import bcrypt

from common.auth import create_access_token, get_current_user
from common.database import get_session
from common.models import Tenant, User

router = APIRouter()


@router.post("/register")
async def register(email: str, password: str, tenant_name: str, session: AsyncSession = Depends(get_session)):
    """注册新租户 + 管理员账号"""
    # 检查邮箱是否已存在
    result = await session.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="邮箱已注册")

    # 创建租户
    tenant = Tenant(name=tenant_name, plan_type="basic", status="active")
    session.add(tenant)
    await session.flush()

    # 创建管理员用户
    user = User(
        tenant_id=tenant.id,
        email=email,
        password=bcrypt.hash(password),
        role="owner",
        status="active",
    )
    session.add(user)
    await session.flush()

    token = create_access_token(user.id, tenant.id, "owner")
    return {"ok": True, "data": {"user_id": user.id, "tenant_id": tenant.id, "token": token}}


@router.post("/login")
async def login(email: str, password: str, session: AsyncSession = Depends(get_session)):
    """登录"""
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user or not bcrypt.verify(password, user.password):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")

    token = create_access_token(user.id, user.tenant_id, user.role)
    return {"ok": True, "data": {"user_id": user.id, "tenant_id": user.tenant_id, "role": user.role, "token": token}}


@router.get("/me")
async def get_me(user: dict = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    """获取当前用户信息"""
    result = await session.execute(select(User).where(User.id == int(user["sub"])))
    db_user = result.scalar_one_or_none()
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {
        "ok": True,
        "data": {
            "id": db_user.id,
            "email": db_user.email,
            "role": db_user.role,
            "tenant_id": db_user.tenant_id,
            "status": db_user.status,
        },
    }