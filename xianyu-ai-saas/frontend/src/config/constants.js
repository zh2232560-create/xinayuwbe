// 订单状态
export const ORDER_STATUS = {
  pending: '待付款',
  paid: '已付款',
  shipped: '已发货',
  refunding: '退款中',
  closed: '已关闭',
}

// 商品状态
export const PRODUCT_STATUS = {
  active: '在售',
  inactive: '下架',
}

// 会话状态
export const SESSION_STATUS = {
  active: '进行中',
  closed: '已结束',
}

// 消息发送者类型
export const SENDER_TYPE = {
  buyer: '买家',
  seller: '卖家',
  ai: 'AI',
  system: '系统',
}

// 风险等级
export const RISK_LEVEL = {
  low: '低风险',
  medium: '中风险',
  high: '高风险',
}

// 套餐类型
export const PLAN_TYPES = {
  free: '免费版',
  basic: '基础版',
  pro: '专业版',
  enterprise: '企业版',
}

// 平台类型
export const PLATFORM_TYPES = {
  xianyu: '闲鱼',
  taobao: '淘宝',
}