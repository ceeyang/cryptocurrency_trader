<template>
  <div class="chart-container">
    <canvas ref="chartCanvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import {
  Chart,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  LineController,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'

Chart.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  LineController,
  Title,
  Tooltip,
  Legend,
  Filler
)

const props = defineProps({
  data: {
    type: Array,
    required: true
  },
  trades: {
    type: Array,
    default: () => []
  }
})

const chartCanvas = ref(null)
let chartInstance = null
let isMounted = false

function drawChart() {
  if (!chartCanvas.value || !isMounted) return
  
  if (chartInstance) {
    try {
      chartInstance.destroy()
    } catch (e) {
      // 忽略已销毁的图表错误
    }
    chartInstance = null
  }
  
  const ctx = chartCanvas.value.getContext('2d')
  
  // 处理价格数据
  let lastPrice = null
  const processedData = props.data.map(e => {
    if (e.price != null && e.price !== undefined) {
      lastPrice = e.price
    }
    return {
      timestamp: e.timestamp,
      price: e.price != null && e.price !== undefined ? e.price : lastPrice
    }
  })
  
  const labels = processedData.map(e => {
    const date = new Date(e.timestamp)
    return date.toLocaleDateString('zh-CN')
  })
  
  const priceData = processedData.map(e => e.price)
  
  // 准备交易标记点
  const buyPoints = new Array(priceData.length).fill(null)
  const sellPoints = new Array(priceData.length).fill(null)
  const tradeInfoMap = {}
  
  props.trades.forEach(trade => {
    const tradeTime = new Date(trade.timestamp).getTime()
    let closestIndex = -1
    let minDiff = Infinity
    
    processedData.forEach((item, index) => {
      const itemTime = new Date(item.timestamp).getTime()
      const diff = Math.abs(itemTime - tradeTime)
      if (diff < minDiff) {
        minDiff = diff
        closestIndex = index
      }
    })
    
    if (closestIndex >= 0) {
      if (trade.side === 'buy') {
        buyPoints[closestIndex] = trade.price
        tradeInfoMap[`buy_${closestIndex}`] = trade
      } else if (trade.side === 'sell') {
        sellPoints[closestIndex] = trade.price
        tradeInfoMap[`sell_${closestIndex}`] = trade
      }
    }
  })
  
  const datasets = [{
    label: '价格',
    data: priceData,
    borderColor: 'rgb(118, 75, 162)',
    backgroundColor: 'rgba(118, 75, 162, 0.1)',
    fill: true,
    tension: 0.4,
    spanGaps: true,
    pointRadius: 0,
    pointHoverRadius: 4
  }]
  
  if (buyPoints.some(p => p !== null)) {
    datasets.push({
      label: '开仓',
      data: buyPoints,
      borderColor: 'rgb(16, 185, 129)',
      backgroundColor: 'rgb(16, 185, 129)',
      pointRadius: 6,
      pointHoverRadius: 8,
      showLine: false
    })
  }
  
  if (sellPoints.some(p => p !== null)) {
    datasets.push({
      label: '平仓',
      data: sellPoints,
      borderColor: 'rgb(239, 68, 68)',
      backgroundColor: 'rgb(239, 68, 68)',
      pointRadius: 6,
      pointHoverRadius: 8,
      showLine: false
    })
  }
  
  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: 'index',
        intersect: false
      },
      scales: {
        x: {
          display: true,
          title: {
            display: true,
            text: '时间'
          }
        },
        y: {
          type: 'linear',
          display: true,
          position: 'left',
          title: {
            display: true,
            text: '价格 (USDT)'
          }
        }
      },
      plugins: {
        legend: {
          display: true,
          position: 'top'
        },
        tooltip: {
          mode: 'index',
          intersect: false,
          callbacks: {
            label: function(context) {
              const datasetLabel = context.dataset.label || ''
              const value = context.parsed.y
              
              if (datasetLabel === '价格') {
                return '价格: ' + value.toFixed(2) + ' USDT'
              }
              
              if (datasetLabel === '开仓' && value !== null) {
                const trade = tradeInfoMap[`buy_${context.dataIndex}`]
                if (trade) {
                  return [
                    '开仓价格: ' + trade.price.toFixed(2) + ' USDT',
                    '数量: ' + trade.amount.toFixed(6),
                    '价值: ' + trade.value.toFixed(2) + ' USDT'
                  ]
                }
              }
              
              if (datasetLabel === '平仓' && value !== null) {
                const trade = tradeInfoMap[`sell_${context.dataIndex}`]
                if (trade) {
                  return [
                    '平仓价格: ' + trade.price.toFixed(2) + ' USDT',
                    '盈亏: ' + (trade.pnl >= 0 ? '+' : '') + trade.pnl.toFixed(2) + ' USDT',
                    '盈亏比例: ' + (trade.pnl_percent >= 0 ? '+' : '') + trade.pnl_percent.toFixed(2) + '%'
                  ]
                }
              }
              
              return datasetLabel + ': ' + value.toFixed(2)
            }
          }
        }
      }
    }
  })
}

watch(() => [props.data, props.trades], () => {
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
  if (chartInstance) {
    try {
      chartInstance.destroy()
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
  height: 400px;
}
</style>

