"""
ai-service —— AI 智能回复服务
模型调用、智能回复、成本控制
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI

from common.config import DEBUG, PROJECT_NAME, AI_SERVICE_PORT
from common.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(title=f"{PROJECT_NAME} AI Service", debug=DEBUG, lifespan=lifespan)

from app.api.reply import router as reply_router
app.include_router(reply_router, prefix="/api/v1/ai", tags=["AI回复"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=AI_SERVICE_PORT, reload=DEBUG)