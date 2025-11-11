<template>
  <div class="position-management-view">
    <div class="card">
      <h2>仓位管理配置</h2>
      
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else-if="error" class="error">{{ error }}</div>
      <form v-else @submit.prevent="saveConfig" class="position-form">
        <!-- 总资金配置 -->
        <div class="form-section">
          <h3>总资金配置</h3>
          <div class="form-group">
            <label>账户总资金 (USDT) <span class="required">*</span></label>
            <input 
              type="number" 
              v-model.number="config.total_capital" 
              min="1000" 
              step="100"
              required
            />
            <small class="form-hint">设置账户的总资金，将按比例分配给各个币种</small>
          </div>
        </div>

        <!-- 默认开仓比例和杠杆 -->
        <div class="form-section">
          <h3>默认开仓设置</h3>
          <div class="form-row">
            <div class="form-group">
              <label>默认开仓比例 <span class="required">*</span></label>
              <input 
                type="number" 
                v-model.number="config.default_position_size_percent" 
                min="0.01" 
                max="1" 
                step="0.01"
                required
              />
              <small class="form-hint">每笔交易使用分配资金的百分比（0.2 = 20%）</small>
            </div>
            <div class="form-group">
              <label>杠杆倍数 <span class="required">*</span></label>
              <input 
                type="number" 
                v-model.number="config.leverage" 
                min="1" 
                max="100" 
                step="0.1"
                required
              />
              <small class="form-hint">杠杆倍数（1.0 = 无杠杆，2.0 = 2倍杠杆）</small>
            </div>
          </div>
        </div>

        <!-- 币种分配 -->
        <div class="form-section">
          <div class="section-header">
            <h3>币种资金分配</h3>
            <button type="button" class="btn btn-sm btn-primary" @click="showAddSymbolForm = true">
              + 添加币种
            </button>
          </div>
          
          <div v-if="config.symbols.length === 0" class="empty-state">
            <p>暂无币种分配，点击"添加币种"开始配置</p>
          </div>
          
          <div v-else class="symbols-list">
            <div v-for="(symbol, index) in config.symbols" :key="index" class="symbol-item">
              <div class="symbol-info">
                <div class="symbol-header">
                  <h4>{{ symbol.symbol }}</h4>
                  <span class="allocation-badge">
                    {{ (symbol.allocation_percent * 100).toFixed(1) }}%
                  </span>
                </div>
                <div class="symbol-details">
                  <div class="detail-item">
                    <span class="label">分配资金：</span>
                    <span class="value">{{ formatCurrency(symbol.allocated_capital) }} USDT</span>
                  </div>
                  <div class="detail-item">
                    <span class="label">每笔开仓：</span>
                    <span class="value">
                      {{ formatCurrency(calculatePositionSize(symbol)) }} USDT
                      <span v-if="config.leverage > 1" class="leverage-info">
                        ({{ config.leverage }}x 杠杆: {{ formatCurrency(calculatePositionSize(symbol) * config.leverage) }})
                      </span>
                    </span>
                  </div>
                </div>
              </div>
              <div class="symbol-actions">
                <button 
                  type="button" 
                  class="btn btn-sm" 
                  @click="editSymbol(index)"
                >
                  编辑
                </button>
                <button 
                  type="button" 
                  class="btn btn-sm btn-danger" 
                  @click="removeSymbol(index)"
                >
                  删除
                </button>
              </div>
            </div>
          </div>
          
          <!-- 总分配比例提示 -->
          <div class="allocation-summary">
            <div class="summary-item">
              <span class="label">已分配比例：</span>
              <span class="value" :class="getTotalAllocationClass()">
                {{ (totalAllocation * 100).toFixed(2) }}%
              </span>
            </div>
            <div class="summary-item">
              <span class="label">剩余比例：</span>
              <span class="value" :class="getRemainingAllocationClass()">
                {{ ((1 - totalAllocation) * 100).toFixed(2) }}%
              </span>
            </div>
          </div>
        </div>

        <!-- 保存按钮 -->
        <div class="form-actions">
          <button type="submit" class="btn btn-primary" :disabled="saving">
            {{ saving ? '保存中...' : '保存配置' }}
          </button>
          <button type="button" class="btn" @click="loadConfig">重置</button>
        </div>
      </form>
    </div>

    <!-- 添加/编辑币种对话框 -->
    <div v-if="showAddSymbolForm || editingSymbolIndex !== null" class="modal-overlay" @click="closeSymbolForm">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>{{ editingSymbolIndex !== null ? '编辑币种分配' : '添加币种' }}</h3>
          <button class="close-btn" @click="closeSymbolForm">×</button>
        </div>
        <form @submit.prevent="saveSymbol" class="symbol-form">
          <div class="form-group">
            <label>交易对 <span class="required">*</span></label>
            <select 
              v-model="symbolForm.symbol" 
              :disabled="editingSymbolIndex !== null"
              required
            >
              <option value="">请选择交易对</option>
              <option value="BTC/USDT">BTC/USDT</option>
              <option value="ETH/USDT">ETH/USDT</option>
              <option value="SOL/USDT">SOL/USDT</option>
              <option value="BNB/USDT">BNB/USDT</option>
              <option value="ADA/USDT">ADA/USDT</option>
              <option value="DOT/USDT">DOT/USDT</option>
              <option value="LINK/USDT">LINK/USDT</option>
              <option value="MATIC/USDT">MATIC/USDT</option>
            </select>
          </div>
          <div class="form-group">
            <label>分配比例 <span class="required">*</span></label>
            <input 
              type="number" 
              v-model.number="symbolForm.allocation_percent" 
              min="0.01" 
              max="1" 
              step="0.01"
              required
            />
            <small class="form-hint">
              该币种占总资金的比例（0.2 = 20%）
              <br>
              当前剩余可分配：{{ ((1 - totalAllocation + (editingSymbolIndex !== null ? config.symbols[editingSymbolIndex]?.allocation_percent || 0 : 0)) * 100).toFixed(2) }}%
            </small>
          </div>
          <div class="form-actions">
            <button type="submit" class="btn btn-primary" :disabled="savingSymbol">
              {{ savingSymbol ? '保存中...' : '保存' }}
            </button>
            <button type="button" class="btn" @click="closeSymbolForm">取消</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { positionManagementApi } from '@/services/api'

const loading = ref(false)
const saving = ref(false)
const savingSymbol = ref(false)
const error = ref(null)
const showAddSymbolForm = ref(false)
const editingSymbolIndex = ref(null)

const config = reactive({
  total_capital: 10000.0,
  symbols: [],
  default_position_size_percent: 0.2,
  leverage: 1.0
})

const symbolForm = reactive({
  symbol: '',
  allocation_percent: 0.2
})

// 计算总分配比例
const totalAllocation = computed(() => {
  return config.symbols.reduce((sum, s) => sum + (s.allocation_percent || 0), 0)
})

// 计算每笔开仓金额
function calculatePositionSize(symbol) {
  const allocatedCapital = symbol.allocated_capital || 0
  const positionSizePercent = config.default_position_size_percent || 0.2
  return allocatedCapital * positionSizePercent
}

// 格式化货币
function formatCurrency(value) {
  return Number(value).toLocaleString('zh-CN', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })
}

// 获取总分配比例样式类
function getTotalAllocationClass() {
  if (totalAllocation.value > 1.0) return 'error'
  if (totalAllocation.value === 1.0) return 'success'
  return 'warning'
}

// 获取剩余比例样式类
function getRemainingAllocationClass() {
  const remaining = 1 - totalAllocation.value
  if (remaining < 0) return 'error'
  if (remaining === 0) return 'success'
  return ''
}

// 加载配置
async function loadConfig() {
  loading.value = true
  error.value = null
  try {
    const response = await positionManagementApi.getConfig()
    if (response.success && response.config) {
      Object.assign(config, {
        total_capital: response.config.total_capital || 10000.0,
        symbols: response.config.symbols || [],
        default_position_size_percent: response.config.default_position_size_percent || 0.2,
        leverage: response.config.leverage || 1.0
      })
      
      // 重新计算分配资金
      updateAllocatedCapital()
    }
  } catch (err) {
    error.value = '加载配置失败: ' + err.message
  } finally {
    loading.value = false
  }
}

// 更新分配资金
function updateAllocatedCapital() {
  config.symbols.forEach(symbol => {
    symbol.allocated_capital = config.total_capital * symbol.allocation_percent
  })
}

// 保存配置
async function saveConfig() {
  saving.value = true
  error.value = null
  
  // 验证总分配比例
  if (totalAllocation.value > 1.0) {
    error.value = `总分配比例不能超过100%，当前为 ${(totalAllocation.value * 100).toFixed(2)}%`
    saving.value = false
    return
  }
  
  try {
    const requestData = {
      total_capital: config.total_capital,
      symbols: config.symbols.map(s => ({
        symbol: s.symbol,
        allocation_percent: s.allocation_percent
      })),
      default_position_size_percent: config.default_position_size_percent,
      leverage: config.leverage
    }
    
    const response = await positionManagementApi.updateConfig(requestData)
    if (response.success) {
      alert('仓位管理配置保存成功！')
      await loadConfig()
    } else {
      error.value = response.error || '保存失败'
    }
  } catch (err) {
    error.value = '保存配置失败: ' + err.message
  } finally {
    saving.value = false
  }
}

// 编辑币种
function editSymbol(index) {
  editingSymbolIndex.value = index
  const symbol = config.symbols[index]
  symbolForm.symbol = symbol.symbol
  symbolForm.allocation_percent = symbol.allocation_percent
  showAddSymbolForm.value = true
}

// 删除币种
function removeSymbol(index) {
  if (!confirm(`确定要删除币种 ${config.symbols[index].symbol} 吗？`)) {
    return
  }
  config.symbols.splice(index, 1)
  updateAllocatedCapital()
}

// 保存币种
async function saveSymbol() {
  savingSymbol.value = true
  try {
    if (editingSymbolIndex.value !== null) {
      // 更新币种
      const index = editingSymbolIndex.value
      const oldPercent = config.symbols[index].allocation_percent
      config.symbols[index].allocation_percent = symbolForm.allocation_percent
      
      // 检查总分配比例
      const newTotal = totalAllocation.value
      if (newTotal > 1.0) {
        config.symbols[index].allocation_percent = oldPercent
        alert(`总分配比例不能超过100%，当前为 ${(newTotal * 100).toFixed(2)}%`)
        savingSymbol.value = false
        return
      }
      
      updateAllocatedCapital()
    } else {
      // 添加币种
      // 检查币种是否已存在
      if (config.symbols.some(s => s.symbol === symbolForm.symbol)) {
        alert(`币种 ${symbolForm.symbol} 已存在`)
        savingSymbol.value = false
        return
      }
      
      // 检查总分配比例
      const newTotal = totalAllocation.value + symbolForm.allocation_percent
      if (newTotal > 1.0) {
        alert(`总分配比例不能超过100%，添加后将为 ${(newTotal * 100).toFixed(2)}%`)
        savingSymbol.value = false
        return
      }
      
      config.symbols.push({
        symbol: symbolForm.symbol,
        allocation_percent: symbolForm.allocation_percent,
        allocated_capital: config.total_capital * symbolForm.allocation_percent
      })
    }
    
    closeSymbolForm()
  } catch (err) {
    alert('保存币种失败: ' + err.message)
  } finally {
    savingSymbol.value = false
  }
}

// 关闭币种表单
function closeSymbolForm() {
  showAddSymbolForm.value = false
  editingSymbolIndex.value = null
  symbolForm.symbol = ''
  symbolForm.allocation_percent = 0.2
}

// 监听总资金变化，更新分配资金
function watchTotalCapital() {
  updateAllocatedCapital()
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.position-management-view {
  max-width: 1200px;
  margin: 0 auto;
}

.form-section {
  margin-bottom: 30px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.form-section h3 {
  margin: 0 0 20px 0;
  color: #333;
  font-size: 18px;
  border-bottom: 2px solid #667eea;
  padding-bottom: 8px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.form-group {
  margin-bottom: 15px;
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
.form-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.form-hint {
  display: block;
  margin-top: 5px;
  font-size: 12px;
  color: #666;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #666;
}

.symbols-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-bottom: 20px;
}

.symbol-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
  transition: all 0.3s;
}

.symbol-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border-color: #667eea;
}

.symbol-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
}

.symbol-header h4 {
  margin: 0;
  color: #333;
  font-size: 16px;
}

.allocation-badge {
  padding: 4px 12px;
  background: #667eea;
  color: white;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.symbol-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-item {
  font-size: 14px;
}

.detail-item .label {
  color: #666;
}

.detail-item .value {
  color: #333;
  font-weight: 500;
}

.leverage-info {
  color: #667eea;
  font-size: 12px;
  margin-left: 5px;
}

.symbol-actions {
  display: flex;
  gap: 10px;
}

.allocation-summary {
  display: flex;
  gap: 30px;
  padding: 15px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
}

.summary-item {
  font-size: 14px;
}

.summary-item .label {
  color: #666;
  margin-right: 8px;
}

.summary-item .value {
  font-weight: 500;
}

.summary-item .value.success {
  color: #10b981;
}

.summary-item .value.warning {
  color: #f59e0b;
}

.summary-item .value.error {
  color: #ef4444;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.btn-primary {
  background: #667eea;
  color: white;
}

.btn-primary:hover {
  background: #5568d3;
}

.btn-danger {
  background: #ef4444;
  color: white;
}

.btn-danger:hover {
  background: #dc2626;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 14px;
}

/* 模态框样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  padding: 30px;
  max-width: 500px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.modal-header h3 {
  margin: 0;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  color: #666;
  cursor: pointer;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn:hover {
  color: #333;
}

.symbol-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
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
</style>

