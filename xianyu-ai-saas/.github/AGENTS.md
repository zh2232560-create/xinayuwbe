# 🤖 闲鱼智能客服 - 多 Agent 协作框架

## 概述

本项目使用 **GitHub Copilot 多 Agent 协作框架** 进行开发，通过 5 个专用的 AI Agent 分工协作，实现从架构设计到代码审查的全流程自动化。

## Agent 流水线

```
需求输入 → [ArchitectAgent] → [PlannerAgent] → [DevAgent] → [TestAgent] → [ReviewAgent] → 完成
```

| # | Agent | 角色 | 输入 | 输出 |
|---|-------|------|------|------|
| 1 | **ArchitectAgent** 🏗️ | 系统架构师 | 需求文档 | 架构图、数据库设计、API 设计 |
| 2 | **PlannerAgent** 📋 | 项目经理 | 架构文档 | 任务列表、执行计划 |
| 3 | **DevAgent** 💻 | 全栈开发者 | 任务列表 | 业务代码 (后端/前端/数据库) |
| 4 | **TestAgent** 🧪 | 测试工程师 | 业务代码 | 单元测试、接口测试、E2E 测试 |
| 5 | **ReviewAgent** 🔍 | 技术负责人 | 全部产物 | 代码审查报告 |

## 如何使用

### 方法一：VS Code 手动触发（推荐）

在每个 Agent 目录下有 `copilot-instructions.md` 文件，在 VS Code 中打开该文件，然后输入：

```
@workspace 执行 <Agent名称>
```

按流水线顺序执行，每次执行前需确认上一步已完成：

1. 打开 `.github/agents/architect-agent/copilot-instructions.md` → 输入 `@workspace 执行 ArchitectAgent`
2. 打开 `.github/agents/planner-agent/copilot-instructions.md` → 输入 `@workspace 执行 PlannerAgent`
3. 打开 `.github/agents/dev-agent/copilot-instructions.md` → 输入 `@workspace 执行 DevAgent`
4. 打开 `.github/agents/test-agent/copilot-instructions.md` → 输入 `@workspace 执行 TestAgent`
5. 打开 `.github/agents/review-agent/copilot-instructions.md` → 输入 `@workspace 执行 ReviewAgent`

### 方法二：GitHub Actions 自动触发

#### PR 自动审查
当 Pull Request 提交到 `main` 或 `develop` 分支时，会自动触发 **ReviewAgent** 进行代码审查，审查结果会以评论形式发布到 PR 中。

#### 手动触发完整流水线
1. 进入 GitHub 仓库 → **Actions** → **Copilot Multi-Agent Pipeline**
2. 点击 **Run workflow**
3. 选择 Agent：
   - `all` — 执行完整 5 阶段流水线
   - `architect` — 仅架构设计
   - `planner` — 仅任务规划
   - `dev` — 仅代码生成
   - `test` — 仅生成测试
   - `review` — 仅代码审查

### 方法三：Copilot CLI
```bash
# 需要安装 GitHub CLI 和 Copilot CLI 扩展
gh copilot run "执行 ArchitectAgent 进行架构设计"
```

## 共享上下文

Agent 之间通过 `shared-context.json` 传递状态：

```json
{
  "project": { "name": "xianyu-ai-saas", "version": "2.0.0" },
  "architect": { "status": "pending|completed", "outputs": [...], "summary": "..." },
  "planner":   { "status": "pending|completed", "outputs": [...], "summary": "..." },
  "dev":       { "status": "pending|completed", "outputs": [...], "summary": "..." },
  "test":      { "status": "pending|completed", "outputs": [...], "summary": "..." },
  "review":    { "status": "pending|completed", "passed": true/false, "score": 0-100 }
}
```

每个 Agent 执行前检查 `status === "pending"`，执行后更新为 `"completed"`，链式触发下一个 Agent。

## 文件结构

```
.github/
├── copilot-instructions.md           # 全局指令（所有 Agent 共享）
├── AGENTS.md                         # 本文件 - 使用文档
├── agents/
│   ├── shared-context.json           # Agent 间共享上下文
│   ├── architect-agent/              # 🏗️ 架构设计 Agent
│   │   ├── agent.yml                 # 元数据 + 触发条件
│   │   ├── copilot-instructions.md   # 执行指令
│   │   └── output/                   # 产物输出
│   ├── planner-agent/                # 📋 任务规划 Agent
│   │   ├── agent.yml
│   │   ├── copilot-instructions.md
│   │   └── output/
│   ├── dev-agent/                    # 💻 代码生成 Agent
│   │   ├── agent.yml
│   │   ├── copilot-instructions.md
│   │   └── output/
│   ├── test-agent/                   # 🧪 测试生成 Agent
│   │   ├── agent.yml
│   │   ├── copilot-instructions.md
│   │   └── output/
│   └── review-agent/                 # 🔍 代码审查 Agent
│       ├── agent.yml
│       ├── copilot-instructions.md
│       └── output/
└── workflows/
    └── copilot-agent-pipeline.yml    # GitHub Actions 流水线
```

## 最佳实践

1. **按顺序执行**：严格遵守 Architect → Planner → Dev → Test → Review 的顺序
2. **检查共享上下文**：每次执行前查看 `shared-context.json` 确认上游已完成
3. **及时更新状态**：Agent 执行完成后务必更新 `shared-context.json`
4. **审阅 AI 输出**：AI 生成代码后建议人工审阅，确保符合项目风格
5. **迭代优化**：ReviewAgent 打回 (score < 60) 时，修复后重新执行流水线