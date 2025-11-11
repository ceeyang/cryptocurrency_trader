<template>
  <div class="strategy-view">
    <div class="card">
      <h2>策略管理</h2>
      <div v-if="loading">加载中...</div>
      <div v-else>
        <div v-for="strategy in strategies" :key="strategy.name" class="strategy-item">
          <h3>{{ strategy.display_name }}</h3>
          <p>{{ strategy.description }}</p>
          <div class="strategy-params">
            <strong>参数:</strong> {{ Object.keys(strategy.params).join(', ') }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useStrategyStore } from '@/stores/strategy'
import { storeToRefs } from 'pinia'

const strategyStore = useStrategyStore()
const { strategies, loading } = storeToRefs(strategyStore)

onMounted(() => {
  strategyStore.loadStrategies()
})
</script>

<style scoped>
.strategy-item {
  padding: 15px;
  margin-bottom: 10px;
  background: #f5f5f5;
  border-radius: 5px;
}

.strategy-item h3 {
  margin-bottom: 5px;
  color: #333;
}

.strategy-item p {
  color: #666;
  margin-bottom: 10px;
}

.strategy-params {
  font-size: 12px;
  color: #999;
}
</style>

