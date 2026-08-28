<script setup lang="ts">
/**
 * GlassToast - 玻璃拟态消息提示组件
 * 支持成功/错误/警告/信息四种类型，自动消失
 */
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'

export interface ToastOptions {
  id?: string
  type: 'success' | 'error' | 'warning' | 'info'
  message: string
  duration?: number
  closable?: boolean
  position?: 'top' | 'top-right' | 'top-left' | 'bottom' | 'bottom-right' | 'bottom-left'
}

const props = withDefaults(defineProps<{
  visible: boolean
  type?: 'success' | 'error' | 'warning' | 'info'
  message?: string
  duration?: number
  closable?: boolean
  position?: 'top' | 'top-right' | 'top-left' | 'bottom' | 'bottom-right' | 'bottom-left'
}>(), {
  type: 'info',
  message: '',
  duration: 3000,
  closable: true,
  position: 'top',
})

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'afterClose'): void
}>()

const isAnimating = ref(false)
const timer = ref<number | null>(null)

// 图标映射
const iconMap = {
  success: '✓',
  error: '✕',
  warning: '⚠',
  info: 'ℹ',
}

// 计算图标
const icon = computed(() => iconMap[props.type])

// 自动关闭
function startTimer() {
  if (props.duration > 0) {
    timer.value = window.setTimeout(() => {
      handleClose()
    }, props.duration)
  }
}

function clearTimer() {
  if (timer.value) {
    clearTimeout(timer.value)
    timer.value = null
  }
}

// 关闭
function handleClose() {
  if (isAnimating.value) return
  clearTimer()
  emit('close')
  setTimeout(() => {
    emit('afterClose')
  }, 300)
}

// 鼠标悬停时暂停自动关闭
function handleMouseEnter() {
  clearTimer()
}

function handleMouseLeave() {
  startTimer()
}

// 监听可见性
watch(() => props.visible, (val) => {
  if (val) {
    isAnimating.value = true
    startTimer()
  } else {
    isAnimating.value = false
  }
})

onMounted(() => {
  if (props.visible) {
    startTimer()
  }
})

onUnmounted(() => {
  clearTimer()
})
</script>

<template>
  <Teleport to="body">
    <Transition name="glass-toast" @after-leave="emit('afterClose')">
      <div
        v-if="visible"
        class="glass-toast"
        :class="[
          `glass-toast--${type}`,
          `glass-toast--${position}`
        ]"
        @mouseenter="handleMouseEnter"
        @mouseleave="handleMouseLeave"
        role="alert"
        :aria-live="type === 'error' ? 'assertive' : 'polite'"
      >
        <div class="glass-toast__icon">
          <span>{{ icon }}</span>
        </div>
        <div class="glass-toast__content">
          <p class="glass-toast__message">{{ message }}</p>
        </div>
        <button
          v-if="closable"
          class="glass-toast__close"
          @click="handleClose"
          aria-label="关闭"
        >
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M18 6L6 18M6 6l12 12" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.glass-toast {
  position: fixed;
  z-index: 2000;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  min-width: 300px;
  max-width: 500px;
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 
    0 12px 24px -6px rgba(0, 0, 0, 0.15),
    0 0 0 1px rgba(255, 255, 255, 0.1) inset;
  cursor: default;
  transition: all 0.3s cubic-bezier(0.33, 0, 0.2, 1);
}

/* 位置样式 */
.glass-toast--top {
  top: var(--space-6);
  left: 50%;
  transform: translateX(-50%);
}

.glass-toast--top-right {
  top: var(--space-6);
  right: var(--space-6);
}

.glass-toast--top-left {
  top: var(--space-6);
  left: var(--space-6);
}

.glass-toast--bottom {
  bottom: var(--space-6);
  left: 50%;
  transform: translateX(-50%);
}

.glass-toast--bottom-right {
  bottom: var(--space-6);
  right: var(--space-6);
}

.glass-toast--bottom-left {
  bottom: var(--space-6);
  left: var(--space-6);
}

/* 类型样式 */
.glass-toast--success {
  border-left: 3px solid #10b981;
}

.glass-toast--success .glass-toast__icon {
  color: #10b981;
  background: rgba(16, 185, 129, 0.1);
}

.glass-toast--error {
  border-left: 3px solid #ef4444;
}

.glass-toast--error .glass-toast__icon {
  color: #ef4444;
  background: rgba(239, 68, 68, 0.1);
}

.glass-toast--warning {
  border-left: 3px solid #f59e0b;
}

.glass-toast--warning .glass-toast__icon {
  color: #f59e0b;
  background: rgba(245, 158, 11, 0.1);
}

.glass-toast--info {
  border-left: 3px solid var(--color-primary);
}

.glass-toast--info .glass-toast__icon {
  color: var(--color-primary);
  background: rgba(16, 137, 211, 0.1);
}

.glass-toast__icon {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
}

.glass-toast__content {
  flex: 1;
  min-width: 0;
}

.glass-toast__message {
  margin: 0;
  font-size: var(--text-sm);
  color: var(--color-text);
  line-height: 1.5;
}

.glass-toast__close {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: none;
  background: rgba(120, 120, 130, 0.1);
  color: var(--color-text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.glass-toast__close:hover {
  background: rgba(120, 120, 130, 0.2);
  color: var(--color-text);
}

/* 动画 */
.glass-toast-enter-active,
.glass-toast-leave-active {
  transition: all 0.3s cubic-bezier(0.33, 0, 0.2, 1);
}

.glass-toast-enter-from,
.glass-toast-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}

.glass-toast--bottom.glass-toast-enter-from,
.glass-toast--bottom.glass-toast-leave-to,
.glass-toast--bottom-right.glass-toast-enter-from,
.glass-toast--bottom-right.glass-toast-leave-to,
.glass-toast--bottom-left.glass-toast-enter-from,
.glass-toast--bottom-left.glass-toast-leave-to {
  transform: translateY(20px);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .glass-toast {
    min-width: auto;
    max-width: calc(100vw - var(--space-8));
    margin: 0 var(--space-4);
  }

  .glass-toast--top,
  .glass-toast--bottom {
    left: var(--space-4);
    right: var(--space-4);
    transform: none;
  }

  .glass-toast--top-right,
  .glass-toast--top-left,
  .glass-toast--bottom-right,
  .glass-toast--bottom-left {
    left: var(--space-4);
    right: var(--space-4);
  }
}

/* 无障碍：焦点环 */
.glass-toast__close:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}
</style>
