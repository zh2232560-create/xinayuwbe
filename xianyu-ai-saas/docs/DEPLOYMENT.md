# 部署文档

## 环境要求

- Docker & Docker Compose
- Node.js 18+ (仅本地开发)
- Python 3.11+ (仅本地开发)

## 快速部署（推荐）

### 1. 克隆项目

```bash
git clone <repo_url>
cd xianyu-ai-saas
```

### 2. 配置环境变量

```bash
cp backend/.env.example backend/.env
```

编辑 `backend/.env` 中的配置：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| DATABASE_URL | MySQL 连接 | mysql+aiomysql://root:password@mysql:3306/xianyu_saas |
| REDIS_URL | Redis 连接 | redis://redis:6379/0 |
| RABBITMQ_URL | RabbitMQ 连接 | amqp://guest:guest@rabbitmq:5672/ |
| JWT_SECRET | JWT 密钥 | (修改为随机字符串) |
| LLM_API_KEY | AI 模型 API Key | (根据实际模型填写) |

### 3. 一键部署

```bash
cd deploy
docker-compose up -d
```

### 4. 访问

- 前端: http://localhost
- API 网关: http://localhost:8080
- RabbitMQ 管理: http://localhost:15672 (guest/guest)

## 本地开发

### 后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务（示例：用户服务）
cd services/user-service
uvicorn main:app --reload --port 8001
```

### 前端

```bash
cd frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建
npm run build
```

## 服务端口

| 服务 | 端口 |
|------|------|
| Nginx (前端) | 80 |
| API 网关 | 8080 |
| 用户服务 | 8001 |
| 店铺服务 | 8002 |
| 商品服务 | 8003 |
| 消息服务 | 8004 |
| AI 服务 | 8005 |
| 订单服务 | 8006 |
| 计费服务 | 8007 |
| 风控服务 | 8008 |
| MySQL | 3306 |
| Redis | 6379 |
| RabbitMQ | 5672 (15672 管理) |

## 数据库迁移

```bash
# 初始化数据库
docker exec -i xianyu-mysql mysql -uroot -pxianyu123 xianyu_saas < database/schema.sql
```