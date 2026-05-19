# API 文档

## 基础信息

- **Base URL**: `http://localhost:8080/api/v1`
- **认证方式**: Bearer JWT Token（在 Header 中携带 `Authorization: Bearer <token>`）
- **响应格式**:

```json
{
  "ok": true,
  "data": {},
  "error": null
}
```

## 用户服务 (User Service)

### 注册
`POST /user/register`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| email | string | 是 | 邮箱 |
| password | string | 是 | 密码 |
| tenant_name | string | 是 | 租户名称 |

### 登录
`POST /user/login`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| email | string | 是 | 邮箱 |
| password | string | 是 | 密码 |

**响应**: 返回 `token`，后续请求需放入 Header。

### 获取当前用户
`GET /user/me`

### 获取租户信息
`GET /user/tenant`

## 店铺服务 (Shop Service)

### 店铺列表
`GET /shop/shops`

### 绑定店铺
`POST /shop/shops`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| shop_name | string | 是 | 店铺名称 |
| cookie | string | 是 | 闲鱼 Cookie |
| platform | string | 是 | 平台 (xianyu/taobao) |
| proxy_ip | string | 否 | 代理 IP |

### 解绑店铺
`DELETE /shop/shops/{id}`

## 商品服务 (Product Service)

### 商品列表
`GET /product/products?shop_id={shop_id}`

### 创建商品
`POST /product/products`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| shop_id | int | 是 | 所属店铺 |
| title | string | 是 | 商品标题 |
| price | float | 是 | 价格 |
| stock | int | 是 | 库存 |
| image_url | string | 否 | 图片 URL |
| description | string | 否 | 描述 |

### 删除商品
`DELETE /product/products/{id}`

## 消息服务 (Message Service)

### 会话列表
`GET /message/sessions?page=1&page_size=20`

### 获取消息
`GET /message/sessions/{id}/messages`

### 发送消息
`POST /message/sessions/{id}/messages`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| content | string | 是 | 消息内容 |

## AI 服务 (AI Service)

### AI 回复
`POST /ai/reply/{session_id}`

触发 AI 自动回复指定会话。

## 订单服务 (Order Service)

### 订单列表
`GET /order/orders?page=1&page_size=20&status=paid`

### 发货
`POST /order/orders/{id}/deliver`

## 计费服务 (Billing Service)

### 订阅套餐
`POST /billing/subscribe`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| plan_type | string | 是 | free/basic/pro/enterprise |

### 用量统计
`GET /billing/usage?days=7`

## 风控服务 (Risk Service)

### 消息检测
`POST /risk/check-message`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| content | string | 是 | 检测内容 |