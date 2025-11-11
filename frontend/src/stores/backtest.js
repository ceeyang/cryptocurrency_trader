/**
 * 回测状态管理
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { backtestApi } from '@/services/api'

export const useBacktestStore = defineStore('backtest', () => {
  // 回测结果
  const results = ref(null)
  const loading = ref(false)
  const error = ref(null)
  
  // 运行回测
  async function runBacktest(params) {
    loading.value = true
    error.value = null
    
    try {
      const response = await backtestApi.runBacktest(params)
      if (response.success) {
        results.value = response.results
      } else {
        error.value = response.error || response.message
      }
    } catch (err) {
      error.value = err.message
    } finally {
      loading.value = false
    }
  }
  
  // 清除结果
  function clearResults() {
    results.value = null
    error.value = null
  }
  
  return {
    results,
    loading,
    error,
    runBacktest,
    clearResults
  }
})

