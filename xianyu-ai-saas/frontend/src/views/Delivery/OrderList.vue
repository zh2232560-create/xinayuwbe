<template>
  <div class="page-container">
    <div class="page-header" style="display:flex;justify-content:space-between;align-items:center;">
      <h2>订单列表</h2>
      <el-button type="primary" @click="$router.push('/delivery/batch')">批量发货</el-button>
    </div>

    <div class="search-bar">
      <el-input v-model="keyword" placeholder="订单号/买家" clearable style="width:200px" />
      <el-select v-model="status" placeholder="状态" clearable @change="fetchData">
        <el-option label="待付款" value="pending" />
        <el-option label="已付款" value="paid" />
        <el-option label="已发货" value="shipped" />
        <el-option label="退款中" value="refunding" />
        <el-option label="已关闭" value="closed" />
      </el-select>
      <el-button type="primary" @click="fetchData">搜索</el-button>
    </div>

    <el-table :data="orders" v-loading="loading" stripe>
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="buyer_name" label="买家" width="120" />
      <el-table-column prop="product_title" label="商品" min-width="160" show-overflow-tooltip />
      <el-table-column label="金额" width="100">
        <template #default="{ row }">{{ formatPrice(row.amount) }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ formatStatus(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="下单时间" width="160">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button size="small" type="primary" @click="deliver(row.id)" :disabled="row.status !== 'paid'">
            发货
          </el-button>
        </template>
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
import { getOrders, deliverOrder } from '@/api/request'
import { formatDate, formatPrice, formatStatus } from '@/utils/format'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const orders = ref([])
const total = ref(0)
const page = ref(1)
const keyword = ref('')
const status = ref('')

onMounted(() => fetchData())

async function fetchData() {
  loading.value = true
  try {
    const res = await getOrders({ page: page.value, page_size: 20, keyword: keyword.value, status: status.value })
    orders.value = res?.data || []
    total.value = res?.total || 0
  } finally { loading.value = false }
}

function statusType(s) {
  return { pending: 'warning', paid: 'success', shipped: 'primary', refunding: 'danger', closed: 'info' }[s] || 'info'
}

async function deliver(id) {
  try {
    await deliverOrder(id)
    ElMessage.success('发货成功')
    fetchData()
  } catch { /* error handled */ }
}
</script>