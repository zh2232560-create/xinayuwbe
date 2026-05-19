"""
billing-service —— 计费与用量
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI

from common.config import DEBUG, PROJECT_NAME, BILLING_SERVICE_PORT
from common.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(title=f"{PROJECT_NAME} Billing Service", debug=DEBUG, lifespan=lifespan)

from app.api.billing import router as billing_router
app.include_router(billing_router, prefix="/api/v1/billing", tags=["计费"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=BILLING_SERVICE_PORT, reload=DEBUG)