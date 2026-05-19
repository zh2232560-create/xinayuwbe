<template>
  <div class="page-container">
    <div class="page-header" style="display:flex;justify-content:space-between;align-items:center;">
      <h2>会话列表</h2>
      <el-input v-model="keyword" placeholder="搜索买家/商品" prefix-icon="Search" style="width:240px" @input="fetchData" />
    </div>

    <el-table :data="sessions" v-loading="loading" stripe @row-click="goChat">
      <el-table-column prop="buyer_name" label="买家" width="120" />
      <el-table-column prop="product_title" label="商品" min-width="160" show-overflow-tooltip />
      <el-table-column prop="last_message" label="最新消息" min-width="200" show-overflow-tooltip />
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
            {{ row.status === 'active' ? '进行中' : '已结束' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="updated_at" label="更新时间" width="160">
        <template #default="{ row }">{{ formatDate(row.updated_at) }}</template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="page"
      :page-size="20"
      :total="total"
      layout="prev, pager, next, total"
      style="margin-top:16px;justify-content:flex-end"
      @current-change="fetchData"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getSessions } from '@/api/request'
import { formatDate } from '@/utils/format'

const router = useRouter()
const loading = ref(false)
const sessions = ref([])
const total = ref(0)
const page = ref(1)
const keyword = ref('')

onMounted(() => fetchData())

async function fetchData() {
  loading.value = true
  try {
    const res = await getSessions({ page: page.value, page_size: 20, keyword: keyword.value })
    sessions.value = res?.data || []
    total.value = res?.total || 0
  } finally { loading.value = false }
}

function goChat(row) {
  router.push(`/chat/window/${row.id}`)
}
</script>