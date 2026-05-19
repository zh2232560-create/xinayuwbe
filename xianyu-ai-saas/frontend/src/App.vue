<template>
  <router-view />
</template>

<script setup>
import { onMounted } from 'vue'
import { useUserStore } from '@/store/modules/user'

const userStore = useUserStore()

onMounted(async () => {
  // 读取本地 Token 并验证
  const token = localStorage.getItem('token')
  if (token) {
    try {
      await userStore.fetchUserInfo()
    } catch {
      localStorage.removeItem('token')
    }
  }
})
</script>