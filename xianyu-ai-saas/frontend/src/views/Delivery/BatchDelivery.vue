<template>
  <div class="page-container">
    <div class="page-header"><h2>批量发货</h2></div>
    <el-alert type="info" title="选择待发货订单，批量执行发货操作" show-icon style="margin-bottom:16px" />

    <el-table :data="pendingOrders" v-loading="loading" stripe @selection-change="selection = $event">
      <el-table-column type="selection" width="50" />
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="buyer_name" label="买家" width="120" />
      <el-table-column prop="product_title" label="商品" min-width="160" />
      <el-table-column label="金额" width="100">
        <template #default="{ row }">{{ formatPrice(row.amount) }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="下单时间" width="160">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
    </el-table>

    <div style="margin-top:16px">
      <el-button type="primary" @click="batchDeliver" :disabled="!selection.length" :loading="delivering">
        批量发货 ({{ selection.length }})
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getOrders, deliverOrder } from '@/api/request'
import { formatDate, formatPrice } from '@/utils/format'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const delivering = ref(false)
const pendingOrders = ref([])
const selection = ref([])

onMounted(async () => {
  loading.value = true
  try {
    const res = await getOrders({ status: 'paid', page: 1, page_size: 100 })
    pendingOrders.value = res?.data || []
  } finally { loading.value = false }
})

async function batchDeliver() {
  delivering.value = true
  let success = 0
  for (const order of selection.value) {
    try {
      await deliverOrder(order.id)
      success++
    } catch { /* skip */ }
  }
  ElMessage.success(`成功发货 ${success}/${selection.value.length} 单`)
  delivering.value = false
  const res = await getOrders({ status: 'paid', page: 1, page_size: 100 })
  pendingOrders.value = res?.data || []
}
</script>