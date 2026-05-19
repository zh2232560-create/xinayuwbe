"""
message-service —— 消息服务
管理聊天会话、消息收发、MQ消费
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI

from common.config import DEBUG, PROJECT_NAME, MESSAGE_SERVICE_PORT
from common.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(title=f"{PROJECT_NAME} Message Service", debug=DEBUG, lifespan=lifespan)

from app.api.session import router as session_router
from app.api.message import router as message_router
app.include_router(session_router, prefix="/api/v1/message", tags=["会话"])
app.include_router(message_router, prefix="/api/v1/message", tags=["消息"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=MESSAGE_SERVICE_PORT, reload=DEBUG)