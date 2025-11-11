<template>
  <div class="trades-table-container">
    <table class="trades-table">
      <thead>
        <tr>
          <th>时间</th>
          <th>方向</th>
          <th>价格</th>
          <th>数量</th>
          <th>盈亏</th>
          <th>盈亏%</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="trade in sellTrades" :key="trade.timestamp">
          <td>{{ formatDate(trade.timestamp) }}</td>
          <td>
            <span :class="trade.side === 'buy' ? 'positive' : 'negative'">
              {{ trade.side === 'buy' ? '买入' : '卖出' }}
            </span>
          </td>
          <td>{{ trade.price.toFixed(2) }}</td>
          <td>{{ trade.amount.toFixed(6) }}</td>
          <td :class="trade.pnl >= 0 ? 'positive' : 'negative'">
            {{ trade.pnl >= 0 ? '+' : '' }}{{ trade.pnl.toFixed(2) }}
          </td>
          <td :class="trade.pnl_percent >= 0 ? 'positive' : 'negative'">
            {{ trade.pnl_percent >= 0 ? '+' : '' }}{{ trade.pnl_percent.toFixed(2) }}%
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  trades: {
    type: Array,
    default: () => []
  }
})

const sellTrades = computed(() => {
  return props.trades.filter(t => t.side === 'sell')
})

function formatDate(timestamp) {
  return new Date(timestamp).toLocaleString('zh-CN')
}
</script>

<style scoped>
.trades-table-container {
  max-height: 400px;
  overflow-y: auto;
}

.trades-table {
  width: 100%;
  border-collapse: collapse;
}

.trades-table th,
.trades-table td {
  padding: 10px;
  text-align: left;
  border-bottom: 1px solid #e0e0e0;
}

.trades-table th {
  background: #f8f9fa;
  font-weight: 600;
  color: #333;
  position: sticky;
  top: 0;
}
</style>

