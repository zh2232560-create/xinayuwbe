<template>
  <div class="page-container">
    <div class="page-header"><h2>编辑商品</h2></div>
    <el-form :model="form" :rules="rules" ref="formRef" label-width="100px" style="max-width:600px">
      <el-form-item label="商品标题" prop="title">
        <el-input v-model="form.title" maxlength="100" show-word-limit />
      </el-form-item>
      <el-form-item label="价格" prop="price">
        <el-input-number v-model="form.price" :precision="2" :min="0" :step="0.1" />
      </el-form-item>
      <el-form-item label="库存" prop="stock">
        <el-input-number v-model="form.stock" :min="0" />
      </el-form-item>
      <el-form-item label="状态">
        <el-switch v-model="form.status" active-value="active" inactive-value="inactive" />
      </el-form-item>
      <el-form-item label="图片 URL">
        <el-input v-model="form.image_url" placeholder="https://..." />
        <img v-if="form.image_url" :src="form.image_url" style="width:80px;margin-left:8px" />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="4" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="submit" :loading="submitting">保存</el-button>
        <el-button @click="$router.back()">取消</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getProducts, createProduct } from '@/api/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const formRef = ref()
const submitting = ref(false)
const form = reactive({ title: '', price: 0, stock: 0, status: 'active', image_url: '', description: '' })
const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存', trigger: 'blur' }],
}

onMounted(async () => {
  const id = route.params.id
  const res = await getProducts()
  const item = res?.data?.find(p => p.id == id)
  if (item) Object.assign(form, item)
})

async function submit() {
  const valid = await formRef.value.validate().catch(() => {})
  if (!valid) return
  submitting.value = true
  try {
    await createProduct(form)
    ElMessage.success('保存成功')
    router.push('/product/list')
  } finally { submitting.value = false }
}
</script>