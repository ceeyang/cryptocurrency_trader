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
  
  // 处理数据
  let lastEquity = null
  const processedData = props.data.map(e => {
    if (e.equity != null && e.equity !== undefined) {
      lastEquity = e.equity
    }
    return {
      timestamp: e.timestamp,
      equity: e.equity != null && e.equity !== undefined ? e.equity : lastEquity
    }
  })
  
  const labels = processedData.map(e => {
    const date = new Date(e.timestamp)
    return date.toLocaleDateString('zh-CN')
  })
  
  const equityData = processedData.map(e => e.equity)
  
  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: '资金曲线',
        data: equityData,
        borderColor: 'rgb(102, 126, 234)',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        fill: true,
        tension: 0.4,
        spanGaps: true,
        pointRadius: 0,
        pointHoverRadius: 4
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
          type: 'linear',
          display: true,
          position: 'left',
          title: {
            display: true,
            text: '资金 (USDT)'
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
              return '资金: ' + context.parsed.y.toFixed(2) + ' USDT'
            }
          }
        }
      }
    }
  })
}

watch(() => props.data, () => {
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

