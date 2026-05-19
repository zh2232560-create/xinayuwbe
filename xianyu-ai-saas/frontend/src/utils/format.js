import dayjs from 'dayjs'

export function formatDate(date) {
  return date ? dayjs(date).format('YYYY-MM-DD HH:mm:ss') : ''
}

export function formatShortDate(date) {
  return date ? dayjs(date).format('MM-DD HH:mm') : ''
}

export function formatPrice(price) {
  return `¥${Number(price).toFixed(2)}`
}

export function formatNumber(num) {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return String(num)
}

export function formatStatus(status) {
  const map = {
    active: '正常',
    inactive: '停用',
    deleted: '已删除',
    pending: '待付款',
    paid: '已付款',
    shipped: '已发货',
    refunding: '退款中',
    closed: '已关闭',
    low: '低风险',
    medium: '中风险',
    high: '高风险',
    unused: '未使用',
    used: '已使用',
  }
  return map[status] || status
}