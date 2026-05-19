import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useDeliveryStore = defineStore('delivery', () => {
  const orders = ref([])

  function setOrders(list) {
    orders.value = list
  }

  return { orders, setOrders }
})