<template>
  <div class="page-container">
    <div class="page-header"><h2>闲鱼账号管理</h2></div>

    <el-table :data="shops" v-loading="loading" stripe>
      <el-table-column prop="shop_name" label="店铺名称" width="180" />
      <el-table-column prop="platform" label="平台" width="100" />
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">
            {{ row.status === 'active' ? '正常' : '异常' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="绑定时间" width="160">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-popconfirm title="确定解绑？" @confirm="unbind(row.id)">
            <template #reference><el-button size="small" type="danger">解绑</el-button></template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <el-button type="primary" style="margin-top:16px" @click="dialogVisible = true">绑定新账号</el-button>

    <el-dialog v-model="dialogVisible" title="绑定闲鱼账号" width="500">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="店铺名称" prop="shop_name">
          <el-input v-model="form.shop_name" />
        </el-form-item>
        <el-form-item label="Cookie" prop="cookie">
          <el-input v-model="form.cookie" type="textarea" :rows="3" placeholder="请输入闲鱼 Cookie" />
        </el-form-item>
        <el-form-item label="平台" prop="platform">
          <el-select v-model="form.platform">
            <el-option label="闲鱼" value="xianyu" />
            <el-option label="淘宝" value="taobao" />
          </el-select>
        </el-form-item>
        <el-form-item label="代理 IP">
          <el-input v-model="form.proxy_ip" placeholder="可选" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="doBind" :loading="binding">绑定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getShops, bindShop, unbindShop } from '@/api/request'
import { formatDate } from '@/utils/format'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const binding = ref(false)
const shops = ref([])
const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ shop_name: '', cookie: '', platform: 'xianyu', proxy_ip: '' })
const rules = {
  shop_name: [{ required: true, message: '请输入店铺名称', trigger: 'blur' }],
  cookie: [{ required: true, message: '请输入 Cookie', trigger: 'blur' }],
  platform: [{ required: true, message: '请选择平台', trigger: 'change' }],
}

onMounted(() => fetchShops())

async function fetchShops() {
  loading.value = true
  try {
    const res = await getShops()
    shops.value = res?.data || []
  } finally { loading.value = false }
}

async function doBind() {
  const valid = await formRef.value.validate().catch(() => {})
  if (!valid) return
  binding.value = true
  try {
    await bindShop(form.shop_name, form.cookie, form.platform, form.proxy_ip)
    ElMessage.success('绑定成功')
    dialogVisible.value = false
    fetchShops()
  } finally { binding.value = false }
}

async function unbind(id) {
  await unbindShop(id)
  ElMessage.success('已解绑')
  fetchShops()
}
</script>