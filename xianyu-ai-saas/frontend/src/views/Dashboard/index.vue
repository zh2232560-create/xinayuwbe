<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6" v-for="card in statCards" :key="card.label">
        <div class="stat-card">
          <div class="stat-value">{{ card.value }}</div>
          <div class="stat-label">{{ card.label }}</div>
        </div>
      </el-col>
    </el-row>

    <!-- 最近会话 & 快捷操作 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="14">
        <div class="page-container">
          <div class="page-header"><h2>最近会话</h2></div>
          <el-table :data="recentSessions" stripe v-loading="loading" @row-click="goChat">
            <el-table-column prop="buyer_name" label="买家" width="120" />
            <el-table-column prop="product_title" label="商品" min-width="160" show-overflow-tooltip />
            <el-table-column prop="last_message" label="最新消息" min-width="200" show-overflow-tooltip />
            <el-table-column prop="updated_at" label="时间" width="160">
              <template #default="{ row }">{{ formatDate(row.updated_at) }}</template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>

      <el-col :span="10">
        <div class="page-container">
          <div class="page-header"><h2>快捷操作</h2></div>
          <div class="quick-actions">
            <el-button type="primary" size="large" @click="$router.push('/chat/list')">
              <el-icon style="margin-right:6px"><ChatDotSquare /></el-icon>处理会话
            </el-button>
            <el-button type="success" size="large" @click="$router.push('/product/add')">
              <el-icon style="margin-right:6px"><Plus /></el-icon>上架商品
            </el-button>
            <el-button type="warning" size="large" @click="$router.push('/delivery/orders')">
              <el-icon style="margin-right:6px"><Van /></el-icon>待发货
            </el-button>
            <el-button type="info" size="large" @click="$router.push('/settings/ai')">
              <el-icon style="margin-right:6px"><Setting /></el-icon>AI 配置
            </el-button>
          </div>
        </div>

        <div class="page-container" style="margin-top: 16px;">
          <div class="page-header"><h2>用量概览</h2></div>
          <div v-if="usage">
            <p>今日消息: <b>{{ usage.daily_messages || 0 }}</b></p>
            <p>今日 AI 调用: <b>{{ usage.daily_ai_calls || 0 }}</b></p>
            <p>本月订单: <b>{{ usage.monthly_orders || 0 }}</b></p>
          </div>
          <el-skeleton :rows="3" animated v-else />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getSessions, getUsage } from '@/api/request'
import { formatDate } from '@/utils/format'

const router = useRouter()
const loading = ref(false)
const recentSessions = ref([])
const usage = ref(null)

const statCards = ref([
  { label: '今日消息', value: '-' },
  { label: '待回复', value: '-' },
  { label: '待发货', value: '-' },
  { label: '本月订单', value: '-' },
])

onMounted(async () => {
  loading.value = true
  try {
    const [sessionsRes, usageRes] = await Promise.all([
      getSessions({ page: 1, page_size: 10 }),
      getUsage(1),
    ])
    recentSessions.value = sessionsRes?.data || []
    usage.value = usageRes?.data
    if (usage.value) {
      statCards.value = [
        { label: '今日消息', value: usage.value.daily_messages || 0 },
        { label: '待回复', value: usage.value.pending_reply || 0 },
        { label: '待发货', value: usage.value.pending_delivery || 0 },
        { label: '本月订单', value: usage.value.monthly_orders || 0 },
      ]
    }
  } finally {
    loading.value = false
  }
})

function goChat(row) {
  router.push(`/chat/window/${row.id}`)
}
</script>

<style scoped>
.dashboard { max-width: 1200px; }
.stat-row { margin-bottom: 0; }
.stat-card {
  background: #fff; border-radius: 8px; padding: 24px;
  transition: box-shadow .3s;
}
.stat-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.stat-value { font-size: 32px; font-weight: bold; color: #409eff; }
.stat-label { font-size: 14px; color: #909399; margin-top: 4px; }
.quick-actions { display: flex; flex-direction: column; gap: 12px; }
.quick-actions .el-button { justify-content: flex-start; }
</style>