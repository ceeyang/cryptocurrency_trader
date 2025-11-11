<template>
  <div class="config-view">
    <div class="card">
      <h2>配置管理</h2>
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <form v-else @submit.prevent="saveConfig" class="config-form">
        <!-- 交易所配置 -->
        <div class="config-section">
          <h3>交易所配置</h3>
          <div class="form-row">
            <div class="form-group">
              <label>交易所名称</label>
              <select v-model="config.exchange.name">
                <option value="binance">Binance</option>
                <option value="okx">OKX</option>
                <option value="huobi">Huobi</option>
              </select>
            </div>
            <div class="form-group">
              <label>沙盒模式</label>
              <select v-model="config.exchange.sandbox">
                <option :value="true">是</option>
                <option :value="false">否</option>
              </select>
            </div>
            <div class="form-group">
              <label>API Key</label>
              <input type="text" v-model="config.exchange.api_key" placeholder="从环境变量读取" />
            </div>
            <div class="form-group">
              <label>API Secret</label>
              <input type="password" v-model="config.exchange.api_secret" placeholder="从环境变量读取" />
            </div>
            <div class="form-group">
              <label>超时时间 (ms)</label>
              <input type="number" v-model.number="config.exchange.timeout" min="1000" step="1000" />
            </div>
            <div class="form-group">
              <label>限流</label>
              <select v-model="config.exchange.rate_limit">
                <option :value="true">启用</option>
                <option :value="false">禁用</option>
              </select>
            </div>
          </div>
        </div>

        <!-- 交易配置 -->
        <div class="config-section">
          <h3>交易配置</h3>
          <div class="form-row">
            <div class="form-group">
              <label>交易对</label>
              <input type="text" v-model="config.trading.symbol" />
            </div>
            <div class="form-group">
              <label>时间周期</label>
              <select v-model="config.trading.timeframe">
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
              <label>初始资金</label>
              <input type="number" v-model.number="config.trading.initial_capital" min="1000" step="1000" />
            </div>
            <div class="form-group">
              <label>最大仓位比例</label>
              <input type="number" v-model.number="config.trading.max_position_size" min="0.01" max="1" step="0.01" />
            </div>
            <div class="form-group">
              <label>最小订单大小</label>
              <input type="number" v-model.number="config.trading.min_order_size" min="1" step="1" />
            </div>
          </div>
        </div>

        <!-- 策略配置 -->
        <div class="config-section">
          <h3>策略配置</h3>
          <div class="form-row">
            <div class="form-group">
              <label>策略名称</label>
              <select v-model="config.strategy.name">
                <option value="SimpleMA">简单移动平均策略</option>
                <option value="EMA">指数移动平均策略</option>
                <option value="RSI">RSI超买超卖策略</option>
                <option value="MACD">MACD交叉策略</option>
                <option value="Bollinger">布林带突破策略</option>
                <option value="Momentum">动量策略</option>
              </select>
            </div>
          </div>
          <div v-if="config.strategy.params" class="form-row">
            <div class="form-group" v-for="(value, key) in config.strategy.params" :key="key">
              <label>{{ getParamLabel(key) }}</label>
              <input
                type="number"
                v-model.number="config.strategy.params[key]"
                :min="getParamMin(key)"
                :max="getParamMax(key)"
                :step="getParamStep(key)"
              />
            </div>
          </div>
        </div>

        <!-- 风险配置 -->
        <div class="config-section">
          <h3>风险配置</h3>
          <div class="form-row">
            <div class="form-group">
              <label>止损比例</label>
              <input type="number" v-model.number="config.risk.stop_loss" min="0" max="0.2" step="0.01" />
            </div>
            <div class="form-group">
              <label>止盈比例</label>
              <input type="number" v-model.number="config.risk.take_profit" min="0" max="0.2" step="0.01" />
            </div>
            <div class="form-group">
              <label>最大回撤</label>
              <input type="number" v-model.number="config.risk.max_drawdown" min="0" max="1" step="0.01" />
            </div>
            <div class="form-group">
              <label>最大持仓数</label>
              <input type="number" v-model.number="config.risk.max_positions" min="1" max="10" step="1" />
            </div>
          </div>
        </div>

        <!-- 回测配置 -->
        <div class="config-section">
          <h3>回测配置</h3>
          <div class="form-row">
            <div class="form-group">
              <label>手续费率</label>
              <input type="number" v-model.number="config.backtest.commission" min="0" max="0.01" step="0.0001" />
            </div>
            <div class="form-group">
              <label>默认开仓比例</label>
              <input type="number" v-model.number="config.backtest.position_size_percent" min="0.01" max="1" step="0.01" />
              <small class="form-hint">每笔交易使用资金的比例（0.2 = 20%）</small>
            </div>
            <div class="form-group">
              <label>默认杠杆倍数</label>
              <input type="number" v-model.number="config.backtest.leverage" min="1" max="100" step="0.1" />
              <small class="form-hint">杠杆倍数（1.0 = 无杠杆）</small>
            </div>
            <div class="form-group">
              <label>开始日期</label>
              <input type="date" v-model="config.backtest.start_date" />
            </div>
            <div class="form-group">
              <label>结束日期</label>
              <input type="date" v-model="config.backtest.end_date" />
            </div>
          </div>
        </div>

        <!-- 日志配置 -->
        <div class="config-section">
          <h3>日志配置</h3>
          <div class="form-row">
            <div class="form-group">
              <label>日志级别</label>
              <select v-model="config.logging.level">
                <option value="DEBUG">DEBUG</option>
                <option value="INFO">INFO</option>
                <option value="WARNING">WARNING</option>
                <option value="ERROR">ERROR</option>
              </select>
            </div>
            <div class="form-group">
              <label>日志文件</label>
              <input type="text" v-model="config.logging.file" />
            </div>
            <div class="form-group">
              <label>最大文件大小 (字节)</label>
              <input type="number" v-model.number="config.logging.max_bytes" min="1024" step="1024" />
            </div>
            <div class="form-group">
              <label>备份文件数</label>
              <input type="number" v-model.number="config.logging.backup_count" min="1" max="20" step="1" />
            </div>
          </div>
        </div>

        <div style="margin-top: 20px;">
          <button type="submit" class="btn" :disabled="saving">
            {{ saving ? '保存中...' : '保存配置' }}
          </button>
          <button type="button" class="btn" @click="loadConfig" style="margin-left: 10px; background: #6c757d;">
            重置
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { configApi } from '@/services/api'

const loading = ref(false)
const saving = ref(false)
const error = ref(null)
const config = reactive({
  exchange: {
    name: 'binance',
    sandbox: true,
    api_key: '',
    api_secret: '',
    timeout: 30000,
    rate_limit: true
  },
  trading: {
    symbol: 'BTC/USDT',
    timeframe: '1h',
    initial_capital: 10000,
    max_position_size: 0.1,
    min_order_size: 10
  },
  strategy: {
    name: 'SimpleMA',
    params: {}
  },
  risk: {
    stop_loss: 0.02,
    take_profit: 0.04,
    max_drawdown: 0.1,
    max_positions: 3
  },
  backtest: {
    commission: 0.001,
    position_size_percent: 0.2,
    leverage: 1.0,
    start_date: '',
    end_date: ''
  },
  logging: {
    level: 'INFO',
    file: 'logs/trader.log',
    max_bytes: 10485760,
    backup_count: 5
  }
})

function getParamLabel(key) {
  const labels = {
    fast_period: '快速周期',
    slow_period: '慢速周期',
    period: '周期',
    oversold: '超卖阈值',
    overbought: '超买阈值',
    signal_period: '信号周期',
    std_dev: '标准差倍数',
    rsi_period: 'RSI周期',
    ema_period: 'EMA周期',
    rsi_oversold: 'RSI超卖阈值',
    rsi_overbought: 'RSI超买阈值'
  }
  return labels[key] || key
}

function getParamMin(key) {
  if (key.includes('period')) return 1
  if (key.includes('threshold') || key.includes('oversold') || key.includes('overbought')) return 10
  if (key === 'std_dev') return 1.0
  return 0
}

function getParamMax(key) {
  if (key.includes('period')) return 200
  if (key.includes('oversold')) return 50
  if (key.includes('overbought')) return 90
  if (key === 'std_dev') return 3.0
  return 1000
}

function getParamStep(key) {
  if (key === 'std_dev') return 0.1
  if (key.includes('threshold') || key.includes('oversold') || key.includes('overbought')) return 1
  return 1
}

async function loadConfig() {
  loading.value = true
  error.value = null
  try {
    const response = await configApi.getConfig()
    if (response.success) {
      // 深度合并配置
      Object.assign(config.exchange, response.config.exchange || {})
      Object.assign(config.trading, response.config.trading || {})
      Object.assign(config.strategy, response.config.strategy || {})
      Object.assign(config.risk, response.config.risk || {})
      Object.assign(config.backtest, response.config.backtest || {})
      Object.assign(config.logging, response.config.logging || {})
      
      // 确保 params 是对象
      if (!config.strategy.params || typeof config.strategy.params !== 'object') {
        config.strategy.params = {}
      }
    }
  } catch (err) {
    error.value = '加载配置失败: ' + err.message
  } finally {
    loading.value = false
  }
}

async function saveConfig() {
  saving.value = true
  error.value = null
  try {
    const response = await configApi.updateConfig(config)
    if (response.success) {
      alert('配置保存成功！配置已更新到 config.yaml 文件')
      await loadConfig() // 重新加载确认
    } else {
      error.value = response.error || '保存失败'
    }
  } catch (err) {
    error.value = '保存配置失败: ' + err.message
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.config-view {
  /* 继承全局样式 */
}

.config-form {
  max-width: 100%;
}

.config-section {
  margin-bottom: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.config-section h3 {
  margin-bottom: 15px;
  color: #333;
  font-size: 18px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 8px;
}

.loading, .error {
  text-align: center;
  padding: 20px;
  color: #666;
}

.error {
  color: #ef4444;
  background: #fee;
  border-radius: 5px;
  padding: 15px;
}

.form-hint {
  display: block;
  margin-top: 5px;
  font-size: 12px;
  color: #666;
}
</style>

