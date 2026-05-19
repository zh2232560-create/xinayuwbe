import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getShops, bindShop, unbindShop } from '@/api/request'

export const useShopStore = defineStore('shop', () => {
  const shops = ref([])

  async function fetchShops() {
    const res = await getShops()
    if (res.ok) shops.value = res.data
    return res
  }

  async function bind(name, cookie, platform, proxyIp) {
    const res = await bindShop(name, cookie, platform, proxyIp)
    if (res.ok) await fetchShops()
    return res
  }

  async function unbind(id) {
    const res = await unbindShop(id)
    if (res.ok) await fetchShops()
    return res
  }

  return { shops, fetchShops, bind, unbind }
})