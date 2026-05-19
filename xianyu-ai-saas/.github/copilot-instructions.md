# 闲鱼智能客服系统 - Copilot 全局指令

## 项目背景
这是一个闲鱼智能客服 SaaS 系统，包含三个核心模块：
- **商品上架模块**：多店铺商品管理、批量上架、库存管理
- **智能回复模块**：AI 驱动的自动回复、快捷回复、多轮对话
- **智能发货模块**：订单管理、自动发货（卡密）、物流追踪

## 技术栈
- **前端**：Vue 3 + Vite + Element Plus + Pinia + ECharts
- **后端**：Python FastAPI（微服务架构，8 个子服务 + API 网关）
- **数据库**：MySQL 8.0 (SQLAlchemy 2.0 async) + Redis 7 + RabbitMQ
- **部署**：Docker Compose（12 容器）+ Nginx 反向代理

## 项目结构
```
xianyu-ai-saas/
├── backend/          # 后端微服务 (Python FastAPI)
│   ├── common/       # 公共模块 (配置/数据库/Redis/RabbitMQ/认证/模型)
│   ├── gateway/      # API 网关 (端口 8080)
│   ├── services/     # 8 个子服务 (user/shop/product/message/ai/order/billing/risk)
│   └── platform-adapter/  # 平台适配器 (闲鱼)
├── frontend/         # 前端 (Vue 3 + Vite)
│   └── src/
│       ├── api/      # API 调用
│       ├── components/ # 公共组件
│       ├── config/   # 配置
│       ├── router/   # 路由
│       ├── store/    # 状态管理
│       ├── utils/    # 工具函数
│       └── views/    # 视图页面
├── database/         # 数据库脚本
├── docker/           # Docker 配置
├── deploy/           # 部署配置
├── scripts/          # 运维脚本
└── docs/             # 文档
```

## 代码规范
- **Python 后端**：使用 async/await、Type Hints、Pydantic 校验
- **Vue 前端**：Composition API + `<script setup>`、scoped CSS
- **命名规范**：Python 使用 snake_case，前端使用 camelCase/PascalCase
- **接口格式**：统一返回 `{ ok: bool, data: any, error: string }`
- **数据库**：所有表通过 `tenant_id` 实现多租户隔离

## Agent 协作规则
```
ArchitectAgent (架构设计) ──→ PlannerAgent (任务规划) ──→ DevAgent (代码生成)
                                                                  │
                                                                  ▼
                                                          TestAgent (测试生成)
                                                                  │
                                                                  ▼
                                                          ReviewAgent (代码审查)
```

| Agent | 职责 | 产出目录 |
|-------|------|----------|
| ArchitectAgent | 需求分析、系统架构、数据库设计、API 设计 | `.github/agents/architect-agent/output/` |
| PlannerAgent | 任务拆分、优先级编排、依赖梳理 | `.github/agents/planner-agent/output/` |
| DevAgent | 生成后端/前端/数据库业务代码 | `backend/`、`frontend/`、`database/` |
| TestAgent | 单元测试、接口测试、E2E 测试 | \`tests/\`、\`frontend/tests/\` |
| ReviewAgent | 代码质量、文档完整性、架构一致性审查 | `.github/agents/review-agent/output/` |

## 上下文传递规则
1. 每个 Agent 完成后必须更新 `.github/agents/shared-context.json`
2. 下游 Agent 从 shared-context.json 读取上游产物的路径和摘要
3. 产物文件路径统一使用相对于项目根目录的路径
4. 遇到错误或变更需求时，回退到上一个 Agent 重新执行