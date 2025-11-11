<template>
  <div class="market-view">
    <div class="card">
      <h2>实时行情</h2>
      <div class="form-row">
        <div class="form-group">
          <label>交易对</label>
          <select v-model="symbol">
            <option value="BTC/USDT">BTC/USDT</option>
            <option value="ETH/USDT">ETH/USDT</option>
          </select>
        </div>
        <div class="form-group">
          <label>时间周期</label>
          <select v-model="timeframe">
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
      </div>
      
      <div v-if="ticker" class="stats-grid">
        <div class="stat-card">
          <h3>最新价格</h3>
          <div class="value">{{ ticker.last.toFixed(2) }}</div>
        </div>
        <div class="stat-card">
          <h3>买一价</h3>
          <div class="value">{{ ticker.bid.toFixed(2) }}</div>
        </div>
        <div class="stat-card">
          <h3>卖一价</h3>
          <div class="value">{{ ticker.ask.toFixed(2) }}</div>
        </div>
        <div class="stat-card">
          <h3>24h最高</h3>
          <div class="value">{{ ticker.high.toFixed(2) }}</div>
        </div>
        <div class="stat-card">
          <h3>24h最低</h3>
          <div class="value">{{ ticker.low.toFixed(2) }}</div>
        </div>
        <div class="stat-card">
          <h3>24h成交量</h3>
          <div class="value">{{ ticker.volume.toFixed(2) }}</div>
        </div>
      </div>
    </div>
    
    <div class="card" v-if="ohlcvData.length > 0">
      <h2>K线图</h2>
      <MarketChart :data="ohlcvData" :symbol="symbol" :timeframe="timeframe" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { exchangeApi } from '@/services/api'
import MarketChart from '@/components/charts/MarketChart.vue'

const symbol = ref('BTC/USDT')
const timeframe = ref('1h')
const ticker = ref(null)
const ohlcvData = ref([])
let interval = null

async function loadMarketData() {
  try {
    // 获取行情
    const tickerResponse = await exchangeApi.getTicker(symbol.value)
    if (tickerResponse.success) {
      ticker.value = tickerResponse.ticker
    }
    
    // 获取K线数据
    const ohlcvResponse = await exchangeApi.getOHLCV(symbol.value, timeframe.value, 100)
    if (ohlcvResponse.success) {
      ohlcvData.value = ohlcvResponse.data
    }
  } catch (err) {
    console.error('加载行情数据失败:', err)
  }
}

watch([symbol, timeframe], () => {
  loadMarketData()
})

onMounted(() => {
  loadMarketData()
  interval = setInterval(loadMarketData, 10000)
})

onUnmounted(() => {
  if (interval) {
    clearInterval(interval)
  }
})
</script>

<style scoped>
.market-view {
  /* 样式继承自全局 */
}
</style>

