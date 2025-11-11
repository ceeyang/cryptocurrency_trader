<template>
  <div class="dashboard-view">
    <div class="card">
      <h2>系统监控</h2>
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <div v-else-if="monitorInfo" class="stats-grid">
        <template v-if="monitorInfo.exchange">
          <div class="stat-card">
            <h3>交易所</h3>
            <div class="value">{{ monitorInfo.exchange.name }}</div>
          </div>
          <div class="stat-card">
            <h3>交易对</h3>
            <div class="value">{{ monitorInfo.trading.symbol }}</div>
          </div>
          <div class="stat-card">
            <h3>时间周期</h3>
            <div class="value">{{ monitorInfo.trading.timeframe }}</div>
          </div>
          <div class="stat-card">
            <h3>初始资金</h3>
            <div class="value">{{ monitorInfo.trading.initial_capital.toFixed(2) }}</div>
          </div>
          <div class="stat-card">
            <h3>策略</h3>
            <div class="value">{{ monitorInfo.strategy.name }}</div>
          </div>
          <div class="stat-card">
            <h3>止损比例</h3>
            <div class="value">{{ (monitorInfo.risk.stop_loss * 100).toFixed(1) }}%</div>
          </div>
          <div class="stat-card">
            <h3>止盈比例</h3>
            <div class="value">{{ (monitorInfo.risk.take_profit * 100).toFixed(1) }}%</div>
          </div>
          <div class="stat-card">
            <h3>最大回撤</h3>
            <div class="value">{{ (monitorInfo.risk.max_drawdown * 100).toFixed(1) }}%</div>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { monitorApi } from '@/services/api'

const monitorInfo = ref(null)
const loading = ref(false)
const error = ref(null)
let interval = null

async function loadDashboard() {
  loading.value = true
  error.value = null
  try {
    const response = await monitorApi.getMonitorInfo()
    if (response.success) {
      monitorInfo.value = response.data
    } else {
      error.value = response.error || '加载失败'
    }
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadDashboard()
  interval = setInterval(loadDashboard, 5000)
})

onUnmounted(() => {
  if (interval) {
    clearInterval(interval)
  }
})
</script>

<style scoped>
.loading, .error {
  text-align: center;
  padding: 20px;
  color: #666;
}

.error {
  color: #ef4444;
}
</style>

