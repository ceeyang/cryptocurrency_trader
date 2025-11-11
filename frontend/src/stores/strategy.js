/**
 * 策略状态管理
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { strategyApi } from '@/services/api'

export const useStrategyStore = defineStore('strategy', () => {
  // 策略列表
  const strategies = ref([])
  const loading = ref(false)
  const selectedStrategy = ref(null)
  
  // 加载策略列表
  async function loadStrategies() {
    loading.value = true
    try {
      const response = await strategyApi.getStrategies()
      if (response.success) {
        strategies.value = response.strategies
      }
    } catch (err) {
      console.error('加载策略列表失败:', err)
    } finally {
      loading.value = false
    }
  }
  
  // 加载策略详情
  async function loadStrategy(name) {
    loading.value = true
    try {
      const response = await strategyApi.getStrategy(name)
      if (response.success) {
        selectedStrategy.value = response.strategy
      }
    } catch (err) {
      console.error('加载策略详情失败:', err)
    } finally {
      loading.value = false
    }
  }
  
  return {
    strategies,
    loading,
    selectedStrategy,
    loadStrategies,
    loadStrategy
  }
})

