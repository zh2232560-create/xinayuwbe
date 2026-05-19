<template>
  <div class="page-container">
    <div class="page-header"><h2>AI 配置</h2></div>

    <el-form label-width="140px" style="max-width:600px">
      <el-form-item label="AI 模型">
        <el-select v-model="config.model">
          <el-option label="DeepSeek-V4" value="deepseek-v4" />
          <el-option label="GPT-4" value="gpt-4" />
          <el-option label="通义千问" value="qwen" />
        </el-select>
      </el-form-item>
      <el-form-item label="温度 (Temperature)">
        <el-slider v-model="config.temperature" :min="0" :max="2" :step="0.1" show-input />
      </el-form-item>
      <el-form-item label="最大 Token">
        <el-input-number v-model="config.max_tokens" :min="64" :max="4096" :step="64" />
      </el-form-item>
      <el-form-item label="自动回复">
        <el-switch v-model="config.auto_reply" />
      </el-form-item>
      <el-form-item label="敏感词过滤">
        <el-switch v-model="config.sensitive_filter" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="save">保存配置</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { ElMessage } from 'element-plus'

const config = reactive({
  model: 'deepseek-v4',
  temperature: 0.7,
  max_tokens: 1024,
  auto_reply: true,
  sensitive_filter: true,
})

function save() {
  // TODO: 调用 AI 配置 API
  ElMessage.success('配置已保存')
}
</script>