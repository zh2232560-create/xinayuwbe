"""
全局配置管理
支持从环境变量 / .env 文件读取配置
"""
import os
from pathlib import Path
from typing import Optional


def _load_env_file(env_path: Optional[Path] = None):
    """加载 .env 文件（不覆盖已有环境变量）"""
    env_path = env_path or Path(__file__).parent.parent / ".env"
    if not env_path.exists():
        return
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip())


_load_env_file()

# ─── 项目基础 ─────────────────────────────────────────────
PROJECT_NAME: str = os.getenv("PROJECT_NAME", "xianyu-ai-saas")
DEBUG: bool = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes")

# ─── MySQL 数据库 ─────────────────────────────────────────
MYSQL_HOST: str = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT: int = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER: str = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "root")
MYSQL_DATABASE: str = os.getenv("MYSQL_DATABASE", "xianyu_saas")
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    f"mysql+aiomysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4",
)

# ─── Redis ────────────────────────────────────────────────
REDIS_HOST: str = os.getenv("REDIS_HOST", "127.0.0.1")
REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
REDIS_URL: str = os.getenv(
    "REDIS_URL",
    f"redis://{':' + REDIS_PASSWORD + '@' if REDIS_PASSWORD else ''}{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}",
)

# ─── RabbitMQ ────────────────────────────────────────────
RABBIT_HOST: str = os.getenv("RABBIT_HOST", "127.0.0.1")
RABBIT_PORT: int = int(os.getenv("RABBIT_PORT", "5672"))
RABBIT_USER: str = os.getenv("RABBIT_USER", "guest")
RABBIT_PASSWORD: str = os.getenv("RABBIT_PASSWORD", "guest")
RABBIT_URL: str = os.getenv(
    "RABBIT_URL",
    f"amqp://{RABBIT_USER}:{RABBIT_PASSWORD}@{RABBIT_HOST}:{RABBIT_PORT}/",
)

# ─── JWT ─────────────────────────────────────────────────
JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-me-in-production")
JWT_ALGORITHM: str = "HS256"
JWT_EXPIRE_HOURS: int = int(os.getenv("JWT_EXPIRE_HOURS", "24"))

# ─── 服务端口 ────────────────────────────────────────────
GATEWAY_PORT: int = int(os.getenv("GATEWAY_PORT", "8000"))
USER_SERVICE_PORT: int = int(os.getenv("USER_SERVICE_PORT", "8001"))
SHOP_SERVICE_PORT: int = int(os.getenv("SHOP_SERVICE_PORT", "8002"))
PRODUCT_SERVICE_PORT: int = int(os.getenv("PRODUCT_SERVICE_PORT", "8003"))
MESSAGE_SERVICE_PORT: int = int(os.getenv("MESSAGE_SERVICE_PORT", "8004"))
AI_SERVICE_PORT: int = int(os.getenv("AI_SERVICE_PORT", "8005"))
ORDER_SERVICE_PORT: int = int(os.getenv("ORDER_SERVICE_PORT", "8006"))
BILLING_SERVICE_PORT: int = int(os.getenv("BILLING_SERVICE_PORT", "8007"))
RISK_SERVICE_PORT: int = int(os.getenv("RISK_SERVICE_PORT", "8008"))

# ─── 消息队列 Routing Key ───────────────────────────────
MQ_EXCHANGE: str = "xianyu.direct"
MQ_QUEUE_MESSAGE: str = "xianyu.message.incoming"       # 消息服务 → AI
MQ_QUEUE_AI_REPLY: str = "xianyu.ai.reply"              # AI → 消息服务
MQ_QUEUE_ORDER: str = "xianyu.order.event"              # 订单事件
MQ_QUEUE_DELIVERY: str = "xianyu.order.delivery"        # 发货指令

# ─── 套餐定价 ───────────────────────────────────────────
PLANS = {
    "basic": {"shops": 1, "ai_tokens": 100_000, "price_monthly": 99},
    "pro": {"shops": 3, "ai_tokens": 500_000, "price_monthly": 299},
    "enterprise": {"shops": 999, "ai_tokens": 10_000_000, "price_monthly": 999},
}