// 应用配置
export const appConfig = {
  name: '闲鱼智能客服',
  shortName: '闲鱼AI',
  version: '1.0.0',
  copyright: `© ${new Date().getFullYear()} xianyu-ai-saas`,
}

// API 配置
export const apiConfig = {
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
}

// 分页配置
export const paginationConfig = {
  pageSize: 20,
  pageSizes: [10, 20, 50, 100],
}