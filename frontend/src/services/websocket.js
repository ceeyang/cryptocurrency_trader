/**
 * WebSocket 服务
 * 用于连接后端 WebSocket 获取实时行情数据
 */

const WS_BASE = import.meta.env.VITE_WS_BASE || 'ws://localhost:8000/api'

class WebSocketService {
  constructor() {
    this.ws = null
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 5
    this.reconnectDelay = 3000
    this.subscriptions = new Set()
    this.messageHandlers = new Map()
    this.isConnecting = false
  }

  /**
   * 连接 WebSocket
   */
  connect() {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      console.log('WebSocket 已连接')
      return Promise.resolve()
    }

    if (this.isConnecting) {
      return Promise.reject(new Error('正在连接中...'))
    }

    this.isConnecting = true

    return new Promise((resolve, reject) => {
      try {
        const wsUrl = `${WS_BASE}/ws/market`
        console.log('连接 WebSocket:', wsUrl)
        
        this.ws = new WebSocket(wsUrl)

        this.ws.onopen = () => {
          console.log('WebSocket 连接成功')
          this.isConnecting = false
          this.reconnectAttempts = 0
          
          // 重新订阅之前的交易对
          this.subscriptions.forEach(symbol => {
            this.subscribe(symbol)
          })
          
          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data)
            this.handleMessage(data)
          } catch (error) {
            console.error('解析 WebSocket 消息失败:', error)
          }
        }

        this.ws.onerror = (error) => {
          console.error('WebSocket 错误:', error)
          this.isConnecting = false
          reject(error)
        }

        this.ws.onclose = () => {
          console.log('WebSocket 连接关闭')
          this.isConnecting = false
          this.ws = null
          
          // 自动重连
          if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++
            console.log(`尝试重连 (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`)
            setTimeout(() => {
              this.connect().catch(console.error)
            }, this.reconnectDelay)
          } else {
            console.error('WebSocket 重连次数已达上限')
          }
        }
      } catch (error) {
        this.isConnecting = false
        reject(error)
      }
    })
  }

  /**
   * 断开连接
   */
  disconnect() {
    if (this.ws) {
      // 取消所有订阅
      this.subscriptions.forEach(symbol => {
        this.unsubscribe(symbol)
      })
      
      this.ws.close()
      this.ws = null
      this.subscriptions.clear()
      this.messageHandlers.clear()
    }
  }

  /**
   * 订阅交易对
   * @param {string} symbol - 交易对，如 'BTC/USDT'
   * @param {Function} onMessage - 消息处理函数
   */
  subscribe(symbol, onMessage) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      // 如果未连接，先连接
      this.connect().then(() => {
        this.subscribe(symbol, onMessage)
      }).catch(console.error)
      return
    }

    // 注册消息处理器
    if (onMessage) {
      if (!this.messageHandlers.has(symbol)) {
        this.messageHandlers.set(symbol, [])
      }
      this.messageHandlers.get(symbol).push(onMessage)
    }

    // 如果已经订阅，不需要重复订阅
    if (this.subscriptions.has(symbol)) {
      return
    }

    // 发送订阅消息
    const message = {
      action: 'subscribe',
      symbol: symbol
    }

    this.ws.send(JSON.stringify(message))
    this.subscriptions.add(symbol)
    console.log(`订阅交易对: ${symbol}`)
  }

  /**
   * 取消订阅交易对
   * @param {string} symbol - 交易对
   */
  unsubscribe(symbol) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      return
    }

    if (!this.subscriptions.has(symbol)) {
      return
    }

    // 发送取消订阅消息
    const message = {
      action: 'unsubscribe',
      symbol: symbol
    }

    this.ws.send(JSON.stringify(message))
    this.subscriptions.delete(symbol)
    this.messageHandlers.delete(symbol)
    console.log(`取消订阅交易对: ${symbol}`)
  }

  /**
   * 处理收到的消息
   * @param {Object} data - 消息数据
   */
  handleMessage(data) {
    // 处理订阅确认消息
    if (data.type === 'subscribed' || data.type === 'unsubscribed') {
      console.log(`订阅状态: ${data.type}, 交易对: ${data.symbol}`)
      return
    }

    // 处理错误消息
    if (data.type === 'error') {
      console.error('WebSocket 错误:', data.message)
      return
    }

    // 处理行情数据
    if (data.type === 'ticker' || data.type === 'kline') {
      const symbol = data.symbol
      const handlers = this.messageHandlers.get(symbol) || []
      
      handlers.forEach(handler => {
        try {
          handler(data)
        } catch (error) {
          console.error('处理消息失败:', error)
        }
      })
    }
  }

  /**
   * 检查连接状态
   */
  isConnected() {
    return this.ws && this.ws.readyState === WebSocket.OPEN
  }
}

// 创建单例
const wsService = new WebSocketService()

export default wsService

