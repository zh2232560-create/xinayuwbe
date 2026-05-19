/**
 * WebSocket 连接管理
 * 用于实时聊天消息推送
 */

let ws = null
let reconnectTimer = null
const listeners = {}

export function connectWebSocket(sessionId) {
  const token = localStorage.getItem('token')
  const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = import.meta.env.VITE_WS_HOST || location.host
  const url = `${protocol}//${host}/ws/chat/${sessionId}?token=${token}`

  ws = new WebSocket(url)

  ws.onopen = () => {
    console.log('[WS] 已连接', sessionId)
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
  }

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      const type = data.type || 'message'
      if (listeners[type]) {
        listeners[type].forEach(fn => fn(data.payload || data))
      }
    } catch {
      // 非 JSON 消息忽略
    }
  }

  ws.onclose = () => {
    console.log('[WS] 断开')
    // 自动重连
    reconnectTimer = setTimeout(() => {
      connectWebSocket(sessionId)
    }, 5000)
  }

  ws.onerror = (err) => {
    console.error('[WS] 错误', err)
    ws?.close()
  }
}

export function disconnectWebSocket() {
  if (reconnectTimer) {
    clearTimeout(reconnectTimer)
    reconnectTimer = null
  }
  if (ws) {
    ws.close()
    ws = null
  }
}

export function onWsMessage(type, fn) {
  if (!listeners[type]) listeners[type] = []
  listeners[type].push(fn)
  return () => {
    listeners[type] = listeners[type].filter(f => f !== fn)
  }
}

export function sendWsMessage(data) {
  if (ws?.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(data))
  }
}