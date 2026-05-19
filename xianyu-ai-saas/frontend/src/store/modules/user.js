import { defineStore } from 'pinia'
import { ref } from 'vue'
import { login, register, getUserInfo } from '@/api/user'
import { getTenant, getSubscription } from '@/api/request'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)
  const tenantInfo = ref(null)
  const subscription = ref(null)

  async function loginAction(email, password) {
    const res = await login(email, password)
    if (res.ok) {
      token.value = res.data.token
      userInfo.value = res.data
      localStorage.setItem('token', res.data.token)
    }
    return res
  }

  async function registerAction(email, password, tenantName) {
    const res = await register(email, password, tenantName)
    if (res.ok) {
      token.value = res.data.token
      userInfo.value = res.data
      localStorage.setItem('token', res.data.token)
    }
    return res
  }

  async function fetchUserInfo() {
    const res = await getUserInfo()
    if (res.ok) {
      userInfo.value = res.data
    }
    return res
  }

  async function fetchTenant() {
    const res = await getTenant()
    if (res.ok) tenantInfo.value = res.data
    return res
  }

  async function fetchSubscription() {
    const res = await getSubscription()
    if (res.ok) subscription.value = res.data
    return res
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    tenantInfo.value = null
    subscription.value = null
    localStorage.removeItem('token')
  }

  return {
    token, userInfo, tenantInfo, subscription,
    loginAction, registerAction, fetchUserInfo, fetchTenant, fetchSubscription, logout,
  }
})