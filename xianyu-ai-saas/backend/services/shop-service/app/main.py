"""
shop-service —— 店铺管理
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI

from common.config import DEBUG, PROJECT_NAME, SHOP_SERVICE_PORT
from common.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(title=f"{PROJECT_NAME} Shop Service", debug=DEBUG, lifespan=lifespan)

from app.api.shop import router as shop_router
app.include_router(shop_router, prefix="/api/v1/shop", tags=["店铺"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=SHOP_SERVICE_PORT, reload=DEBUG)