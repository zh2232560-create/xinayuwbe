"""
user-service —— 用户中心
注册、登录、JWT、租户管理
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from common.config import DEBUG, PROJECT_NAME, USER_SERVICE_PORT
from common.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(title=f"{PROJECT_NAME} User Service", debug=DEBUG, lifespan=lifespan)

# 注册路由
from app.api.auth import router as auth_router
from app.api.tenant import router as tenant_router

app.include_router(auth_router, prefix="/api/v1/user", tags=["认证"])
app.include_router(tenant_router, prefix="/api/v1/user", tags=["租户"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=USER_SERVICE_PORT, reload=DEBUG)