/**
 * API 服务层
 * 统一管理所有 API 请求
 */
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'

// 创建 axios 实例
const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
apiClient.interceptors.request.use(
  config => {
    // 可以在这里添加 token 等
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    return Promise.reject(error)
  }
)

// 回测 API
export const backtestApi = {
  // 运行回测
  runBacktest(params) {
    return apiClient.post('/backtest/run', params)
  },
  
  // 获取支持的时间周期
  getTimeframes() {
    return apiClient.get('/backtest/timeframes')
  }
}

// 策略 API
export const strategyApi = {
  // 获取策略列表
  getStrategies() {
    return apiClient.get('/strategy/list')
  },
  
  // 获取策略详情
  getStrategy(name) {
    return apiClient.get(`/strategy/${name}`)
  },
  
  // 创建策略实例
  createStrategy(data) {
    return apiClient.post('/strategy/create', data)
  }
}

// 交易所 API
export const exchangeApi = {
  // 获取行情
  getTicker(symbol) {
    return apiClient.get(`/exchange/ticker/${symbol}`)
  },
  
  // 获取K线数据
  getOHLCV(symbol, timeframe, limit = 100) {
    return apiClient.get(`/exchange/ohlcv/${symbol}`, {
      params: { timeframe, limit }
    })
  }
}

// 配置 API
export const configApi = {
  // 获取配置
  getConfig() {
    return apiClient.get('/config/')
  },
  
  // 更新配置
  updateConfig(config) {
    return apiClient.put('/config/', { config })
  }
}

// 监控 API
export const monitorApi = {
  // 获取监控信息
  getMonitorInfo() {
    return apiClient.get('/monitor/')
  }
}

export default apiClient

