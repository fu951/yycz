<script setup lang="ts">
/**
 * GlassSearch - 玻璃拟态搜索组件
 * 支持实时搜索、历史记录、热门搜索
 */
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'

const props = withDefaults(defineProps<{
  modelValue?: string
  placeholder?: string
  debounce?: number
  showHistory?: boolean
  showHot?: boolean
  hotKeywords?: string[]
  maxLength?: number
  disabled?: boolean
  loading?: boolean
}>(), {
  modelValue: '',
  placeholder: '搜索...',
  debounce: 300,
  showHistory: true,
  showHot: true,
  hotKeywords: () => [],
  maxLength: 100,
  disabled: false,
  loading: false,
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
  (e: 'search', value: string): void
  (e: 'clear'): void
  (e: 'focus'): void
  (e: 'blur'): void
}>()

// 搜索关键词
const keyword = ref(props.modelValue)
const inputRef = ref<HTMLInputElement | null>(null)
const isFocused = ref(false)
const showDropdown = ref(false)

// 搜索历史
const searchHistory = ref<string[]>([])

// 防抖定时器
let debounceTimer: number | null = null

// 监听外部值变化
watch(() => props.modelValue, (val) => {
  keyword.value = val
})

// 监听内部值变化
watch(keyword, (val) => {
  emit('update:modelValue', val)
  
  // 防抖搜索
  if (debounceTimer) {
    clearTimeout(debounceTimer)
  }
  
  debounceTimer = window.setTimeout(() => {
    if (val.trim()) {
      emit('search', val.trim())
      addToHistory(val.trim())
    }
  }, props.debounce)
})

// 添加到搜索历史
function addToHistory(keyword: string) {
  if (!props.showHistory) return
  
  const index = searchHistory.value.indexOf(keyword)
  if (index > -1) {
    searchHistory.value.splice(index, 1)
  }
  
  searchHistory.value.unshift(keyword)
  
  // 最多保存10条历史
  if (searchHistory.value.length > 10) {
    searchHistory.value.pop()
  }
  
  // 保存到本地存储
  localStorage.setItem('search-history', JSON.stringify(searchHistory.value))
}

// 清除搜索历史
function clearHistory() {
  searchHistory.value = []
  localStorage.removeItem('search-history')
}

// 选择历史关键词
function selectHistory(item: string) {
  keyword.value = item
  emit('search', item)
  showDropdown.value = false
}

// 选择热门关键词
function selectHot(item: string) {
  keyword.value = item
  emit('search', item)
  showDropdown.value = false
}

// 清除搜索
function handleClear() {
  keyword.value = ''
  emit('clear')
  emit('search', '')
  inputRef.value?.focus()
}

// 聚焦
function handleFocus() {
  isFocused.value = true
  showDropdown.value = true
  emit('focus')
}

// 失焦
function handleBlur() {
  isFocused.value = false
  // 延迟关闭下拉框，避免点击事件无法触发
  setTimeout(() => {
    showDropdown.value = false
  }, 200)
  emit('blur')
}

// 回车搜索
function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter') {
    if (keyword.value.trim()) {
      emit('search', keyword.value.trim())
      addToHistory(keyword.value.trim())
      showDropdown.value = false
    }
  }
  
  if (e.key === 'Escape') {
    showDropdown.value = false
    inputRef.value?.blur()
  }
}

// 组件挂载时
onMounted(() => {
  // 从本地存储恢复搜索历史
  const savedHistory = localStorage.getItem('search-history')
  if (savedHistory) {
    try {
      searchHistory.value = JSON.parse(savedHistory)
    } catch (e) {
      console.error('Failed to parse search history:', e)
    }
  }
})

// 计算是否显示下拉框
const showDropdownContent = computed(() => {
  return showDropdown.value && (props.showHistory || props.showHot)
})
</script>

<template>
  <div class="glass-search" :class="{ 'glass-search--focused': isFocused, 'glass-search--disabled': disabled }">
    <!-- 搜索输入框 -->
    <div class="glass-search__input-wrapper">
      <div class="glass-search__icon">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="11" cy="11" r="8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="m21 21-4.3-4.3" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
      
      <input
        ref="inputRef"
        v-model="keyword"
        type="text"
        class="glass-search__input"
        :placeholder="placeholder"
        :disabled="disabled"
        :maxlength="maxLength"
        @focus="handleFocus"
        @blur="handleBlur"
        @keydown="handleKeydown"
      />
      
      <div v-if="loading" class="glass-search__loading">
        <div class="glass-search__spinner"></div>
      </div>
      
      <button
        v-else-if="keyword"
        class="glass-search__clear"
        @click="handleClear"
        aria-label="清除"
      >
        <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M18 6L6 18M6 6l12 12" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>

    <!-- 下拉框 -->
    <Transition name="glass-search-dropdown">
      <div v-if="showDropdownContent" class="glass-search__dropdown">
        <!-- 搜索历史 -->
        <div v-if="showHistory && searchHistory.length > 0" class="glass-search__section">
          <div class="glass-search__section-header">
            <span class="glass-search__section-title">搜索历史</span>
            <button class="glass-search__section-action" @click="clearHistory">清除</button>
          </div>
          <div class="glass-search__tags">
            <button
              v-for="item in searchHistory"
              :key="item"
              class="glass-search__tag"
              @click="selectHistory(item)"
            >
              {{ item }}
            </button>
          </div>
        </div>
        
        <!-- 热门搜索 -->
        <div v-if="showHot && hotKeywords.length > 0" class="glass-search__section">
          <div class="glass-search__section-header">
            <span class="glass-search__section-title">热门搜索</span>
          </div>
          <div class="glass-search__tags">
            <button
              v-for="(item, index) in hotKeywords"
              :key="item"
              class="glass-search__tag glass-search__tag--hot"
              :class="{ 'glass-search__tag--top': index < 3 }"
              @click="selectHot(item)"
            >
              <span v-if="index < 3" class="glass-search__hot-rank">{{ index + 1 }}</span>
              {{ item }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.glass-search {
  width: 100%;
  position: relative;
}

.glass-search__input-wrapper {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-4);
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.08);
  transition: all 0.2s ease;
}

.glass-search--focused .glass-search__input-wrapper {
  border-color: var(--color-primary);
  box-shadow: 0 4px 12px -2px rgba(16, 137, 211, 0.2), 0 0 0 3px rgba(16, 137, 211, 0.1);
}

.glass-search--disabled .glass-search__input-wrapper {
  opacity: 0.6;
  cursor: not-allowed;
}

.glass-search__icon {
  color: var(--color-text-secondary);
  flex-shrink: 0;
  display: flex;
  align-items: center;
}

.glass-search__input {
  flex: 1;
  border: none;
  background: transparent;
  font-size: var(--text-sm);
  color: var(--color-text);
  outline: none;
  min-width: 0;
}

.glass-search__input::placeholder {
  color: var(--color-text-disabled);
}

.glass-search__loading,
.glass-search__clear {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
}

.glass-search__spinner {
  width: 16px;
  height: 16px;
  border: 2px solid var(--color-border);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.glass-search__clear {
  border: none;
  background: rgba(120, 120, 130, 0.1);
  color: var(--color-text-secondary);
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.2s ease;
}

.glass-search__clear:hover {
  background: rgba(120, 120, 130, 0.2);
  color: var(--color-text);
}

/* 下拉框 */
.glass-search__dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  margin-top: var(--space-2);
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.98) 0%, rgba(244, 247, 251, 0.95) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 12px 24px -6px rgba(0, 0, 0, 0.15);
  padding: var(--space-3);
  z-index: 100;
}

.glass-search__section {
  margin-bottom: var(--space-3);
}

.glass-search__section:last-child {
  margin-bottom: 0;
}

.glass-search__section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-2);
}

.glass-search__section-title {
  font-size: var(--text-xs);
  font-weight: 600;
  color: var(--color-text-secondary);
}

.glass-search__section-action {
  border: none;
  background: none;
  font-size: var(--text-xs);
  color: var(--color-text-secondary);
  cursor: pointer;
}

.glass-search__section-action:hover {
  color: var(--color-primary);
}

.glass-search__tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.glass-search__tag {
  padding: var(--space-1) var(--space-3);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.8);
  color: var(--color-text);
  font-size: var(--text-xs);
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: var(--space-1);
}

.glass-search__tag:hover {
  border-color: var(--color-primary);
  color: var(--color-primary);
  background: rgba(16, 137, 211, 0.05);
}

.glass-search__tag--hot {
  border-color: transparent;
  background: rgba(255, 255, 255, 0.6);
}

.glass-search__tag--top {
  color: var(--color-danger);
}

.glass-search__hot-rank {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: var(--color-danger);
  color: white;
  font-size: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
}

/* 动画 */
.glass-search-dropdown-enter-active,
.glass-search-dropdown-leave-active {
  transition: all 0.2s ease;
}

.glass-search-dropdown-enter-from,
.glass-search-dropdown-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

/* 深色模式 */
[data-theme="dark"] .glass-search__input-wrapper {
  background: linear-gradient(0deg, rgba(32, 32, 36, 0.95) 0%, rgba(40, 40, 44, 0.88) 100%);
  border-color: rgba(255, 255, 255, 0.14);
}

[data-theme="dark"] .glass-search__dropdown {
  background: linear-gradient(0deg, rgba(32, 32, 36, 0.98) 0%, rgba(40, 40, 44, 0.95) 100%);
  border-color: rgba(255, 255, 255, 0.14);
}

[data-theme="dark"] .glass-search__tag {
  background: rgba(40, 40, 44, 0.6);
  border-color: rgba(255, 255, 255, 0.12);
}

[data-theme="dark"] .glass-search__tag:hover {
  background: rgba(16, 137, 211, 0.1);
}

[data-theme="dark"] .glass-search__tag--hot {
  background: rgba(40, 40, 44, 0.4);
}
</style>
