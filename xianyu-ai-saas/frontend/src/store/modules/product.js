import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useProductStore = defineStore('product', () => {
  const products = ref([])
  const currentProduct = ref(null)

  function setProducts(list) {
    products.value = list
  }

  function setCurrentProduct(product) {
    currentProduct.value = product
  }

  return { products, currentProduct, setProducts, setCurrentProduct }
})