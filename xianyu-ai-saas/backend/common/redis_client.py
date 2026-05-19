"""
Redis 客户端封装
支持：缓存、分布式锁、计数器、发布订阅
"""
import json
from contextlib import asynccontextmanager
from typing import Any, Optional

import redis.asyncio as aioredis

from common.config import REDIS_URL


class RedisClient:
    """Redis 操作封装"""

    def __init__(self, url: str = REDIS_URL):
        self._url = url
        self._client: Optional[aioredis.Redis] = None

    async def connect(self):
        if self._client is None:
            self._client = aioredis.from_url(self._url, decode_responses=True)

    async def close(self):
        if self._client:
            await self._client.close()
            self._client = None

    @property
    def client(self) -> aioredis.Redis:
        if self._client is None:
            raise RuntimeError("Redis 未连接，请先调用 connect()")
        return self._client

    # ─── 通用缓存 ────────────────────────────────────────
    async def get(self, key: str) -> Optional[str]:
        return await self.client.get(key)

    async def set(self, key: str, value: Any, expire: int = 300):
        await self.client.set(key, value, ex=expire)

    async def get_json(self, key: str) -> Optional[Any]:
        val = await self.get(key)
        return json.loads(val) if val else None

    async def set_json(self, key: str, value: Any, expire: int = 300):
        await self.set(key, json.dumps(value, ensure_ascii=False), expire)

    async def delete(self, key: str):
        await self.client.delete(key)

    # ─── 计数器 ──────────────────────────────────────────
    async def incr(self, key: str, amount: int = 1) -> int:
        return await self.client.incr(key, amount)

    async def decr(self, key: str, amount: int = 1) -> int:
        return await self.client.decr(key, amount)

    # ─── 分布式锁 ────────────────────────────────────────
    @asynccontextmanager
    async def lock(self, lock_key: str, expire: int = 10):
        """分布式锁上下文管理器"""
        lock = self.client.lock(f"lock:{lock_key}", timeout=expire)
        acquired = await lock.acquire(blocking=True, blocking_timeout=expire)
        if not acquired:
            raise TimeoutError(f"获取锁超时: {lock_key}")
        try:
            yield
        finally:
            await lock.release()

    # ─── 发布订阅 ────────────────────────────────────────
    async def publish(self, channel: str, message: Any):
        await self.client.publish(channel, json.dumps(message, ensure_ascii=False))


# 全局单例
redis_client = RedisClient()