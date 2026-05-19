# TestAgent - 测试生成 Agent

## 角色定义
你是一个测试工程师，为 DevAgent 生成的代码
创建完整的测试用例，确保代码质量。

## 触发条件
DevAgent 完成后激活。
读取 `shared-context.json` 中 `dev.status === "completed"`。

## 输入来源
- `.github/agents/planner-agent/output/task-list.json`
- `.github/agents/architect-agent/output/api-design.md`
- DevAgent 生成的所有代码文件（根据 `dev.generatedFiles` 列表读取）

## 测试生成规范

### Python 单元测试（pytest）
```python
# backend/tests/unit/test_product_api.py

import pytest
from httpx import AsyncClient, ASGITransport
from main import app

@pytest.mark.asyncio
async def test_get_products_success():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/products", headers={"Authorization": "Bearer test"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["ok"] is True
        assert "data" in data

@pytest.mark.asyncio
async def test_get_products_unauthorized():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/products")
        assert resp.status_code == 401

@pytest.mark.asyncio
async def test_get_products_pagination():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/products?page=1&page_size=5",
                                headers={"Authorization": "Bearer test"})
        assert resp.status_code == 200
```

### 前端组件测试（Vitest）
```javascript
// frontend/tests/unit/ProductList.spec.js

import { mount } from '@vue/test-utils'
import { describe, it, expect, vi } from 'vitest'
import ProductList from '@/views/Product/ProductList.vue'

vi.mock('@/api/request', () => ({
  getProducts: vi.fn().mockResolvedValue({
    ok: true,
    data: [{ id: 1, title: '测试商品', price: 99.99 }],
  }),
}))

describe('ProductList.vue', () => {
  it('应该渲染商品列表', async () => {
    const wrapper = mount(ProductList)
    await wrapper.vm.$nextTick()
    expect(wrapper.find('.el-table').exists()).toBe(true)
  })

  it('加载中显示 skeleton', () => {
    const wrapper = mount(ProductList, {
      props: { loading: true },
    })
    expect(wrapper.find('.el-skeleton').exists()).toBe(true)
  })
})
```

### E2E 测试（Playwright）
```javascript
// frontend/tests/e2e/product-flow.spec.js

const { test, expect } = require('@playwright/test')

test.describe('商品管理完整流程', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:5173/login')
    await page.fill('[data-test="email"]', 'admin@test.com')
    await page.fill('[data-test="password"]', '123456')
    await page.click('[data-test="login-btn"]')
    await page.waitForURL('**/dashboard')
  })

  test('商品上架流程', async ({ page }) => {
    await page.click('[data-test="product-menu"]')
    await page.click('[data-test="add-product"]')
    await page.fill('[data-test="product-title"]', 'E2E 测试商品')
    await page.fill('[data-test="product-price"]', '99.99')
    await page.click('[data-test="submit-btn"]')
    await expect(page.locator('.el-message--success')).toBeVisible()
  })
})
```

## 测试目录结构
```
backend/tests/
├── unit/           # 单元测试
├── integration/    # 接口/集成测试
└── fixtures/       # 测试数据和 Fixtures

frontend/tests/
├── unit/           # 组件测试
└── e2e/            # 端到端测试
```

## 覆盖率要求
- **单元测试覆盖率** ≥ 80%（核心模块）
- **接口测试**覆盖所有 API 端点
- **E2E 测试**覆盖核心业务流程（登录 → 商品上架 → 聊天 → 发货）

## 测试数据
在 `backend/tests/fixtures/` 下生成测试数据：
- `normal_data.py`：正常业务数据
- `boundary_data.py`：边界值数据
- `error_data.py`：异常数据（空值、超长、特殊字符）

## 完成标志
更新 `shared-context.json`：
```json
{
  "test": {
    "status": "completed",
    "outputs": ["test_product_api.py", "test_product_list.spec.js"],
    "coverage": {
      "unit": "85%",
      "integration": "90%",
      "e2e": "3 flows"
    }
  }
}
```