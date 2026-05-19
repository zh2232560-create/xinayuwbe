<template>
  <div class="page-container">
    <div class="page-header"><h2>添加商品</h2></div>
    <el-form :model="form" :rules="rules" ref="formRef" label-width="100px" style="max-width:600px">
      <el-form-item label="所属店铺" prop="shop_id">
        <el-select v-model="form.shop_id" placeholder="选择店铺">
          <el-option v-for="s in shops" :key="s.id" :label="s.shop_name" :value="s.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="商品标题" prop="title">
        <el-input v-model="form.title" maxlength="100" show-word-limit />
      </el-form-item>
      <el-form-item label="价格" prop="price">
        <el-input-number v-model="form.price" :precision="2" :min="0" :step="0.1" />
      </el-form-item>
      <el-form-item label="库存" prop="stock">
        <el-input-number v-model="form.stock" :min="0" />
      </el-form-item>
      <el-form-item label="图片 URL" prop="image_url">
        <el-input v-model="form.image_url" placeholder="https://..." />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="4" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="submit" :loading="submitting">提交</el-button>
        <el-button @click="$router.back()">取消</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getShops, createProduct } from '@/api/request'
import { ElMessage } from 'element-plus'

const router = useRouter()
const formRef = ref()
const shops = ref([])
const submitting = ref(false)
const form = reactive({ shop_id: '', title: '', price: 0, stock: 1, image_url: '', description: '' })
const rules = {
  shop_id: [{ required: true, message: '请选择店铺', trigger: 'change' }],
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存', trigger: 'blur' }],
}

onMounted(async () => {
  shops.value = (await getShops())?.data || []
})

async function submit() {
  const valid = await formRef.value.validate().catch(() => {})
  if (!valid) return
  submitting.value = true
  try {
    await createProduct(form)
    ElMessage.success('添加成功')
    router.push('/product/list')
  } finally { submitting.value = false }
}
</script>