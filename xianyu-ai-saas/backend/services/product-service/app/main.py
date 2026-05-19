"""
product-service —— 商品管理
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI

from common.config import DEBUG, PROJECT_NAME, PRODUCT_SERVICE_PORT
from common.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(title=f"{PROJECT_NAME} Product Service", debug=DEBUG, lifespan=lifespan)

from app.api.product import router as product_router
app.include_router(product_router, prefix="/api/v1/product", tags=["商品"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=PRODUCT_SERVICE_PORT, reload=DEBUG)