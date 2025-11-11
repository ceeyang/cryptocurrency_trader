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
  Legend
} from 'chart.js'

Chart.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  LineController,
  Title,
  Tooltip,
  Legend
)

const props = defineProps({
  data: {
    type: Array,
    required: true
  },
  symbol: {
    type: String,
    default: 'BTC/USDT'
  },
  timeframe: {
    type: String,
    default: '1h'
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
  
  const labels = props.data.map(d => {
    const date = new Date(d.timestamp)
    return date.toLocaleString('zh-CN', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit'
    })
  })
  
  const prices = props.data.map(d => d.close)
  
  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: `${props.symbol} (${props.timeframe})`,
        data: prices,
        borderColor: 'rgb(102, 126, 234)',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        fill: true,
        tension: 0.4
      }]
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
          display: true,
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
        }
      }
    }
  })
}

watch(() => [props.data, props.symbol, props.timeframe], () => {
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

