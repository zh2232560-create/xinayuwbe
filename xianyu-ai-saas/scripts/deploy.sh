#!/bin/bash
# scripts/deploy.sh
# xianyu-ai-saas 一键部署脚本

set -e

echo "🚀 开始部署 xianyu-ai-saas ..."

# 1. 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ 请先安装 Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ 请先安装 docker-compose"
    exit 1
fi

# 2. 配置环境变量
if [ ! -f .env ]; then
    echo "📝 创建 .env 文件 ..."
    cp .env.example .env
fi

# 3. 构建并启动
echo "🏗️ 构建并启动服务 ..."
cd deploy
docker-compose up -d --build

echo "✅ 部署完成！"
echo "🌐 网关: http://localhost:8080"
echo "📊 RabbitMQ管理: http://localhost:15672"