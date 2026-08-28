<script setup lang="ts">
/**
 * LoadingBar - 全局加载进度条组件
 * 用于路由切换和数据加载时的进度展示
 */
import { computed, ref, watch } from 'vue'

const props = withDefaults(defineProps<{
  visible?: boolean
  percentage?: number
  showPercentage?: boolean
  color?: string
  height?: string
}>(), {
  visible: false,
  percentage: 0,
  showPercentage: false,
  color: '',
  height: '3px',
})

const emit = defineEmits<{
  (e: 'start'): void
  (e: 'finish'): void
}>()

// 计算样式
const barStyle = computed(() => ({
  width: `${props.percentage}%`,
  height: props.height,
  backgroundColor: props.color || undefined,
}))

// 监听可见性变化
watch(() => props.visible, (val) => {
  if (val) {
    emit('start')
  } else {
    emit('finish')
  }
})
</script>

<template>
  <Transition name="loading-bar">
    <div
      v-if="visible"
      class="loading-bar"
      :style="{ height }"
    >
      <div
        class="loading-bar__progress"
        :style="barStyle"
      ></div>
      <div v-if="showPercentage" class="loading-bar__percentage">
        {{ percentage }}%
      </div>
    </div>
  </Transition>
</template>

<style scoped>
.loading-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 9999;
  background: rgba(255, 255, 255, 0.3);
  overflow: hidden;
}

.loading-bar__progress {
  height: 100%;
  background: linear-gradient(90deg, var(--color-primary), var(--color-primary-hover));
  transition: width 0.3s ease;
  position: relative;
}

.loading-bar__progress::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
  animation: loading-bar-shine 1.5s infinite;
}

@keyframes loading-bar-shine {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

.loading-bar__percentage {
  position: absolute;
  right: var(--space-2);
  top: 50%;
  transform: translateY(-50%);
  font-size: 10px;
  color: var(--color-text);
  font-weight: 500;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
}

/* 动画 */
.loading-bar-enter-active,
.loading-bar-leave-active {
  transition: opacity 0.3s ease;
}

.loading-bar-enter-from,
.loading-bar-leave-to {
  opacity: 0;
}

/* 深色模式 */
[data-theme="dark"] .loading-bar {
  background: rgba(0, 0, 0, 0.3);
}

[data-theme="dark"] .loading-bar__percentage {
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.8);
}
</style>
