"""
平台适配器 —— 抽象基类
定义所有平台接入的统一接口
"""
from abc import ABC, abstractmethod


class BasePlatformAdapter(ABC):
    """平台适配器基类"""

    @abstractmethod
    async def login(self, cookie: str, proxy_ip: str = "") -> dict:
        """登录平台，返回登录状态"""
        ...

    @abstractmethod
    async def get_orders(self, shop_id: int, page: int = 1) -> list[dict]:
        """获取订单列表"""
        ...

    @abstractmethod
    async def get_messages(self, session_id: str) -> list[dict]:
        """获取会话消息"""
        ...

    @abstractmethod
    async def send_message(self, session_id: str, content: str) -> bool:
        """发送消息"""
        ...

    @abstractmethod
    async def deliver_product(self, order_id: str, card_content: str) -> bool:
        """发货（虚拟商品）"""
        ...

    @abstractmethod
    async def get_product_info(self, product_id: str) -> dict:
        """获取商品信息"""
        ...

    @abstractmethod
    async def check_login_status(self) -> bool:
        """检查登录是否有效"""
        ...