<template>
  <div class="chat-window">
    <!-- 会话信息 -->
    <div class="chat-header">
      <div>
        <strong>{{ session?.buyer_name || '加载中...' }}</strong>
        <span style="margin-left:12px;color:#909399;font-size:13px">{{ session?.product_title }}</span>
      </div>
      <div>
        <el-button size="small" type="primary" @click="doAiReply" :loading="aiLoading">AI 回复</el-button>
        <el-button size="small" @click="$router.push('/chat/list')">返回</el-button>
      </div>
    </div>

    <!-- 消息列表 -->
    <div class="chat-body" ref="chatBodyRef">
      <div v-for="msg in messages" :key="msg.id" class="chat-msg-wrapper" :class="msg.sender_type">
        <div class="chat-msg" :class="msg.sender_type">
          <div class="msg-content">{{ msg.content }}</div>
          <div class="msg-time">{{ formatShortDate(msg.created_at) }}</div>
        </div>
      </div>
      <div v-if="!messages.length" class="empty-msg">暂无消息</div>
    </div>

    <!-- 输入区 -->
    <div class="chat-footer">
      <el-input
        v-model="newMsg"
        type="textarea"
        :rows="3"
        placeholder="输入回复内容..."
        @keydown.enter.meta="send"
        @keydown.enter.ctrl="send"
      />
      <div style="margin-top:8px;display:flex;justify-content:space-between;align-items:center">
        <span style="font-size:12px;color:#909399">Cmd/Ctrl + Enter 发送</span>
        <el-button type="primary" @click="send" :disabled="!newMsg.trim()">发送</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { getSessions, getMessages, sendMessage, aiReply } from '@/api/request'
import { formatShortDate } from '@/utils/format'
import { ElMessage } from 'element-plus'

const route = useRoute()
const chatBodyRef = ref()
const messages = ref([])
const session = ref(null)
const newMsg = ref('')
const aiLoading = ref(false)

onMounted(async () => {
  const id = route.params.id
  const [sessionRes, msgRes] = await Promise.all([
    getSessions({ page: 1, page_size: 1 }),
    getMessages(id),
  ])
  const sessions = sessionRes?.data || []
  session.value = sessions.find(s => s.id == id) || { buyer_name: '买家' }
  messages.value = msgRes?.data || []
  scrollToBottom()
})

function scrollToBottom() {
  nextTick(() => {
    if (chatBodyRef.value) {
      chatBodyRef.value.scrollTop = chatBodyRef.value.scrollHeight
    }
  })
}

async function send() {
  if (!newMsg.value.trim()) return
  const content = newMsg.value
  newMsg.value = ''
  try {
    await sendMessage(route.params.id, content)
    const res = await getMessages(route.params.id)
    messages.value = res?.data || []
    scrollToBottom()
  } catch { /* error handled by interceptor */ }
}

async function doAiReply() {
  aiLoading.value = true
  try {
    await aiReply(route.params.id)
    const res = await getMessages(route.params.id)
    messages.value = res?.data || []
    scrollToBottom()
  } finally { aiLoading.value = false }
}
</script>

<style scoped>
.chat-window { display: flex; flex-direction: column; height: calc(100vh - 140px); background: #fff; border-radius: 8px; }
.chat-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 16px 20px; border-bottom: 1px solid #eee;
}
.chat-body { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; }
.chat-msg-wrapper { display: flex; flex-direction: column; }
.chat-msg-wrapper.seller,
.chat-msg-wrapper.ai { align-items: flex-end; }
.chat-msg-wrapper.buyer { align-items: flex-start; }
.msg-content { white-space: pre-wrap; word-break: break-word; }
.msg-time { font-size: 11px; color: #999; margin-top: 4px; text-align: right; }
.empty-msg { text-align: center; color: #909399; margin-top: 40px; }
.chat-footer { padding: 16px 20px; border-top: 1px solid #eee; }
</style>