import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useChatStore = defineStore('chat', () => {
  const sessions = ref([])
  const currentSessionId = ref(null)
  const messages = ref([])

  function setSessions(list) {
    sessions.value = list
  }

  function setCurrentSession(id) {
    currentSessionId.value = id
  }

  function setMessages(list) {
    messages.value = list
  }

  function appendMessage(msg) {
    messages.value.push(msg)
  }

  return { sessions, currentSessionId, messages, setSessions, setCurrentSession, setMessages, appendMessage }
})