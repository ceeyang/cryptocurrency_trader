<template>
  <div class="backtest-results">
    <!-- 统计信息 -->
    <div class="card">
      <h2>回测结果统计</h2>
      <div class="stats-grid">
        <div class="stat-card" v-for="(value, key) in summary" :key="key">
          <h3>{{ getLabel(key) }}</h3>
          <div class="value" :class="getValueClass(key, value)">
            {{ formatValue(key, value) }}
          </div>
        </div>
      </div>
    </div>
    
    <!-- 资金曲线 -->
    <div class="card" v-if="results.equity_curve && results.equity_curve.length > 0">
      <h2>资金曲线</h2>
      <EquityChart :data="results.equity_curve" />
    </div>
    
    <!-- TradingView 图表 -->
    <div class="card" v-if="results.ohlcv_data && results.ohlcv_data.length > 0">
      <h2>TradingView 图表</h2>
      <TradingViewChart :ohlcv-data="results.ohlcv_data" :trades="results.trades" />
    </div>
    
    <!-- 交易记录 -->
    <div class="card">
      <h2>交易记录</h2>
      <TradesTable :trades="results.trades" />
    </div>
  </div>
</template>

<script setup>
import TradesTable from '@/components/backtest/TradesTable.vue'
import EquityChart from '@/components/charts/EquityChart.vue'
import TradingViewChart from '@/components/charts/TradingViewChart.vue'
import { computed } from 'vue'

const props = defineProps({
  results: {
    type: Object,
    required: true
  }
})

const summary = computed(() => {
  const rawSummary = props.results.summary || {}
  // 过滤掉不需要显示的字段
  const { trades, equity_curve, ...filteredSummary } = rawSummary
  return filteredSummary
})

function getLabel(key) {
  const labels = {
    initial_capital: '初始资金',
    final_capital: '最终资金',
    total_return: '总收益率',
    total_pnl: '总盈亏',
    total_trades: '交易次数',
    win_rate: '胜率',
    max_drawdown: '最大回撤',
    total_commission: '总手续费'
  }
  return labels[key] || key
}

function formatValue(key, value) {
  if (typeof value === 'number') {
    if (key.includes('percent') || key.includes('rate') || key.includes('drawdown') || key.includes('return')) {
      return value.toFixed(2) + '%'
    }
    return value.toFixed(2)
  }
  return value
}

function getValueClass(key, value) {
  if (key === 'total_return' || key === 'total_pnl') {
    return value >= 0 ? 'positive' : 'negative'
  }
  if (key === 'max_drawdown') {
    return 'negative'
  }
  return ''
}
</script>

<style scoped>
.backtest-results {
  margin-top: 20px;
}
</style>

