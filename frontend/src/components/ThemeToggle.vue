<script setup lang="ts">
/**
 * ThemeToggle - 主题切换组件
 * 支持浅色/深色模式切换，自动检测系统主题
 */
import { computed, onMounted, ref, watch } from 'vue'

const props = withDefaults(defineProps<{
  modelValue?: 'light' | 'dark' | 'system'
  size?: 'small' | 'medium' | 'large'
  showLabel?: boolean
}>(), {
  modelValue: 'system',
  size: 'medium',
  showLabel: true,
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: 'light' | 'dark' | 'system'): void
  (e: 'change', value: 'light' | 'dark'): void
}>()

// 当前主题
const currentTheme = ref<'light' | 'dark'>('light')

// 系统主题
const systemTheme = ref<'light' | 'dark'>('light')

// 主题选项
const themeOptions = [
  { value: 'light', label: '浅色', icon: '☀️' },
  { value: 'dark', label: '深色', icon: '🌙' },
  { value: 'system', label: '跟随系统', icon: '💻' },
]

// 计算当前选中的主题
const selectedTheme = computed(() => {
  return props.modelValue || 'system'
})

// 检测系统主题
function detectSystemTheme(): 'light' | 'dark' {
  if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
    return 'dark'
  }
  return 'light'
}

// 应用主题
function applyTheme(theme: 'light' | 'dark') {
  document.documentElement.setAttribute('data-theme', theme)
  currentTheme.value = theme
  emit('change', theme)
}

// 切换主题
function setTheme(theme: 'light' | 'dark' | 'system') {
  emit('update:modelValue', theme)
  
  if (theme === 'system') {
    applyTheme(systemTheme.value)
  } else {
    applyTheme(theme)
  }
  
  // 保存到本地存储
  localStorage.setItem('theme-preference', theme)
}

// 监听系统主题变化
function handleSystemThemeChange(e: MediaQueryListEvent) {
  systemTheme.value = e.matches ? 'dark' : 'light'
  
  if (selectedTheme.value === 'system') {
    applyTheme(systemTheme.value)
  }
}

// 监听 props 变化
watch(() => props.modelValue, (val) => {
  if (val === 'system') {
    applyTheme(systemTheme.value)
  } else if (val) {
    applyTheme(val)
  }
})

// 组件挂载时
onMounted(() => {
  // 检测系统主题
  systemTheme.value = detectSystemTheme()
  
  // 从本地存储恢复主题偏好
  const savedTheme = localStorage.getItem('theme-preference') as 'light' | 'dark' | 'system' | null
  if (savedTheme) {
    setTheme(savedTheme)
  } else {
    setTheme('system')
  }
  
  // 监听系统主题变化
  if (window.matchMedia) {
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', handleSystemThemeChange)
  }
})

// 计算尺寸样式
const sizeClass = computed(() => `theme-toggle--${props.size}`)
</script>

<template>
  <div class="theme-toggle" :class="sizeClass">
    <button
      v-for="option in themeOptions"
      :key="option.value"
      class="theme-toggle__btn"
      :class="{ 'theme-toggle__btn--active': selectedTheme === option.value }"
      :title="option.label"
      @click="setTheme(option.value)"
    >
      <span class="theme-toggle__icon">{{ option.icon }}</span>
      <span v-if="showLabel" class="theme-toggle__label">{{ option.label }}</span>
    </button>
  </div>
</template>

<style scoped>
.theme-toggle {
  display: inline-flex;
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  padding: 4px;
  gap: 4px;
}

.theme-toggle__btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: var(--text-sm);
}

.theme-toggle__btn:hover {
  background: rgba(0, 0, 0, 0.05);
  color: var(--color-text);
}

.theme-toggle__btn--active {
  background: var(--color-primary);
  color: white;
  box-shadow: 0 2px 8px -2px rgba(16, 137, 211, 0.4);
}

.theme-toggle__btn--active:hover {
  background: var(--color-primary-hover);
}

.theme-toggle__icon {
  font-size: 16px;
  line-height: 1;
}

.theme-toggle__label {
  font-weight: 500;
}

/* 尺寸 */
.theme-toggle--small .theme-toggle__btn {
  padding: var(--space-1) var(--space-2);
  font-size: var(--text-xs);
}

.theme-toggle--small .theme-toggle__icon {
  font-size: 14px;
}

.theme-toggle--large .theme-toggle__btn {
  padding: var(--space-3) var(--space-4);
  font-size: var(--text-md);
}

.theme-toggle--large .theme-toggle__icon {
  font-size: 18px;
}

/* 深色模式 */
[data-theme="dark"] .theme-toggle {
  background: linear-gradient(0deg, rgba(32, 32, 36, 0.95) 0%, rgba(40, 40, 44, 0.88) 100%);
  border-color: rgba(255, 255, 255, 0.14);
}

[data-theme="dark"] .theme-toggle__btn:hover {
  background: rgba(255, 255, 255, 0.1);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .theme-toggle__label {
    display: none;
  }
  
  .theme-toggle__btn {
    padding: var(--space-2);
  }
}

/* 无障碍：焦点环 */
.theme-toggle__btn:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}
</style>
