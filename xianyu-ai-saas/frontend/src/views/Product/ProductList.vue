<template>
  <div class="page-container">
    <div class="page-header" style="display:flex;justify-content:space-between;align-items:center;">
      <h2>商品列表</h2>
      <div>
        <el-button type="primary" @click="$router.push('/product/add')">添加商品</el-button>
        <el-button @click="$router.push('/product/batch')">批量上架</el-button>
      </div>
    </div>

    <!-- 搜索 -->
    <div class="search-bar">
      <el-input v-model="query.keyword" placeholder="商品标题/ID" clearable @clear="fetchData" />
      <el-select v-model="query.shop_id" placeholder="选择店铺" clearable @change="fetchData">
        <el-option v-for="s in shops" :key="s.id" :label="s.shop_name" :value="s.id" />
      </el-select>
      <el-select v-model="query.status" placeholder="状态" clearable @change="fetchData">
        <el-option label="在售" value="active" />
        <el-option label="下架" value="inactive" />
      </el-select>
      <el-button type="primary" @click="fetchData">搜索</el-button>
    </div>

    <el-table :data="products" v-loading="loading" stripe>
      <el-table-column type="index" label="#" width="50" />
      <el-table-column prop="title" label="商品标题" min-width="200" show-overflow-tooltip />
      <el-table-column prop="price" label="价格" width="120">
        <template #default="{ row }">{{ formatPrice(row.price) }}</template>
      </el-table-column>
      <el-table-column prop="stock" label="库存" width="80" />
      <el-table-column prop="sales" label="销量" width="80" />
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
            {{ row.status === 'active' ? '在售' : '下架' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/product/edit/${row.id}`)">编辑</el-button>
          <el-popconfirm title="确定删除？" @confirm="del(row.id)">
            <template #reference><el-button size="small" type="danger">删除</el-button></template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="query.page"
      v-model:page-size="query.page_size"
      :total="total"
      layout="prev, pager, next, total"
      style="margin-top:16px;justify-content:flex-end"
      @current-change="fetchData"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getProducts, getShops, deleteProduct } from '@/api/request'
import { formatPrice } from '@/utils/format'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const products = ref([])
const shops = ref([])
const total = ref(0)
const query = reactive({ page: 1, page_size: 20, keyword: '', shop_id: undefined, status: '' })

onMounted(async () => {
  shops.value = (await getShops())?.data || []
  fetchData()
})

async function fetchData() {
  loading.value = true
  try {
    const res = await getProducts(query.shop_id)
    products.value = res?.data || []
    total.value = products.value.length
  } finally { loading.value = false }
}

async function del(id) {
  await deleteProduct(id)
  ElMessage.success('已删除')
  fetchData()
}
</script>