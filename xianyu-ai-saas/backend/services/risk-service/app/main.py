"""
risk-service —— 风控服务
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI

from common.config import DEBUG, PROJECT_NAME, RISK_SERVICE_PORT
from common.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(title=f"{PROJECT_NAME} Risk Service", debug=DEBUG, lifespan=lifespan)

from app.api.risk import router as risk_router
app.include_router(risk_router, prefix="/api/v1/risk", tags=["风控"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=RISK_SERVICE_PORT, reload=DEBUG)