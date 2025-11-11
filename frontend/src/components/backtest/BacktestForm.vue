<template>
  <form @submit.prevent="handleSubmit" class="backtest-form">
    <div class="form-row">
      <div class="form-group">
        <label>交易对</label>
        <select v-model="formData.symbol" required>
          <option value="BTC/USDT">BTC/USDT</option>
          <option value="ETH/USDT">ETH/USDT</option>
        </select>
      </div>
      <div class="form-group">
        <label>时间周期</label>
        <select v-model="formData.timeframe" required>
          <option value="1m">1分钟</option>
          <option value="5m">5分钟</option>
          <option value="15m">15分钟</option>
          <option value="30m">30分钟</option>
          <option value="1h">1小时</option>
          <option value="4h">4小时</option>
          <option value="1d">1天</option>
          <option value="1w">1周</option>
        </select>
      </div>
      <div class="form-group">
        <label>开始日期</label>
        <input type="date" v-model="formData.start_date" required />
      </div>
      <div class="form-group">
        <label>结束日期</label>
        <input type="date" v-model="formData.end_date" required />
      </div>
    </div>
    
    <div class="form-row">
      <div class="form-group">
        <label>初始资金</label>
        <input type="number" v-model.number="formData.initial_capital" min="1000" step="100" required />
      </div>
      <div class="form-group">
        <label>手续费率</label>
        <input type="number" v-model.number="formData.commission" min="0" max="0.01" step="0.0001" required />
      </div>
      <div class="form-group">
        <label>止损比例</label>
        <input type="number" v-model.number="formData.stop_loss" min="0" max="0.2" step="0.01" required />
      </div>
      <div class="form-group">
        <label>止盈比例</label>
        <input type="number" v-model.number="formData.take_profit" min="0" max="0.2" step="0.01" required />
      </div>
    </div>
    
    <div class="form-row">
      <div class="form-group">
        <label>策略</label>
        <select v-model="formData.strategy_name" @change="handleStrategyChange" required>
          <option value="">请选择策略</option>
          <option v-for="strategy in strategies" :key="strategy.name" :value="strategy.name">
            {{ strategy.display_name }}
          </option>
        </select>
      </div>
      <div v-if="strategyParams.length > 0" class="form-row">
        <div class="form-group" v-for="param in strategyParams" :key="param.key">
          <label>{{ param.description }}</label>
          <input
            type="number"
            v-model.number="formData.strategy_params[param.key]"
            :min="param.min || 0"
            :max="param.max || 1000"
            :step="param.step || 1"
            required
          />
        </div>
      </div>
    </div>
    
    <button type="submit" class="btn" :disabled="loading">
      {{ loading ? '运行中...' : '运行回测' }}
    </button>
  </form>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useStrategyStore } from '@/stores/strategy'
import { useBacktestStore } from '@/stores/backtest'
import { configApi } from '@/services/api'

const emit = defineEmits(['submit'])

const strategyStore = useStrategyStore()
const backtestStore = useBacktestStore()

const strategies = ref([])
const strategyParams = ref([])
const loading = computed(() => backtestStore.loading)

// 计算默认日期：从今天往前一年
function getDefaultDates() {
  const today = new Date()
  const oneYearAgo = new Date(today)
  oneYearAgo.setFullYear(today.getFullYear() - 1)
  
  const formatDate = (date) => {
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    return `${year}-${month}-${day}`
  }
  
  return {
    start_date: formatDate(oneYearAgo),
    end_date: formatDate(today)
  }
}

const defaultDates = getDefaultDates()

const formData = reactive({
  symbol: 'BTC/USDT',
  timeframe: '1h',
  start_date: defaultDates.start_date,
  end_date: defaultDates.end_date,
  initial_capital: 10000,
  commission: 0.001,
  stop_loss: 0.02,
  take_profit: 0.05,
  strategy_name: '',
  strategy_params: {}
})

// 从配置加载默认值
async function loadDefaultConfig() {
  try {
    const response = await configApi.getConfig()
    if (response.success && response.config) {
      const cfg = response.config
      // 更新表单默认值
      if (cfg.trading) {
        formData.symbol = cfg.trading.symbol || formData.symbol
        formData.timeframe = cfg.trading.timeframe || formData.timeframe
        formData.initial_capital = cfg.trading.initial_capital || formData.initial_capital
      }
      if (cfg.risk) {
        formData.stop_loss = cfg.risk.stop_loss || formData.stop_loss
        formData.take_profit = cfg.risk.take_profit || formData.take_profit
      }
      if (cfg.backtest) {
        formData.commission = cfg.backtest.commission || formData.commission
      }
      if (cfg.strategy) {
        formData.strategy_name = cfg.strategy.name || formData.strategy_name
        if (cfg.strategy.name) {
          await handleStrategyChange()
        }
      }
    }
  } catch (err) {
    console.warn('加载默认配置失败:', err)
  }
}

async function loadStrategies() {
  await strategyStore.loadStrategies()
  strategies.value = strategyStore.strategies
}

async function handleStrategyChange() {
  if (formData.strategy_name) {
    await strategyStore.loadStrategy(formData.strategy_name)
    const strategy = strategyStore.selectedStrategy
    if (strategy) {
      strategyParams.value = Object.entries(strategy.params).map(([key, param]) => ({
        key,
        ...param
      }))
      // 初始化参数默认值
      strategyParams.value.forEach(param => {
        if (!formData.strategy_params[param.key]) {
          formData.strategy_params[param.key] = param.default
        }
      })
    }
  } else {
    strategyParams.value = []
    formData.strategy_params = {}
  }
}

function handleSubmit() {
  emit('submit', { ...formData })
}

onMounted(async () => {
  await loadStrategies()
  await loadDefaultConfig()
})
</script>

<style scoped>
.backtest-form {
  max-width: 100%;
}
</style>

