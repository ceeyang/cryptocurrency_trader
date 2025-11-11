<template>
  <div id="app">
    <AppHeader />
    <div class="container">
      <AppTabs />
      <router-view />
    </div>
  </div>
</template>

<script setup>
import AppHeader from './components/layout/AppHeader.vue'
import AppTabs from './components/layout/AppTabs.vue'
</script>

<style scoped>
#app {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
}
</style>

