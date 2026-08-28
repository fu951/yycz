<script setup lang="ts">
/**
 * GlassModal - 玻璃拟态模态框组件
 * 支持多种尺寸、动画效果、无障碍访问
 */
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'

const props = withDefaults(defineProps<{
  visible: boolean
  title?: string
  width?: string
  size?: 'small' | 'medium' | 'large' | 'fullscreen'
  closable?: boolean
  maskClosable?: boolean
  keyboard?: boolean
  destroyOnClose?: boolean
  footer?: boolean
  centered?: boolean
}>(), {
  title: '',
  width: '520px',
  size: 'medium',
  closable: true,
  maskClosable: true,
  keyboard: true,
  destroyOnClose: false,
  footer: true,
  centered: true,
})

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'afterClose'): void
  (e: 'ok'): void
  (e: 'cancel'): void
}>()

const modalRef = ref<HTMLElement | null>(null)
const isAnimating = ref(false)

// 尺寸映射
const sizeMap = {
  small: '400px',
  medium: '520px',
  large: '720px',
  fullscreen: '100vw',
}

// 计算宽度
const computedWidth = computed(() => {
  if (props.size === 'fullscreen') return '100vw'
  return props.width || sizeMap[props.size]
})

// 键盘事件处理
function handleKeydown(e: KeyboardEvent) {
  if (!props.keyboard) return
  if (e.key === 'Escape') {
    e.preventDefault()
    handleClose()
  }
}

// 点击遮罩关闭
function handleMaskClick(e: MouseEvent) {
  if (props.maskClosable && e.target === e.currentTarget) {
    handleClose()
  }
}

// 关闭模态框
function handleClose() {
  if (isAnimating.value) return
  emit('close')
}

// 确认按钮
function handleOk() {
  emit('ok')
}

// 取消按钮
function handleCancel() {
  emit('cancel')
  emit('close')
}

// 监听可见性变化
watch(() => props.visible, (val) => {
  if (val) {
    document.body.style.overflow = 'hidden'
    isAnimating.value = true
  } else {
    document.body.style.overflow = ''
    setTimeout(() => {
      isAnimating.value = false
      emit('afterClose')
    }, 300)
  }
})

// 组件挂载时
onMounted(() => {
  if (props.visible) {
    document.body.style.overflow = 'hidden'
  }
  document.addEventListener('keydown', handleKeydown)
})

// 组件卸载时
onUnmounted(() => {
  document.body.style.overflow = ''
  document.removeEventListener('keydown', handleKeydown)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="glass-modal">
      <div
        v-if="visible"
        ref="modalRef"
        class="glass-modal-mask"
        :class="{ 'glass-modal-mask--centered': centered }"
        @click="handleMaskClick"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="title ? 'modal-title' : undefined"
      >
        <div
          class="glass-modal"
          :class="[
            `glass-modal--${size}`,
            { 'glass-modal--no-footer': !footer }
          ]"
          :style="{ maxWidth: computedWidth }"
        >
          <!-- 头部 -->
          <header v-if="title || closable" class="glass-modal__header">
            <h3 v-if="title" id="modal-title" class="glass-modal__title">{{ title }}</h3>
            <button
              v-if="closable"
              class="glass-modal__close"
              @click="handleClose"
              aria-label="关闭"
            >
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 6L6 18M6 6l12 12" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </button>
          </header>

          <!-- 内容区 -->
          <div class="glass-modal__body">
            <slot />
          </div>

          <!-- 底部 -->
          <footer v-if="footer" class="glass-modal__footer">
            <slot name="footer">
              <button class="glass-btn glass-btn--cancel" @click="handleCancel">取消</button>
              <button class="glass-btn glass-btn--primary" @click="handleOk">确认</button>
            </slot>
          </footer>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.glass-modal-mask {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: grid;
  place-items: center;
  background: rgba(0, 0, 0, 0.45);
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
  padding: var(--space-6);
  overflow-y: auto;
}

.glass-modal-mask--centered {
  align-items: center;
}

.glass-modal {
  width: 100%;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-xl);
  box-shadow: 
    0 24px 48px -12px rgba(0, 0, 0, 0.18),
    0 0 0 1px rgba(255, 255, 255, 0.1) inset;
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.33, 0, 0.2, 1);
}

.glass-modal--small {
  max-width: 400px;
}

.glass-modal--medium {
  max-width: 520px;
}

.glass-modal--large {
  max-width: 720px;
}

.glass-modal--fullscreen {
  max-width: 100vw;
  max-height: 100vh;
  border-radius: 0;
}

.glass-modal__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-border);
  background: rgba(255, 255, 255, 0.5);
  flex-shrink: 0;
}

.glass-modal__title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--color-text);
  margin: 0;
}

.glass-modal__close {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: none;
  background: rgba(120, 120, 130, 0.1);
  color: var(--color-text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.glass-modal__close:hover {
  background: rgba(120, 120, 130, 0.2);
  color: var(--color-text);
  transform: rotate(90deg);
}

.glass-modal__body {
  padding: var(--space-5);
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.glass-modal__footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-5);
  border-top: 1px solid var(--color-border);
  background: rgba(255, 255, 255, 0.3);
  flex-shrink: 0;
}

/* 按钮样式 */
.glass-btn {
  padding: 8px 20px;
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid transparent;
}

.glass-btn--cancel {
  background: rgba(120, 120, 130, 0.1);
  color: var(--color-text-secondary);
  border-color: rgba(120, 120, 130, 0.2);
}

.glass-btn--cancel:hover {
  background: rgba(120, 120, 130, 0.2);
}

.glass-btn--primary {
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-hover) 100%);
  color: white;
  box-shadow: 0 4px 12px -2px rgba(16, 137, 211, 0.4);
}

.glass-btn--primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px -2px rgba(16, 137, 211, 0.5);
}

.glass-btn--primary:active {
  transform: translateY(0);
}

/* 动画 */
.glass-modal-enter-active,
.glass-modal-leave-active {
  transition: opacity 0.3s ease;
}

.glass-modal-enter-active .glass-modal,
.glass-modal-leave-active .glass-modal {
  transition: transform 0.3s cubic-bezier(0.33, 0, 0.2, 1), opacity 0.3s ease;
}

.glass-modal-enter-from,
.glass-modal-leave-to {
  opacity: 0;
}

.glass-modal-enter-from .glass-modal {
  transform: scale(0.95) translateY(10px);
  opacity: 0;
}

.glass-modal-leave-to .glass-modal {
  transform: scale(0.95) translateY(10px);
  opacity: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .glass-modal-mask {
    padding: var(--space-4);
    align-items: flex-end;
  }

  .glass-modal {
    max-width: 100% !important;
    border-radius: var(--radius-xl) var(--radius-xl) 0 0;
    max-height: 90vh;
  }

  .glass-modal--fullscreen {
    border-radius: 0;
    max-height: 100vh;
  }

  .glass-modal__header {
    padding: var(--space-4);
  }

  .glass-modal__body {
    padding: var(--space-4);
  }

  .glass-modal__footer {
    padding: var(--space-4);
    justify-content: stretch;
  }

  .glass-modal__footer .glass-btn {
    flex: 1;
  }
}

/* 无障碍：焦点环 */
.glass-modal__close:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.glass-btn:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}
</style>
