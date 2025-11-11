<template>
  <div class="chart-container" ref="chartContainer"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { createChart } from 'lightweight-charts'

const props = defineProps({
  ohlcvData: {
    type: Array,
    required: true
  },
  trades: {
    type: Array,
    default: () => []
  }
})

const chartContainer = ref(null)
let chartInstance = null
let resizeObserver = null
let isMounted = false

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
  const candlestickSeries = chartInstance.addCandlestickSeries({
    upColor: '#26a69a',
    downColor: '#ef5350',
    borderVisible: false,
    wickUpColor: '#26a69a',
    wickDownColor: '#ef5350'
  })
  
  // 转换数据格式
  const chartData = props.ohlcvData.map(item => {
    const timestamp = new Date(item.timestamp).getTime() / 1000
    return {
      time: timestamp,
      open: item.open,
      high: item.high,
      low: item.low,
      close: item.close
    }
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

onMounted(() => {
  isMounted = true
  // 使用 nextTick 确保 DOM 已渲染
  setTimeout(() => {
    if (isMounted) {
      drawChart()
    }
  }, 0)
})

onUnmounted(() => {
  isMounted = false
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
})
</script>

<style scoped>
.chart-container {
  position: relative;
  height: 600px;
  width: 100%;
}
</style>

