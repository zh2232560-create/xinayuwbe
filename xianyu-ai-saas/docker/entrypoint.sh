#!/bin/bash
# docker/entrypoint.sh
# 容器入口：启动 Nginx + 后端服务

# 启动 Nginx
nginx

# 初始化数据库（首次运行）
cd /app/backend
python -c "from common.database import init_db; import asyncio; asyncio.run(init_db())"

# 启动所有后端微服务（生产环境建议拆分容器）
cd /app/backend/gateway && python -m uvicorn main:app --host 0.0.0.0 --port 8080 &
cd /app/backend/services/user-service && python -m uvicorn main:app --host 0.0.0.0 --port 8081 &
cd /app/backend/services/shop-service && python -m uvicorn main:app --host 0.0.0.0 --port 8082 &
cd /app/backend/services/product-service && python -m uvicorn main:app --host 0.0.0.0 --port 8083 &
cd /app/backend/services/message-service && python -m uvicorn main:app --host 0.0.0.0 --port 8084 &
cd /app/backend/services/ai-service && python -m uvicorn main:app --host 0.0.0.0 --port 8085 &
cd /app/backend/services/order-service && python -m uvicorn main:app --host 0.0.0.0 --port 8086 &
cd /app/backend/services/billing-service && python -m uvicorn main:app --host 0.0.0.0 --port 8087 &
cd /app/backend/services/risk-service && python -m uvicorn main:app --host 0.0.0.0 --port 8088 &

# 保持容器运行
wait -n