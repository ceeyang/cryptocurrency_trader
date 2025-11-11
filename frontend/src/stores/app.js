/**
 * 应用全局状态管理
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  // 当前激活的标签页
  const currentTab = ref('Dashboard')
  
  // 设置当前标签页
  function setCurrentTab(tab) {
    currentTab.value = tab
  }
  
  return {
    currentTab,
    setCurrentTab
  }
})

