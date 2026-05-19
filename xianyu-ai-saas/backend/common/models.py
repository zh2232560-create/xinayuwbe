"""
全局 SQLAlchemy ORM 模型定义
所有微服务共享的表结构
"""
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from common.database import Base


def _utcnow():
    return datetime.now(timezone.utc)


# ─── 租户 ────────────────────────────────────────────────
class Tenant(Base):
    __tablename__ = "tenant"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), comment="租户名称")
    plan_type: Mapped[str] = mapped_column(String(32), default="basic", comment="套餐类型")
    expire_time: Mapped[datetime] = mapped_column(DateTime, nullable=True, comment="到期时间")
    status: Mapped[str] = mapped_column(String(16), default="active", comment="状态")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    users = relationship("User", back_populates="tenant")
    shops = relationship("Shop", back_populates="tenant")
    subscriptions = relationship("Subscription", back_populates="tenant", uselist=False)


# ─── 用户 ────────────────────────────────────────────────
class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    email: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(256), comment="加密密码")
    role: Mapped[str] = mapped_column(String(32), default="staff", comment="owner/staff")
    status: Mapped[str] = mapped_column(String(16), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    tenant = relationship("Tenant", back_populates="users")


# ─── 店铺 ────────────────────────────────────────────────
class Shop(Base):
    __tablename__ = "shop"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    platform: Mapped[str] = mapped_column(String(32), default="xianyu", comment="平台")
    shop_name: Mapped[str] = mapped_column(String(128))
    cookie: Mapped[str] = mapped_column(Text, comment="加密后的 Cookie")
    proxy_ip: Mapped[str] = mapped_column(String(64), default="", comment="代理IP")
    status: Mapped[str] = mapped_column(String(16), default="active")
    last_login_time: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    tenant = relationship("Tenant", back_populates="shops")
    products = relationship("Product", back_populates="shop")
    orders = relationship("Order", back_populates="shop")
    chat_sessions = relationship("ChatSession", back_populates="shop")


# ─── 商品 ────────────────────────────────────────────────
class Product(Base):
    __tablename__ = "product"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shop.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(256))
    description: Mapped[str] = mapped_column(Text, default="")
    price: Mapped[float] = mapped_column(Float, default=0)
    stock: Mapped[int] = mapped_column(Integer, default=0, comment="虚拟库存")
    status: Mapped[str] = mapped_column(String(16), default="active")
    platform_product_id: Mapped[str] = mapped_column(String(128), default="", comment="平台商品ID")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    shop = relationship("Shop", back_populates="products")
    inventories = relationship("Inventory", back_populates="product")
    chat_sessions = relationship("ChatSession", back_populates="product")


# ─── 虚拟库存（卡密） ────────────────────────────────────
class Inventory(Base):
    __tablename__ = "inventory"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=False)
    content: Mapped[str] = mapped_column(Text, comment="卡密内容")
    status: Mapped[str] = mapped_column(String(16), default="unused", comment="unused/used")
    used_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    product = relationship("Product", back_populates="inventories")


# ─── 订单 ────────────────────────────────────────────────
class Order(Base):
    __tablename__ = "order"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shop.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=False)
    buyer_id: Mapped[str] = mapped_column(String(64), comment="平台买家ID")
    platform_order_id: Mapped[str] = mapped_column(String(128), default="", comment="平台订单号")
    amount: Mapped[float] = mapped_column(Float, default=0)
    status: Mapped[str] = mapped_column(String(32), default="pending", comment="pending/paid/shipped/refunding")
    pay_time: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    delivery_time: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    shop = relationship("Shop", back_populates="orders")


# ─── 聊天会话 ────────────────────────────────────────────
class ChatSession(Base):
    __tablename__ = "chat_session"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shop.id"), nullable=False)
    buyer_id: Mapped[str] = mapped_column(String(64), comment="平台买家ID")
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=True)
    platform_session_id: Mapped[str] = mapped_column(String(128), default="", comment="平台会话ID")
    last_message_time: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="active", comment="active/closed")
    need_human: Mapped[bool] = mapped_column(Boolean, default=False)
    risk_level: Mapped[str] = mapped_column(String(16), default="low")

    shop = relationship("Shop", back_populates="chat_sessions")
    product = relationship("Product", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session")


# ─── 聊天消息 ────────────────────────────────────────────
class ChatMessage(Base):
    __tablename__ = "chat_message"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("chat_session.id"), nullable=False)
    sender_type: Mapped[str] = mapped_column(String(16), comment="buyer/seller/ai")
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    session = relationship("ChatSession", back_populates="messages")


# ─── AI 调用日志 ─────────────────────────────────────────
class AILog(Base):
    __tablename__ = "ai_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    model: Mapped[str] = mapped_column(String(64))
    tokens: Mapped[int] = mapped_column(Integer, default=0)
    cost: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# ─── 套餐订阅 ────────────────────────────────────────────
class Subscription(Base):
    __tablename__ = "subscription"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False, unique=True)
    plan_type: Mapped[str] = mapped_column(String(32), default="basic")
    max_shops: Mapped[int] = mapped_column(Integer, default=1)
    max_messages: Mapped[int] = mapped_column(Integer, default=1000)
    max_tokens: Mapped[int] = mapped_column(Integer, default=100_000)
    expire_time: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    tenant = relationship("Tenant", back_populates="subscriptions")


# ─── 回复策略 ────────────────────────────────────────────
class ReplyStrategy(Base):
    __tablename__ = "reply_strategy"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    shop_id: Mapped[int] = mapped_column(ForeignKey("shop.id"), nullable=False)
    persona: Mapped[str] = mapped_column(Text, default="", comment="人设")
    min_price: Mapped[float] = mapped_column(Float, default=0, comment="最低售价")
    aggressive_level: Mapped[int] = mapped_column(Integer, default=3, comment="议价激进程度 1-5")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


# ─── 用量记录 ────────────────────────────────────────────
class UsageRecord(Base):
    __tablename__ = "usage_record"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenant.id"), nullable=False)
    ai_tokens: Mapped[int] = mapped_column(Integer, default=0)
    message_count: Mapped[int] = mapped_column(Integer, default=0)
    date: Mapped[str] = mapped_column(String(16), comment="日期 YYYY-MM-DD")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())