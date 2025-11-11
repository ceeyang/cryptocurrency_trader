<template>
  <div class="backtest-view">
    <!-- 回测表单 -->
    <div class="card">
      <h2>回测参数设置</h2>
      <BacktestForm @submit="handleBacktest" />
    </div>
    
    <!-- 回测结果 -->
    <div v-if="results" class="results">
      <BacktestResults :results="results" />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useBacktestStore } from '@/stores/backtest'
import BacktestForm from '@/components/backtest/BacktestForm.vue'
import BacktestResults from '@/components/backtest/BacktestResults.vue'

const backtestStore = useBacktestStore()
const results = computed(() => backtestStore.results)

async function handleBacktest(params) {
  await backtestStore.runBacktest(params)
}
</script>

<style scoped>
.results {
  margin-top: 20px;
}
</style>

