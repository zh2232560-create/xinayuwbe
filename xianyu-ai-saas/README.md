# xianyu-ai-saas 🚀

**闲鱼 AI 客服 + 虚拟商品自动发货 SaaS 系统**

基于微服务架构的多租户 SaaS 平台，提供闲鱼店铺自动化客服接待、智能议价、虚拟商品自动发货的一站式解决方案。

---

## 系统架构

```
┌─────────────────────────────────────────────────────┐
│              Frontend (Vue 3 + Vite)                 │
│           Element Plus / Pinia / ECharts              │
│           Nginx (端口 80, 反向代理 /api → Gateway)    │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP / WebSocket
┌──────────────────────▼──────────────────────────────┐
│              API Gateway (端口 8080)                  │
│           路由转发 / JWT鉴权 / CORS                    │
└──┬──────┬──────┬──────┬──────┬──────┬──────┬───────┘
   │      │      │      │      │      │      │
┌──▼──┐ ┌▼───┐ ┌▼───┐ ┌▼───┐ ┌▼──┐ ┌▼───┐ ┌▼───┐
│User │ │Shop│ │Prod│ │Msg │ │AI │ │Ord │ │Bill│
│Srv  │ │Srv │ │Srv │ │Srv │ │Srv│ │Srv │ │Srv │
│8001 │ │8002│ │8003│ │8004│ │8005│ │8006│ │8007│
└─────┘ └────┘ └────┘ └────┘ └───┘ └────┘ └────┘
   │      │      │      │      │      │      │
   └──────┴──────┴──────┴──────┴──────┴──────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│           Platform Adapter Layer                      │
│         (闲鱼 / 转转 / 拍拍 平台适配器)                │
└──────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│         MySQL  │  Redis  │  RabbitMQ                  │
└──────────────────────────────────────────────────────┘
```

## 技术栈

| 组件 | 技术 |
|------|------|
| 前端框架 | Vue 3 (Composition API) + Vite 5 |
| UI 组件库 | Element Plus + ECharts |
| 状态管理 | Pinia |
| 后端框架 | Python 3.11+ / FastAPI |
| 数据库 | MySQL 8.0 + SQLAlchemy 2.0 async |
| 缓存 | Redis 7 (分布式锁/计数器/Pub-Sub) |
| 消息队列 | RabbitMQ 3.12 (aio-pika) |
| 认证 | JWT (python-jose) + bcrypt |
| 部署 | Docker Compose |

## 项目结构

```
xianyu-ai-saas/
├── backend/                      # 后端 (Python FastAPI)
│   ├── common/                   # 公共模块
│   │   ├── config.py             # 全局配置
│   │   ├── database.py           # 数据库引擎
│   │   ├── redis_client.py       # Redis 封装
│   │   ├── mq_client.py          # RabbitMQ 封装
│   │   ├── auth.py               # JWT 认证
│   │   └── models.py             # ORM 模型(12张表)
│   ├── gateway/                  # API 网关
│   │   └── main.py               # 路由代理
│   ├── services/                 # 微服务
│   │   ├── user-service/         # 用户中心(8001)
│   │   ├── shop-service/         # 店铺管理(8002)
│   │   ├── product-service/      # 商品库存(8003)
│   │   ├── message-service/      # 消息会话(8004)
│   │   │   └── consumer/         # MQ 消费者
│   │   ├── ai-service/           # AI 回复(8005)
│   │   ├── order-service/        # 订单处理(8006)
│   │   ├── billing-service/      # 计费套餐(8007)
│   │   └── risk-service/         # 风控检测(8008)
│   ├── platform-adapter/         # 平台适配器
│   │   ├── base_adapter.py       # 抽象接口
│   │   └── xianyu_adapter.py     # 闲鱼实现
│   ├── requirements.txt
│   └── .env.example
├── frontend/                     # 前端 (Vue 3 + Vite)
│   ├── src/
│   │   ├── api/                  # API 调用封装
│   │   ├── components/           # 公共组件 (Layout/Common/Chart)
│   │   ├── config/               # 配置和常量
│   │   ├── router/               # Vue Router 路由树
│   │   ├── store/                # Pinia 状态管理
│   │   ├── utils/                # 工具函数 (auth/format/validate/websocket)
│   │   └── views/                # 页面视图
│   ├── package.json
│   └── vite.config.js
├── database/                     # 数据库脚本
│   ├── schema.sql                # 完整 DDL
│   ├── migrations/               # 迁移脚本
│   └── seeds/                    # 测试数据
├── docker/                       # Docker 配置
│   ├── nginx.conf                # 反向代理配置
│   ├── Dockerfile                # 多阶段构建
│   └── entrypoint.sh
├── deploy/                       # 部署配置
│   └── docker-compose.yml        # 12 容器编排
├── scripts/                      # 运维脚本
├── docs/                         # 文档
│   ├── API.md
│   ├── DEPLOYMENT.md
│   └── DEVELOPMENT.md
├── .env.example
├── .gitignore
└── README.md
```

## 数据库模型 (12张表)

| 表 | 说明 |
|----|------|
| `tenant` | 租户信息/套餐/到期时间 |
| `user` | 用户账号/角色(owner/staff) |
| `shop` | 店铺绑定/Cookie/代理IP |
| `product` | 商品信息/虚拟库存 |
| `inventory` | 卡密库存(未使用/已使用) |
| `order` | 订单/支付/发货状态 |
| `chat_session` | 聊天会话/风险等级 |
| `chat_message` | 聊天消息(买家/卖家/AI) |
| `ai_log` | AI 调用日志/Token/费用 |
| `subscription` | 套餐订阅/限额 |
| `reply_strategy` | 回复策略/人设/议价 |
| `usage_record` | 每日用量统计 |

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repo-url> && cd xianyu-ai-saas

# 配置后端环境变量
cp backend/.env.example backend/.env
# 编辑 .env 修改数据库密码等配置
```

### 2. Docker 部署（推荐）

```bash
cd deploy
docker-compose up -d
```

### 3. 手动启动（开发模式）

```bash
# 后端
cd backend
pip install -r requirements.txt

# 启动各服务（分别开终端）
cd services/user-service && uvicorn main:app --reload --port 8001
cd services/shop-service && uvicorn main:app --reload --port 8002
# ... 依次启动其他服务

# 启动网关
cd gateway && uvicorn main:app --reload --port 8080

# 前端（另一个终端）
cd frontend
npm install
npm run dev
```

### 4. 验证运行

```bash
# 注册租户
curl -X POST "http://localhost:8080/api/v1/user/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@test.com", "password": "123456", "tenant_name": "测试租户"}'

# 登录获取 Token
curl -X POST "http://localhost:8080/api/v1/user/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@test.com", "password": "123456"}'
```

然后打开浏览器访问 `http://localhost:5173` 进入管理后台。

## API 概览

| 端点 | 方法 | 说明 | 认证 |
|------|------|------|------|
| `/api/v1/user/register` | POST | 注册租户+管理员 | - |
| `/api/v1/user/login` | POST | 登录获取 Token | - |
| `/api/v1/user/me` | GET | 当前用户信息 | ✅ |
| `/api/v1/user/users` | GET | 用户列表 | admin |
| `/api/v1/user/tenant` | GET | 租户信息 | ✅ |
| `/api/v1/shop/shops` | GET/POST | 店铺列表/绑定 | ✅ |
| `/api/v1/product/products` | GET/POST | 商品管理 | ✅ |
| `/api/v1/message/sessions` | GET | 会话列表 | ✅ |
| `/api/v1/ai/reply/{id}` | POST | AI 自动回复 | ✅ |
| `/api/v1/order/orders` | GET | 订单列表 | ✅ |
| `/api/v1/order/{id}/deliver` | POST | 发货(卡密) | ✅ |
| `/api/v1/billing/usage` | GET | 用量统计 | ✅ |
| `/api/v1/billing/subscribe` | POST | 订阅套餐 | admin |
| `/api/v1/risk/check-message` | POST | 风控检查 | ✅ |

## 套餐定价

| 套餐 | 店铺数 | AI Token/月 | 月费 |
|------|--------|-------------|------|
| Basic | 1 店 | 10 万 | ¥99 |
| Pro | 3 店 | 50 万 | ¥299 |
| Enterprise | 不限 | 1000 万 | ¥999 |

## 核心流程

### 消息流转
```
闲鱼消息 → RabbitMQ → message-service(落库)
                       → ai-service(LLM回复)
                       → message-service(保存AI回复)
                       → 通过适配器发回闲鱼
```

### 自动发货
```
买家付款 → 闲鱼回调 → order-service(标记已支付)
                    → 匹配卡密 → 标记已使用
                    → 通过适配器发送卡密给买家
```

---

## 开发计划

- [x] 公共模块 (config/database/redis/rabbitmq/auth/models)
- [x] 8 个微服务 CRUD API
- [x] MQ 消息消费者
- [x] 平台适配器抽象 + 闲鱼实现
- [x] Docker 部署配置
- [x] 前端 Vue 3 脚手架 (路由/Store/API/Utils)
- [x] 前端布局组件 (Layout/Sidebar)
- [x] 前端视图页面 (Login/Dashboard/Product/Chat/Delivery/Settings)
- [x] 项目文档 (API/DEPLOYMENT/DEVELOPMENT)
- [ ] 闲鱼平台对接集成
- [ ] LLM 模型对接 (DeepSeek / GPT / 通义千问)
- [ ] 负载均衡与高可用
- [ ] 监控告警