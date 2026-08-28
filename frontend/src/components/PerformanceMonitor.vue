<script setup lang="ts">
/**
 * PerformanceMonitor - 性能监控组件
 * 监控页面加载性能、交互性能等指标
 */
import { computed, onMounted, onUnmounted, ref } from 'vue'

const props = withDefaults(defineProps<{
  visible?: boolean
  position?: 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right'
}>(), {
  visible: false,
  position: 'bottom-right',
})

const emit = defineEmits<{
  (e: 'metrics', metrics: PerformanceMetrics): void
}>()

// 性能指标接口
interface PerformanceMetrics {
  // 页面加载指标
  domContentLoaded: number
  loadComplete: number
  firstPaint: number
  firstContentfulPaint: number
  largestContentfulPaint: number
  
  // 交互指标
  firstInputDelay: number
  cumulativeLayoutShift: number
  totalBlockingTime: number
  
  // 资源指标
  totalResources: number
  totalTransferSize: number
  
  // 内存指标
  usedJSHeapSize: number
  totalJSHeapSize: number
}

// 性能数据
const metrics = ref<PerformanceMetrics>({
  domContentLoaded: 0,
  loadComplete: 0,
  firstPaint: 0,
  firstContentfulPaint: 0,
  largestContentfulPaint: 0,
  firstInputDelay: 0,
  cumulativeLayoutShift: 0,
  totalBlockingTime: 0,
  totalResources: 0,
  totalTransferSize: 0,
  usedJSHeapSize: 0,
  totalJSHeapSize: 0,
})

// 是否展开
const isExpanded = ref(false)

// 收集性能指标
function collectMetrics() {
  const navigation = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming
  const paint = performance.getEntriesByType('paint')
  const resources = performance.getEntriesByType('resource')
  
  // 页面加载指标
  if (navigation) {
    metrics.value.domContentLoaded = Math.round(navigation.domContentLoadedEventEnd - navigation.startTime)
    metrics.value.loadComplete = Math.round(navigation.loadEventEnd - navigation.startTime)
  }
  
  // 绘制指标
  paint.forEach(entry => {
    if (entry.name === 'first-paint') {
      metrics.value.firstPaint = Math.round(entry.startTime)
    } else if (entry.name === 'first-contentful-paint') {
      metrics.value.firstContentfulPaint = Math.round(entry.startTime)
    }
  })
  
  // 资源指标
  metrics.value.totalResources = resources.length
  metrics.value.totalTransferSize = resources.reduce((total, resource) => {
    return total + (resource.transferSize || 0)
  }, 0)
  
  // 内存指标
  if ('memory' in performance) {
    const memory = (performance as any).memory
    metrics.value.usedJSHeapSize = Math.round(memory.usedJSHeapSize / 1024 / 1024)
    metrics.value.totalJSHeapSize = Math.round(memory.totalJSHeapSize / 1024 / 1024)
  }
  
  // 发送指标
  emit('metrics', metrics.value)
}

// 监听 LCP
function observeLCP() {
  if (!('PerformanceObserver' in window)) return
  
  const observer = new PerformanceObserver((entryList) => {
    const entries = entryList.getEntries()
    const lastEntry = entries[entries.length - 1]
    metrics.value.largestContentfulPaint = Math.round(lastEntry.startTime)
  })
  
  observer.observe({ type: 'largest-contentful-paint', buffered: true })
}

// 监听 FID
function observeFID() {
  if (!('PerformanceObserver' in window)) return
  
  const observer = new PerformanceObserver((entryList) => {
    const entries = entryList.getEntries()
    entries.forEach(entry => {
      metrics.value.firstInputDelay = Math.round((entry as any).processingStart - entry.startTime)
    })
  })
  
  observer.observe({ type: 'first-input', buffered: true })
}

// 监听 CLS
function observeCLS() {
  if (!('PerformanceObserver' in window)) return
  
  let clsValue = 0
  const observer = new PerformanceObserver((entryList) => {
    const entries = entryList.getEntries()
    entries.forEach(entry => {
      if (!(entry as any).hadRecentInput) {
        clsValue += (entry as any).value
        metrics.value.cumulativeLayoutShift = Math.round(clsValue * 1000) / 1000
      }
    })
  })
  
  observer.observe({ type: 'layout-shift', buffered: true })
}

// 格式化文件大小
function formatSize(bytes: number): string {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// 组件挂载时
onMounted(() => {
  if (props.visible) {
    // 等待页面加载完成后收集指标
    window.addEventListener('load', () => {
      setTimeout(collectMetrics, 1000)
    })
    
    observeLCP()
    observeFID()
    observeCLS()
  }
})
</script>

<template>
  <Teleport to="body">
    <Transition name="performance-monitor">
      <div
        v-if="visible"
        class="performance-monitor"
        :class="`performance-monitor--${position}`"
      >
        <div
          class="performance-monitor__header"
          @click="isExpanded = !isExpanded"
        >
          <span class="performance-monitor__title">📊 性能监控</span>
          <span class="performance-monitor__toggle">{{ isExpanded ? '▼' : '▶' }}</span>
        </div>
        
        <Transition name="performance-monitor-expand">
          <div v-if="isExpanded" class="performance-monitor__content">
            <div class="performance-monitor__section">
              <h4>页面加载</h4>
              <div class="performance-monitor__metric">
                <span>DOM Ready:</span>
                <span>{{ metrics.domContentLoaded }}ms</span>
              </div>
              <div class="performance-monitor__metric">
                <span>Load Complete:</span>
                <span>{{ metrics.loadComplete }}ms</span>
              </div>
              <div class="performance-monitor__metric">
                <span>First Paint:</span>
                <span>{{ metrics.firstPaint }}ms</span>
              </div>
              <div class="performance-monitor__metric">
                <span>FCP:</span>
                <span>{{ metrics.firstContentfulPaint }}ms</span>
              </div>
              <div class="performance-monitor__metric">
                <span>LCP:</span>
                <span>{{ metrics.largestContentfulPaint }}ms</span>
              </div>
            </div>
            
            <div class="performance-monitor__section">
              <h4>交互性能</h4>
              <div class="performance-monitor__metric">
                <span>FID:</span>
                <span>{{ metrics.firstInputDelay }}ms</span>
              </div>
              <div class="performance-monitor__metric">
                <span>CLS:</span>
                <span>{{ metrics.cumulativeLayoutShift }}</span>
              </div>
            </div>
            
            <div class="performance-monitor__section">
              <h4>资源信息</h4>
              <div class="performance-monitor__metric">
                <span>Resources:</span>
                <span>{{ metrics.totalResources }}</span>
              </div>
              <div class="performance-monitor__metric">
                <span>Transfer Size:</span>
                <span>{{ formatSize(metrics.totalTransferSize) }}</span>
              </div>
            </div>
            
            <div v-if="metrics.usedJSHeapSize" class="performance-monitor__section">
              <h4>内存使用</h4>
              <div class="performance-monitor__metric">
                <span>JS Heap:</span>
                <span>{{ metrics.usedJSHeapSize }}MB / {{ metrics.totalJSHeapSize }}MB</span>
              </div>
            </div>
          </div>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.performance-monitor {
  position: fixed;
  z-index: 10000;
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.98) 0%, rgba(244, 247, 251, 0.95) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 8px 24px -8px rgba(0, 0, 0, 0.15);
  min-width: 240px;
  max-width: 320px;
  font-size: var(--text-xs);
  overflow: hidden;
}

.performance-monitor--top-left {
  top: var(--space-4);
  left: var(--space-4);
}

.performance-monitor--top-right {
  top: var(--space-4);
  right: var(--space-4);
}

.performance-monitor--bottom-left {
  bottom: var(--space-4);
  left: var(--space-4);
}

.performance-monitor--bottom-right {
  bottom: var(--space-4);
  right: var(--space-4);
}

.performance-monitor__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3) var(--space-4);
  background: rgba(255, 255, 255, 0.5);
  border-bottom: 1px solid var(--color-border);
  cursor: pointer;
  user-select: none;
}

.performance-monitor__title {
  font-weight: 600;
  color: var(--color-text);
}

.performance-monitor__toggle {
  color: var(--color-text-secondary);
  font-size: 10px;
}

.performance-monitor__content {
  padding: var(--space-3);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  max-height: 400px;
  overflow-y: auto;
}

.performance-monitor__section {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.performance-monitor__section h4 {
  font-size: var(--text-xs);
  font-weight: 600;
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin: 0;
  padding-bottom: var(--space-1);
  border-bottom: 1px solid var(--color-border);
}

.performance-monitor__metric {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-1) 0;
  color: var(--color-text);
}

.performance-monitor__metric span:first-child {
  color: var(--color-text-secondary);
}

.performance-monitor__metric span:last-child {
  font-weight: 500;
  font-variant-numeric: tabular-nums;
}

/* 动画 */
.performance-monitor-enter-active,
.performance-monitor-leave-active {
  transition: all 0.3s cubic-bezier(0.33, 0, 0.2, 1);
}

.performance-monitor-enter-from,
.performance-monitor-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

.performance-monitor-expand-enter-active,
.performance-monitor-expand-leave-active {
  transition: all 0.2s ease;
}

.performance-monitor-expand-enter-from,
.performance-monitor-expand-leave-to {
  opacity: 0;
  max-height: 0;
}

/* 深色模式 */
[data-theme="dark"] .performance-monitor {
  background: linear-gradient(0deg, rgba(32, 32, 36, 0.98) 0%, rgba(40, 40, 44, 0.95) 100%);
  border-color: rgba(255, 255, 255, 0.14);
}

[data-theme="dark"] .performance-monitor__header {
  background: rgba(40, 40, 44, 0.5);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .performance-monitor {
    min-width: 200px;
    max-width: 280px;
  }
}
</style>
