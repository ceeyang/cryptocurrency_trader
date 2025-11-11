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

// 策略配置 API
export const strategyConfigApi = {
  // 获取所有策略配置
  getConfigs() {
    return apiClient.get('/strategy-config/list')
  },
  
  // 获取指定策略配置
  getConfig(configId) {
    return apiClient.get(`/strategy-config/${configId}`)
  },
  
  // 创建策略配置
  createConfig(data) {
    return apiClient.post('/strategy-config/', data)
  },
  
  // 更新策略配置
  updateConfig(configId, data) {
    return apiClient.put(`/strategy-config/${configId}`, data)
  },
  
  // 删除策略配置
  deleteConfig(configId) {
    return apiClient.delete(`/strategy-config/${configId}`)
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

// 仓位管理 API
export const positionManagementApi = {
  // 获取仓位管理配置
  getConfig() {
    return apiClient.get('/position-management/')
  },
  
  // 更新仓位管理配置
  updateConfig(data) {
    return apiClient.put('/position-management/', data)
  },
  
  // 获取指定币种的分配信息
  getSymbolAllocation(symbol) {
    return apiClient.get(`/position-management/symbol/${symbol}`)
  },
  
  // 添加币种
  addSymbol(data) {
    return apiClient.post('/position-management/symbol', data)
  },
  
  // 更新币种分配
  updateSymbol(symbol, data) {
    return apiClient.put(`/position-management/symbol/${symbol}`, data)
  },
  
  // 删除币种
  removeSymbol(symbol) {
    return apiClient.delete(`/position-management/symbol/${symbol}`)
  }
}

export default apiClient

