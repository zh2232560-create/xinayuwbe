# 开发文档

## 项目架构

```
xianyu-ai-saas/
├── backend/               # 后端 (Python FastAPI)
│   ├── common/            # 公共模块 (配置/数据库/Redis/RabbitMQ/认证)
│   ├── gateway/           # API 网关
│   ├── services/          # 8 个微服务
│   │   ├── user-service/
│   │   ├── shop-service/
│   │   ├── product-service/
│   │   ├── message-service/
│   │   ├── ai-service/
│   │   ├── order-service/
│   │   ├── billing-service/
│   │   └── risk-service/
│   └── platform-adapter/  # 平台适配器
├── frontend/              # 前端 (Vue 3 + Vite)
│   └── src/
│       ├── api/           # API 调用封装
│       ├── components/    # 公共组件
│       ├── config/        # 配置文件
│       ├── router/        # 路由
│       ├── store/         # Pinia 状态管理
│       ├── utils/         # 工具函数
│       └── views/         # 页面视图
├── database/              # 数据库脚本
├── docker/                # Docker 配置
├── deploy/                # 部署配置
├── scripts/               # 运维脚本
└── docs/                  # 文档
```

## 技术栈

### 后端
- **语言**: Python 3.11+
- **框架**: FastAPI
- **ORM**: SQLAlchemy 2.0 (异步)
- **数据库**: MySQL 8.0 (aiomysql)
- **缓存**: Redis (redis.asyncio)
- **消息队列**: RabbitMQ (aio-pika)
- **认证**: JWT (python-jose)

### 前端
- **框架**: Vue 3 (Composition API)
- **构建**: Vite 5
- **UI**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP**: Axios
- **图表**: ECharts
- **工具**: Dayjs

## 开发规范

### 后端

1. **微服务结构**: 每个服务独立运行，通过 API 网关统一入口
2. **数据库**: 所有表通过 `tenant_id` 实现多租户隔离
3. **API 格式**: 统一返回 `{ok: bool, data: any, error: string}`
4. **认证**: 通过 JWT 中间件统一鉴权

### 前端

1. **组件**: 使用 Composition API + `<script setup>`
2. **状态管理**: 按模块拆分 Pinia store
3. **路由**: 懒加载 + 路由守卫鉴权
4. **API 调用**: 统一通过 `api/request.js` 封装的 axios 实例
5. **样式**: 使用 Element Plus 组件 + scoped CSS

## 启动全部服务

```bash
# 使用 Docker Compose
cd deploy
docker-compose up -d

# 或本地开发
# 1. 启动 MySQL/Redis/RabbitMQ
# 2. 启动各个微服务 (端口 8001-8008)
# 3. 启动 API 网关 (端口 8080)
# 4. 启动前端 (端口 5173)
```