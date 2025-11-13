<template>
  <div class="chart-container" ref="chartContainer"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { createChart } from 'lightweight-charts'
import wsService from '@/services/websocket'

const props = defineProps({
  ohlcvData: {
    type: Array,
    required: true
  },
  trades: {
    type: Array,
    default: () => []
  },
  symbol: {
    type: String,
    default: 'BTC/USDT'
  },
  realtime: {
    type: Boolean,
    default: false
  }
})

const chartContainer = ref(null)
let chartInstance = null
let candlestickSeries = null
let resizeObserver = null
let isMounted = false
let currentKlineData = new Map() // 存储当前K线数据，key为时间戳

function drawChart() {
  if (!chartContainer.value || !isMounted) return
  
  // 清理旧的图表和观察器
  if (chartInstance) {
    chartInstance.remove()
    chartInstance = null
  }
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
  
  // 清空容器
  chartContainer.value.innerHTML = ''
  
  // 创建图表
  chartInstance = createChart(chartContainer.value, {
    width: chartContainer.value.clientWidth,
    height: 600,
    layout: {
      background: {
        type: 'solid',
        color: '#ffffff'
      },
      textColor: '#333'
    },
    grid: {
      vertLines: {
        color: '#e0e0e0'
      },
      horzLines: {
        color: '#e0e0e0'
      }
    },
    crosshair: {
      mode: 0
    },
    rightPriceScale: {
      borderColor: '#cccccc'
    },
    timeScale: {
      borderColor: '#cccccc',
      timeVisible: true,
      secondsVisible: false
    }
  })
  
  // 创建K线系列
  candlestickSeries = chartInstance.addCandlestickSeries({
    upColor: '#26a69a',
    downColor: '#ef5350',
    borderVisible: false,
    wickUpColor: '#26a69a',
    wickDownColor: '#ef5350'
  })
  
  // 转换数据格式并存储到 Map 中
  currentKlineData.clear()
  const chartData = props.ohlcvData.map(item => {
    const timestamp = new Date(item.timestamp).getTime() / 1000
    const klineItem = {
      time: timestamp,
      open: item.open,
      high: item.high,
      low: item.low,
      close: item.close
    }
    currentKlineData.set(timestamp, klineItem)
    return klineItem
  })
  
  // 设置数据
  candlestickSeries.setData(chartData)
  
  // 准备标记数据
  const markers = []
  
  props.trades.forEach(trade => {
    const tradeTime = new Date(trade.timestamp).getTime() / 1000
    let closestTime = null
    let minDiff = Infinity
    
    chartData.forEach(item => {
      const diff = Math.abs(item.time - tradeTime)
      if (diff < minDiff) {
        minDiff = diff
        closestTime = item.time
      }
    })
    
    if (closestTime !== null) {
      if (trade.side === 'buy') {
        markers.push({
          time: closestTime,
          position: 'belowBar',
          color: '#26a69a',
          shape: 'arrowUp',
          text: '买入',
          size: 2
        })
      } else if (trade.side === 'sell') {
        const isProfit = trade.pnl >= 0
        markers.push({
          time: closestTime,
          position: 'aboveBar',
          color: isProfit ? '#26a69a' : '#ef5350',
          shape: 'arrowDown',
          text: `卖出 ${trade.pnl >= 0 ? '+' : ''}${trade.pnl.toFixed(2)}`,
          size: 2
        })
      }
    }
  })
  
  // 设置标记
  candlestickSeries.setMarkers(markers)
  
  // 自适应时间轴
  chartInstance.timeScale().fitContent()
  
  // 响应式调整
  resizeObserver = new ResizeObserver(() => {
    if (chartInstance && chartContainer.value && isMounted) {
      try {
        chartInstance.applyOptions({
          width: chartContainer.value.clientWidth
        })
      } catch (e) {
        // 忽略已销毁的图表错误
        console.warn('Chart resize error:', e)
      }
    }
  })
  
  resizeObserver.observe(chartContainer.value)
}

watch(() => [props.ohlcvData, props.trades], () => {
  if (isMounted) {
    drawChart()
  }
}, { deep: true })

// 处理实时K线数据更新
function handleRealtimeKline(data) {
  if (!candlestickSeries || !isMounted) return
  
  try {
    // 将时间戳转换为秒
    const timestamp = Math.floor(data.timestamp / 1000)
    
    const klineItem = {
      time: timestamp,
      open: data.open,
      high: data.high,
      low: data.low,
      close: data.close
    }
    
    // 更新或添加K线数据
    if (currentKlineData.has(timestamp)) {
      // 更新现有K线
      currentKlineData.set(timestamp, klineItem)
      candlestickSeries.update(klineItem)
    } else {
      // 添加新K线
      currentKlineData.set(timestamp, klineItem)
      candlestickSeries.update(klineItem)
    }
  } catch (error) {
    console.error('更新实时K线数据失败:', error)
  }
}

// WebSocket 消息处理函数
function handleWebSocketMessage(data) {
  if (data.type === 'kline' && data.symbol === props.symbol) {
    handleRealtimeKline(data)
  }
}

onMounted(() => {
  isMounted = true
  // 使用 nextTick 确保 DOM 已渲染
  setTimeout(() => {
    if (isMounted) {
      drawChart()
      
      // 如果启用实时更新，连接 WebSocket
      if (props.realtime && props.symbol) {
        wsService.connect().then(() => {
          wsService.subscribe(props.symbol, handleWebSocketMessage)
        }).catch(error => {
          console.error('WebSocket 连接失败:', error)
        })
      }
    }
  }, 0)
})

onUnmounted(() => {
  isMounted = false
  
  // 取消 WebSocket 订阅
  if (props.realtime && props.symbol) {
    wsService.unsubscribe(props.symbol)
  }
  
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
  if (chartInstance) {
    try {
      chartInstance.remove()
    } catch (e) {
      // 忽略已销毁的图表错误
    }
    chartInstance = null
  }
  candlestickSeries = null
  currentKlineData.clear()
})

// 监听 symbol 变化，重新订阅
watch(() => props.symbol, (newSymbol, oldSymbol) => {
  if (props.realtime && isMounted) {
    if (oldSymbol) {
      wsService.unsubscribe(oldSymbol)
    }
    if (newSymbol) {
      wsService.subscribe(newSymbol, handleWebSocketMessage)
    }
  }
})
</script>

<style scoped>
.chart-container {
  position: relative;
  height: 600px;
  width: 100%;
}
</style>

