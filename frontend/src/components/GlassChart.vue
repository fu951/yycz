<script setup lang="ts">
/**
 * GlassChart - 玻璃拟态图表容器组件
 * 集成ECharts，支持多种图表类型
 */
import { computed, onMounted, onUnmounted, ref, shallowRef, watch } from 'vue'
import * as echarts from 'echarts'

const props = withDefaults(defineProps<{
  option: any
  width?: string
  height?: string
  theme?: 'light' | 'dark'
  loading?: boolean
  autoResize?: boolean
}>(), {
  width: '100%',
  height: '400px',
  theme: 'light',
  loading: false,
  autoResize: true,
})

const emit = defineEmits<{
  (e: 'click', params: any): void
  (e: 'dblclick', params: any): void
}>()

const chartRef = ref<HTMLElement | null>(null)
const chartInstance = shallowRef<echarts.ECharts | null>(null)

// 计算主题
const chartTheme = computed(() => {
  return props.theme === 'dark' ? 'dark' : undefined
})

// 初始化图表
function initChart() {
  if (!chartRef.value) return

  // 销毁旧实例
  if (chartInstance.value) {
    chartInstance.value.dispose()
  }

  // 创建新实例
  chartInstance.value = echarts.init(chartRef.value, chartTheme.value, {
    renderer: 'canvas',
  })

  // 设置配置项
  if (props.option) {
    chartInstance.value.setOption(props.option, true)
  }

  // 绑定事件
  chartInstance.value.on('click', (params) => {
    emit('click', params)
  })

  chartInstance.value.on('dblclick', (params) => {
    emit('dblclick', params)
  })
}

// 更新图表
function updateChart() {
  if (chartInstance.value && props.option) {
    chartInstance.value.setOption(props.option, {
      notMerge: true,
      lazyUpdate: true,
    })
  }
}

// 调整图表大小
function handleResize() {
  if (chartInstance.value) {
    chartInstance.value.resize()
  }
}

// 监听配置项变化
watch(() => props.option, () => {
  updateChart()
}, { deep: true })

// 监听主题变化
watch(() => props.theme, () => {
  initChart()
})

// 监听加载状态
watch(() => props.loading, (val) => {
  if (!chartInstance.value) return
  if (val) {
    chartInstance.value.showLoading('default', {
      text: '加载中...',
      color: '#1089d3',
      textColor: '#1b1b1f',
      maskColor: 'rgba(255, 255, 255, 0.8)',
    })
  } else {
    chartInstance.value.hideLoading()
  }
})

// 组件挂载时
onMounted(() => {
  initChart()

  // 监听窗口大小变化
  if (props.autoResize) {
    window.addEventListener('resize', handleResize)
  }
})

// 组件卸载时
onUnmounted(() => {
  if (chartInstance.value) {
    chartInstance.value.dispose()
    chartInstance.value = null
  }

  if (props.autoResize) {
    window.removeEventListener('resize', handleResize)
  }
})

// 暴露方法
defineExpose({
  getInstance: () => chartInstance.value,
  resize: handleResize,
  refresh: updateChart,
})
</script>

<template>
  <div
    ref="chartRef"
    class="glass-chart"
    :style="{ width, height }"
  ></div>
</template>

<style scoped>
.glass-chart {
  width: 100%;
  height: 400px;
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.08);
  padding: var(--space-4);
}
</style>
