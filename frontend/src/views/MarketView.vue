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
      <TradingViewChart 
        :ohlcv-data="ohlcvData" 
        :symbol="symbol" 
        :timeframe="timeframe"
        :realtime="true"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { exchangeApi } from '@/services/api'
import TradingViewChart from '@/components/charts/TradingViewChart.vue'
import wsService from '@/services/websocket'

const symbol = ref('BTC/USDT')
const timeframe = ref('1h')
const ticker = ref(null)
const ohlcvData = ref([])
let interval = null

// 处理 WebSocket 实时行情数据
function handleTickerUpdate(data) {
  if (data.type === 'ticker' && data.symbol === symbol.value) {
    ticker.value = {
      last: data.last,
      bid: data.bid,
      ask: data.ask,
      high: data.high,
      low: data.low,
      volume: data.volume,
      timestamp: data.timestamp
    }
  }
}

async function loadMarketData() {
  try {
    // 获取行情（初始加载）
    const tickerResponse = await exchangeApi.getTicker(symbol.value)
    if (tickerResponse.success) {
      ticker.value = tickerResponse.ticker
    }
    
    // 获取K线数据（初始加载）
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
  
  // 重新订阅 WebSocket
  if (wsService.isConnected()) {
    wsService.unsubscribe(symbol.value)
    wsService.subscribe(symbol.value, handleTickerUpdate)
  }
})

onMounted(() => {
  // 初始加载数据
  loadMarketData()
  
  // 连接 WebSocket 并订阅实时行情
  wsService.connect().then(() => {
    wsService.subscribe(symbol.value, handleTickerUpdate)
  }).catch(error => {
    console.error('WebSocket 连接失败:', error)
    // 如果 WebSocket 连接失败，使用轮询方式
    interval = setInterval(loadMarketData, 10000)
  })
})

onUnmounted(() => {
  // 取消 WebSocket 订阅
  if (wsService.isConnected()) {
    wsService.unsubscribe(symbol.value)
  }
  
  // 清除轮询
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

