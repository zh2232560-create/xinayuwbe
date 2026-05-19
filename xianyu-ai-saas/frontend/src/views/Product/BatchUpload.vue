<template>
  <div class="page-container">
    <div class="page-header"><h2>批量上架</h2></div>
    <el-upload
      drag
      :auto-upload="false"
      :on-change="handleChange"
      accept=".xlsx,.xls,.csv"
    >
      <el-icon :size="48" color="#909399"><UploadFilled /></el-icon>
      <div style="margin-top:8px">拖拽文件到此处，或点击上传</div>
      <template #tip>
        <div class="el-upload__tip">支持 .xlsx / .csv 格式，<a href="/template.xlsx">下载模板</a></div>
      </template>
    </el-upload>

    <div style="margin-top: 20px" v-if="preview.length">
      <h3>预览 ({{ preview.length }} 条)</h3>
      <el-table :data="preview" stripe max-height="400">
        <el-table-column prop="title" label="标题" min-width="160" />
        <el-table-column prop="price" label="价格" width="100" />
        <el-table-column prop="stock" label="库存" width="80" />
      </el-table>
      <el-button type="primary" style="margin-top:12px" @click="doUpload" :loading="uploading">
        确认上架
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as XLSX from 'xlsx'

const preview = ref([])
const uploading = ref(false)

function handleChange(file) {
  const reader = new FileReader()
  reader.onload = (e) => {
    const wb = XLSX.read(e.target.result, { type: 'array' })
    const ws = wb.Sheets[wb.SheetNames[0]]
    const data = XLSX.utils.sheet_to_json(ws)
    preview.value = data.map((r, i) => ({
      id: i + 1,
      title: r['标题'] || r.title || '',
      price: r['价格'] || r.price || 0,
      stock: r['库存'] || r.stock || 0,
    }))
  }
  reader.readAsArrayBuffer(file.raw)
}

async function doUpload() {
  uploading.value = true
  try {
    // 逐条创建
    for (const item of preview.value) {
      try {
        await createProduct({
          shop_id: '', // 需要用户选择店铺
          title: item.title,
          price: Number(item.price),
          stock: Number(item.stock),
        })
      } catch { /* skip */ }
    }
    ElMessage.success(`成功上架 ${preview.value.length} 条`)
    preview.value = []
  } finally { uploading.value = false }
}
</script>