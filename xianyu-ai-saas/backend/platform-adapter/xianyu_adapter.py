"""
闲鱼平台适配器
对接闲鱼开放平台 API 或 Web 协议
"""
import logging
from datetime import datetime, timezone

from platform_adapter.base_adapter import BasePlatformAdapter

logger = logging.getLogger(__name__)


class XianyuAdapter(BasePlatformAdapter):
    """闲鱼平台适配器实现"""

    def __init__(self, shop_id: int, cookie: str, proxy_ip: str = ""):
        self.shop_id = shop_id
        self.cookie = cookie
        self.proxy_ip = proxy_ip
        self._session = None

    async def login(self, cookie: str, proxy_ip: str = "") -> dict:
        """
        登录闲鱼
        实际对接时使用 selenium/playwright 扫码或 Cookie 登录
        """
        self.cookie = cookie or self.cookie
        self.proxy_ip = proxy_ip or self.proxy_ip
        # TODO: 调用 xianyu-openclaw 的 login 模块
        logger.info("闲鱼登录 shop_id=%s", self.shop_id)
        return {"ok": True, "shop_id": self.shop_id}

    async def get_orders(self, shop_id: int, page: int = 1) -> list[dict]:
        """获取订单列表"""
        # TODO: 调用闲鱼 API 获取订单
        return []

    async def get_messages(self, session_id: str) -> list[dict]:
        """获取消息"""
        return []

    async def send_message(self, session_id: str, content: str) -> bool:
        """发送消息"""
        logger.info("发送消息 session=%s content=%s", session_id, content[:50])
        return True

    async def deliver_product(self, order_id: str, card_content: str) -> bool:
        """发货"""
        logger.info("发货 order=%s card=%s", order_id, card_content[:20])
        return True

    async def get_product_info(self, product_id: str) -> dict:
        """获取商品信息"""
        return {"product_id": product_id}

    async def check_login_status(self) -> bool:
        """检查登录状态"""
        return True