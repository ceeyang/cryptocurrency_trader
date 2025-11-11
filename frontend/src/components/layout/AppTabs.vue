<template>
  <div class="tabs">
    <router-link
      v-for="tab in tabs"
      :key="tab.name"
      :to="tab.path"
      class="tab"
      :class="{ active: isActive(tab.name) }"
    >
      {{ tab.label }}
    </router-link>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const appStore = useAppStore()

const tabs = [
  { name: 'Dashboard', path: '/dashboard', label: '仪表盘' },
  { name: 'Market', path: '/market', label: '实时行情' },
  { name: 'Strategy', path: '/strategy', label: '策略管理' },
  { name: 'Backtest', path: '/backtest', label: '回测系统' },
  { name: 'PositionManagement', path: '/position-management', label: '仓位管理' },
  { name: 'Config', path: '/config', label: '配置管理' }
]

const isActive = (tabName) => {
  return route.name === tabName || appStore.currentTab === tabName
}
</script>

<style scoped>
.tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.tab {
  background: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  cursor: pointer;
  text-decoration: none;
  color: #333;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.tab:hover {
  background: #f0f0f0;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.tab.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}
</style>

