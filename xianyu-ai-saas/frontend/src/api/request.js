import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
})

// 请求拦截器 —— 自动带 Token
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    const data = response.data
    if (data.ok === false) {
      ElMessage.error(data.error || '请求失败')
      return Promise.reject(new Error(data.error))
    }
    return data
  },
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    ElMessage.error(error.response?.data?.error || error.message || '网络错误')
    return Promise.reject(error)
  },
)

export default request

// ─── API 封装 ─────────────────────────────
export const getTenant = () => request.get('/api/v1/user/tenant')
export const getSubscription = () => request.get('/api/v1/billing/subscription')
export const getShops = () => request.get('/api/v1/shop/shops')
export const bindShop = (shopName, cookie, platform, proxyIp) =>
  request.post('/api/v1/shop/shops', { shop_name: shopName, cookie, platform, proxy_ip: proxyIp })
export const unbindShop = (id) => request.delete(`/api/v1/shop/shops/${id}`)
export const getProducts = (shopId) =>
  request.get('/api/v1/product/products', { params: { shop_id: shopId } })
export const createProduct = (data) => request.post('/api/v1/product/products', data)
export const deleteProduct = (id) => request.delete(`/api/v1/product/products/${id}`)
export const getSessions = (params) =>
  request.get('/api/v1/message/sessions', { params })
export const getMessages = (sessionId) =>
  request.get(`/api/v1/message/sessions/${sessionId}/messages`)
export const sendMessage = (sessionId, content) =>
  request.post(`/api/v1/message/sessions/${sessionId}/messages`, { content })
export const aiReply = (sessionId) =>
  request.post(`/api/v1/ai/reply/${sessionId}`)
export const getOrders = (params) =>
  request.get('/api/v1/order/orders', { params })
export const deliverOrder = (orderId) =>
  request.post(`/api/v1/order/orders/${orderId}/deliver`)
export const getUsage = (days) =>
  request.get('/api/v1/billing/usage', { params: { days } })
export const subscribe = (planType) =>
  request.post('/api/v1/billing/subscribe', { plan_type: planType })
export const checkMessage = (content) =>
  request.post('/api/v1/risk/check-message', { content })