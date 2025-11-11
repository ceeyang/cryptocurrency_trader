<template>
  <div class="strategy-view">
    <!-- 策略配置列表 -->
    <div class="card">
      <div class="card-header">
        <h2>策略配置管理</h2>
        <button class="btn btn-primary" @click="showCreateForm = true">
          <span>+</span> 新建策略配置
        </button>
      </div>
      
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <div v-else-if="strategyConfigs.length === 0" class="empty-state">
        <p>暂无策略配置，点击"新建策略配置"创建第一个配置</p>
      </div>
      <div v-else class="configs-list">
        <div v-for="config in strategyConfigs" :key="config.id" class="config-item">
          <div class="config-info">
            <h3>{{ config.name }}</h3>
            <p class="config-meta">
              <span class="strategy-type">{{ getStrategyDisplayName(config.strategy_name) }}</span>
              <span class="config-date">{{ formatDate(config.created_at) }}</span>
            </p>
            <p v-if="config.description" class="config-description">{{ config.description }}</p>
            <div class="config-params">
              <strong>参数：</strong>
              <span v-for="(value, key) in config.params" :key="key" class="param-tag">
                {{ key }}: {{ value }}
              </span>
            </div>
          </div>
          <div class="config-actions">
            <button class="btn btn-sm" @click="editConfig(config)">编辑</button>
            <button class="btn btn-sm btn-danger" @click="deleteConfig(config.id)">删除</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 策略配置表单（创建/编辑） -->
    <div v-if="showCreateForm || editingConfig" class="card">
      <div class="card-header">
        <h2>{{ editingConfig ? '编辑策略配置' : '新建策略配置' }}</h2>
        <button class="btn btn-sm" @click="cancelForm">取消</button>
      </div>
      
      <form @submit.prevent="saveConfig" class="strategy-config-form">
        <div class="form-group">
          <label>配置名称 <span class="required">*</span></label>
          <input 
            type="text" 
            v-model="formData.name" 
            placeholder="例如：BTC短线策略"
            required
          />
        </div>
        
        <div class="form-group">
          <label>配置描述</label>
          <textarea 
            v-model="formData.description" 
            placeholder="描述这个策略配置的用途和特点"
            rows="3"
          ></textarea>
        </div>
        
        <div class="form-group">
          <label>策略类型 <span class="required">*</span></label>
          <select v-model="formData.strategy_name" @change="handleStrategyTypeChange" required>
            <option value="">请选择策略类型</option>
            <option v-for="strategy in strategies" :key="strategy.name" :value="strategy.name">
              {{ strategy.display_name }}
            </option>
          </select>
        </div>
        
        <div v-if="formData.strategy_name && strategyParams.length > 0" class="form-group">
          <label>策略参数 <span class="required">*</span></label>
          <div class="params-grid">
            <div v-for="param in strategyParams" :key="param.key" class="param-input">
              <label>{{ param.description || param.key }}</label>
              <input
                type="number"
                v-model.number="formData.params[param.key]"
                :min="param.min || 0"
                :max="param.max || 1000"
                :step="param.step || 1"
                required
              />
              <span class="param-hint">
                默认值: {{ param.default }}, 范围: {{ param.min || 0 }} - {{ param.max || 1000 }}
              </span>
            </div>
          </div>
        </div>
        
        <div class="form-actions">
          <button type="submit" class="btn btn-primary" :disabled="saving">
            {{ saving ? '保存中...' : '保存配置' }}
          </button>
          <button type="button" class="btn" @click="cancelForm">取消</button>
        </div>
      </form>
    </div>

    <!-- 可用策略列表（参考） -->
    <div class="card">
      <h2>可用策略类型</h2>
      <div v-if="strategiesLoading" class="loading">加载中...</div>
      <div v-else class="strategies-list">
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
import { ref, reactive, onMounted, computed } from 'vue'
import { useStrategyStore } from '@/stores/strategy'
import { strategyConfigApi, strategyApi } from '@/services/api'

const strategyStore = useStrategyStore()

// 状态
const loading = ref(false)
const strategiesLoading = ref(false)
const saving = ref(false)
const error = ref(null)
const showCreateForm = ref(false)
const editingConfig = ref(null)

// 数据
const strategyConfigs = ref([])
const strategies = ref([])
const strategyParams = ref([])

// 表单数据
const formData = reactive({
  name: '',
  description: '',
  strategy_name: '',
  params: {}
})

// 加载策略配置列表
async function loadConfigs() {
  loading.value = true
  error.value = null
  try {
    const response = await strategyConfigApi.getConfigs()
    if (response.success) {
      strategyConfigs.value = response.configs || []
    }
  } catch (err) {
    error.value = '加载策略配置失败: ' + err.message
  } finally {
    loading.value = false
  }
}

// 加载策略列表
async function loadStrategies() {
  strategiesLoading.value = true
  try {
    const response = await strategyApi.getStrategies()
    if (response.success) {
      strategies.value = response.strategies || []
    }
  } catch (err) {
    console.error('加载策略列表失败:', err)
  } finally {
    strategiesLoading.value = false
  }
}

// 处理策略类型变化
async function handleStrategyTypeChange() {
  if (!formData.strategy_name) {
    strategyParams.value = []
    formData.params = {}
    return
  }
  
  try {
    const response = await strategyApi.getStrategy(formData.strategy_name)
    if (response.success && response.strategy) {
      const strategy = response.strategy
      strategyParams.value = Object.entries(strategy.params).map(([key, param]) => ({
        key,
        ...param
      }))
      
      // 初始化参数默认值
      formData.params = {}
      strategyParams.value.forEach(param => {
        formData.params[param.key] = param.default
      })
    }
  } catch (err) {
    console.error('加载策略参数失败:', err)
  }
}

// 编辑配置
function editConfig(config) {
  editingConfig.value = config
  formData.name = config.name
  formData.description = config.description || ''
  formData.strategy_name = config.strategy_name
  formData.params = { ...config.params }
  
  // 加载策略参数定义
  handleStrategyTypeChange()
  
  // 滚动到表单
  setTimeout(() => {
    const formCard = document.querySelector('.strategy-config-form')?.closest('.card')
    if (formCard) {
      formCard.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
  }, 100)
}

// 保存配置
async function saveConfig() {
  saving.value = true
  error.value = null
  
  try {
    const configData = {
      name: formData.name,
      strategy_name: formData.strategy_name,
      params: formData.params,
      description: formData.description || null
    }
    
    let response
    if (editingConfig.value) {
      // 更新配置
      response = await strategyConfigApi.updateConfig(editingConfig.value.id, configData)
    } else {
      // 创建配置
      response = await strategyConfigApi.createConfig(configData)
    }
    
    if (response.success) {
      await loadConfigs()
      cancelForm()
      alert(editingConfig.value ? '策略配置更新成功！' : '策略配置创建成功！')
    } else {
      error.value = response.error || '保存失败'
    }
  } catch (err) {
    error.value = '保存策略配置失败: ' + err.message
  } finally {
    saving.value = false
  }
}

// 删除配置
async function deleteConfig(configId) {
  if (!confirm('确定要删除这个策略配置吗？')) {
    return
  }
  
  try {
    const response = await strategyConfigApi.deleteConfig(configId)
    if (response.success) {
      await loadConfigs()
      alert('策略配置删除成功！')
    } else {
      error.value = response.error || '删除失败'
    }
  } catch (err) {
    error.value = '删除策略配置失败: ' + err.message
  }
}

// 取消表单
function cancelForm() {
  showCreateForm.value = false
  editingConfig.value = null
  formData.name = ''
  formData.description = ''
  formData.strategy_name = ''
  formData.params = {}
  strategyParams.value = []
}

// 获取策略显示名称
function getStrategyDisplayName(strategyName) {
  const strategy = strategies.value.find(s => s.name === strategyName)
  return strategy ? strategy.display_name : strategyName
}

// 格式化日期
function formatDate(dateString) {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(async () => {
  await Promise.all([
    loadConfigs(),
    loadStrategies()
  ])
})
</script>

<style scoped>
.strategy-view {
  max-width: 1200px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h2 {
  margin: 0;
}

.btn-primary {
  background: #667eea;
  color: white;
}

.btn-primary:hover {
  background: #5568d3;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 14px;
}

.btn-danger {
  background: #ef4444;
  color: white;
}

.btn-danger:hover {
  background: #dc2626;
}

.loading, .error {
  text-align: center;
  padding: 20px;
}

.error {
  color: #ef4444;
  background: #fee;
  border-radius: 5px;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #666;
}

.configs-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.config-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
  transition: all 0.3s;
}

.config-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border-color: #667eea;
}

.config-info {
  flex: 1;
}

.config-info h3 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 18px;
}

.config-meta {
  display: flex;
  gap: 15px;
  margin-bottom: 10px;
  font-size: 14px;
  color: #666;
}

.strategy-type {
  background: #667eea;
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.config-date {
  color: #999;
}

.config-description {
  margin: 10px 0;
  color: #666;
  font-size: 14px;
}

.config-params {
  margin-top: 10px;
  font-size: 14px;
}

.param-tag {
  display: inline-block;
  margin: 4px 8px 4px 0;
  padding: 4px 8px;
  background: white;
  border-radius: 4px;
  border: 1px solid #ddd;
  font-size: 12px;
}

.config-actions {
  display: flex;
  gap: 10px;
}

.strategy-config-form {
  max-width: 800px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #333;
}

.required {
  color: #ef4444;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.form-group textarea {
  resize: vertical;
}

.params-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 15px;
}

.param-input {
  display: flex;
  flex-direction: column;
}

.param-input label {
  font-size: 14px;
  margin-bottom: 5px;
}

.param-hint {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.strategies-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.strategy-item {
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
}

.strategy-item h3 {
  margin: 0 0 10px 0;
  color: #333;
  font-size: 16px;
}

.strategy-item p {
  margin: 10px 0;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.strategy-params {
  margin-top: 10px;
  font-size: 12px;
  color: #999;
}
</style>
