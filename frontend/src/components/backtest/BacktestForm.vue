<template>
  <form @submit.prevent="handleSubmit" class="backtest-form">
    <div class="form-row">
      <div class="form-group">
        <label>交易对</label>
        <select v-model="formData.symbol" @change="handleSymbolChange" required>
          <option value="BTC/USDT">BTC/USDT</option>
          <option value="ETH/USDT">ETH/USDT</option>
          <option value="SOL/USDT">SOL/USDT</option>
          <option value="BNB/USDT">BNB/USDT</option>
          <option value="ADA/USDT">ADA/USDT</option>
          <option value="DOT/USDT">DOT/USDT</option>
          <option value="LINK/USDT">LINK/USDT</option>
          <option value="MATIC/USDT">MATIC/USDT</option>
        </select>
        <div v-if="symbolAllocation" class="allocation-info">
          <small>
            💡 仓位管理参考信息（仅供参考，不影响回测）：
            <br>
            分配资金: {{ formatCurrency(symbolAllocation.allocated_capital) }} USDT
            ({{ (symbolAllocation.allocation_percent * 100).toFixed(1) }}%)
            | 每笔开仓: {{ formatCurrency(symbolAllocation.position_size) }} USDT
            <span v-if="symbolAllocation.leverage > 1">
              ({{ symbolAllocation.leverage }}x 杠杆: {{ formatCurrency(symbolAllocation.position_size * symbolAllocation.leverage) }})
            </span>
          </small>
        </div>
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
        <label>初始资金 (USDT) <span class="required">*</span></label>
        <input type="number" v-model.number="formData.initial_capital" min="1000" step="100" required />
        <small class="form-hint">回测使用的资金，与仓位管理无关</small>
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
        <label>开仓比例</label>
        <input 
          type="number" 
          v-model.number="formData.position_size_percent" 
          min="0.01" 
          max="1" 
          step="0.01"
        />
        <small class="form-hint">每笔交易使用资金的比例（0.2 = 20%），留空则使用配置管理中的默认值</small>
      </div>
      <div class="form-group">
        <label>杠杆倍数</label>
        <input 
          type="number" 
          v-model.number="formData.leverage" 
          min="1" 
          max="100" 
          step="0.1"
        />
        <small class="form-hint">杠杆倍数（1.0 = 无杠杆），留空则使用配置管理中的默认值</small>
      </div>
    </div>
    
    <div class="form-row">
      <div class="form-group">
        <label>策略配置</label>
        <select v-model="selectedConfigId" @change="handleConfigChange">
          <option value="">使用自定义策略</option>
          <option v-for="config in strategyConfigs" :key="config.id" :value="config.id">
            {{ config.name }} ({{ getStrategyDisplayName(config.strategy_name) }})
          </option>
        </select>
        <small class="form-hint">选择已保存的策略配置，或选择"使用自定义策略"手动配置</small>
      </div>
    </div>
    
    <div v-if="!selectedConfigId" class="form-row">
      <div class="form-group">
        <label>策略类型</label>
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
    
    <div v-else class="config-preview">
      <div class="config-info-card">
        <h4>已选择策略配置：{{ selectedConfig?.name }}</h4>
        <p v-if="selectedConfig?.description">{{ selectedConfig.description }}</p>
        <div class="config-params-preview">
          <strong>策略类型：</strong>{{ getStrategyDisplayName(selectedConfig?.strategy_name) }}<br>
          <strong>参数：</strong>
          <span v-for="(value, key) in selectedConfig?.params" :key="key" class="param-badge">
            {{ key }}: {{ value }}
          </span>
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
import { configApi, strategyConfigApi, strategyApi, positionManagementApi } from '@/services/api'

const emit = defineEmits(['submit'])

const strategyStore = useStrategyStore()
const backtestStore = useBacktestStore()

const strategies = ref([])
const strategyParams = ref([])
const strategyConfigs = ref([])
const selectedConfigId = ref('')
const selectedConfig = ref(null)
const symbolAllocation = ref(null)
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
  strategy_params: {},
  position_size_percent: null,  // null表示使用配置中的默认值
  leverage: null  // null表示使用配置中的默认值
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
        // 如果表单中没有设置，则使用配置中的默认值
        if (formData.position_size_percent === null) {
          formData.position_size_percent = cfg.backtest.position_size_percent || null
        }
        if (formData.leverage === null) {
          formData.leverage = cfg.backtest.leverage || null
        }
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

// 加载策略配置列表
async function loadStrategyConfigs() {
  try {
    const response = await strategyConfigApi.getConfigs()
    if (response.success) {
      strategyConfigs.value = response.configs || []
    }
  } catch (err) {
    console.warn('加载策略配置失败:', err)
  }
}

// 处理策略配置选择变化
async function handleConfigChange() {
  if (!selectedConfigId.value) {
    selectedConfig.value = null
    formData.strategy_name = ''
    formData.strategy_params = {}
    strategyParams.value = []
    return
  }
  
  try {
    const response = await strategyConfigApi.getConfig(selectedConfigId.value)
    if (response.success && response.config) {
      selectedConfig.value = response.config
      formData.strategy_name = response.config.strategy_name
      formData.strategy_params = { ...response.config.params }
    }
  } catch (err) {
    console.error('加载策略配置详情失败:', err)
    selectedConfigId.value = ''
    selectedConfig.value = null
  }
}

// 获取策略显示名称
function getStrategyDisplayName(strategyName) {
  const strategy = strategies.value.find(s => s.name === strategyName)
  return strategy ? strategy.display_name : strategyName
}

// 处理交易对变化（不再从仓位管理读取资金，仅显示参考信息）
async function handleSymbolChange() {
  symbolAllocation.value = null
  if (formData.symbol) {
    try {
      const response = await positionManagementApi.getSymbolAllocation(formData.symbol)
      if (response.success && response.allocation) {
        symbolAllocation.value = response.allocation
        // 不再自动更新初始资金，仅作为参考信息显示
      }
    } catch (err) {
      // 币种未配置，不显示分配信息
      symbolAllocation.value = null
    }
  }
}

// 格式化货币
function formatCurrency(value) {
  return Number(value).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

function handleSubmit() {
  // 构建提交数据
  const submitData = { ...formData }
  
  // 如果选择了策略配置，使用配置中的策略信息
  if (selectedConfig.value) {
    submitData.strategy_name = selectedConfig.value.strategy_name
    submitData.strategy_params = selectedConfig.value.params
  }
  
  // 如果开仓比例或杠杆倍数为null，则不传递（让后端使用配置中的默认值）
  if (submitData.position_size_percent === null) {
    delete submitData.position_size_percent
  }
  if (submitData.leverage === null) {
    delete submitData.leverage
  }
  
  emit('submit', submitData)
}

onMounted(async () => {
  await Promise.all([
    loadStrategies(),
    loadStrategyConfigs(),
    loadDefaultConfig()
  ])
  // 加载当前交易对的分配信息
  if (formData.symbol) {
    await handleSymbolChange()
  }
})
</script>

<style scoped>
.backtest-form {
  max-width: 100%;
}

.form-hint {
  display: block;
  margin-top: 5px;
  font-size: 12px;
  color: #666;
}

.config-preview {
  margin: 15px 0;
}

.config-info-card {
  padding: 15px;
  background: #f0f4ff;
  border: 1px solid #667eea;
  border-radius: 8px;
}

.config-info-card h4 {
  margin: 0 0 10px 0;
  color: #667eea;
  font-size: 16px;
}

.config-info-card p {
  margin: 10px 0;
  color: #666;
  font-size: 14px;
}

.config-params-preview {
  margin-top: 10px;
  font-size: 14px;
  line-height: 1.8;
}

.param-badge {
  display: inline-block;
  margin: 4px 8px 4px 0;
  padding: 4px 10px;
  background: white;
  border-radius: 4px;
  border: 1px solid #667eea;
  color: #667eea;
  font-size: 12px;
}

.allocation-info {
  margin-top: 8px;
  padding: 8px;
  background: #f0f4ff;
  border-radius: 4px;
  border-left: 3px solid #667eea;
}

.allocation-info small {
  color: #667eea;
  font-size: 12px;
  line-height: 1.5;
}
</style>

