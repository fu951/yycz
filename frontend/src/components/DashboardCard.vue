<script setup lang="ts">
/**
 * DashboardCard - 数据看板卡片组件
 * 用于展示统计数据、趋势图表
 */
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  title: string
  value: number | string
  icon?: string
  trend?: number
  trendLabel?: string
  color?: 'primary' | 'success' | 'warning' | 'danger' | 'info'
  loading?: boolean
  format?: 'number' | 'currency' | 'percent'
}>(), {
  color: 'primary',
  loading: false,
  format: 'number',
})

// 格式化数值
const formattedValue = computed(() => {
  if (props.loading) return '...'
  
  const value = props.value
  
  if (typeof value === 'string') return value
  
  switch (props.format) {
    case 'currency':
      return `¥${value.toLocaleString()}`
    case 'percent':
      return `${value}%`
    default:
      return value.toLocaleString()
  }
})

// 趋势图标
const trendIcon = computed(() => {
  if (props.trend === undefined || props.trend === 0) return null
  return props.trend > 0 ? '↑' : '↓'
})

// 趋势颜色
const trendColor = computed(() => {
  if (props.trend === undefined || props.trend === 0) return 'neutral'
  return props.trend > 0 ? 'positive' : 'negative'
})
</script>

<template>
  <div class="dashboard-card" :class="`dashboard-card--${color}`">
    <div class="dashboard-card__header">
      <span class="dashboard-card__title">{{ title }}</span>
      <div v-if="icon" class="dashboard-card__icon">
        {{ icon }}
      </div>
    </div>
    
    <div class="dashboard-card__content">
      <div v-if="loading" class="dashboard-card__loading">
        <div class="dashboard-card__skeleton"></div>
      </div>
      <div v-else class="dashboard-card__value">
        {{ formattedValue }}
      </div>
    </div>
    
    <div v-if="trend !== undefined" class="dashboard-card__footer">
      <span class="dashboard-card__trend" :class="`dashboard-card__trend--${trendColor}`">
        <span v-if="trendIcon" class="dashboard-card__trend-icon">{{ trendIcon }}</span>
        {{ Math.abs(trend) }}%
      </span>
      <span v-if="trendLabel" class="dashboard-card__trend-label">{{ trendLabel }}</span>
    </div>
  </div>
</template>

<style scoped>
.dashboard-card {
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.08);
  padding: var(--space-5);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  transition: all 0.2s ease;
}

.dashboard-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px -4px rgba(0, 0, 0, 0.12);
}

.dashboard-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.dashboard-card__title {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--color-text-secondary);
}

.dashboard-card__icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

/* 颜色变体 */
.dashboard-card--primary .dashboard-card__icon {
  background: rgba(16, 137, 211, 0.1);
  color: var(--color-primary);
}

.dashboard-card--success .dashboard-card__icon {
  background: rgba(16, 185, 129, 0.1);
  color: #10b981;
}

.dashboard-card--warning .dashboard-card__icon {
  background: rgba(245, 158, 11, 0.1);
  color: #f59e0b;
}

.dashboard-card--danger .dashboard-card__icon {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

.dashboard-card--info .dashboard-card__icon {
  background: rgba(99, 102, 241, 0.1);
  color: #6366f1;
}

.dashboard-card__content {
  flex: 1;
  display: flex;
  align-items: center;
}

.dashboard-card__value {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
}

.dashboard-card__loading {
  width: 100%;
}

.dashboard-card__skeleton {
  height: 32px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  border-radius: var(--radius-sm);
  animation: skeleton-loading 1.5s ease-in-out infinite;
}

@keyframes skeleton-loading {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.dashboard-card__footer {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.dashboard-card__trend {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: var(--text-xs);
  font-weight: 600;
  padding: 2px 8px;
  border-radius: var(--radius-pill);
}

.dashboard-card__trend--positive {
  background: rgba(16, 185, 129, 0.1);
  color: #10b981;
}

.dashboard-card__trend--negative {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

.dashboard-card__trend--neutral {
  background: rgba(120, 120, 130, 0.1);
  color: var(--color-text-secondary);
}

.dashboard-card__trend-icon {
  font-size: 10px;
}

.dashboard-card__trend-label {
  font-size: var(--text-xs);
  color: var(--color-text-secondary);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .dashboard-card {
    padding: var(--space-4);
  }
  
  .dashboard-card__value {
    font-size: var(--text-xl);
  }
  
  .dashboard-card__icon {
    width: 36px;
    height: 36px;
    font-size: 18px;
  }
}

/* 深色模式 */
[data-theme="dark"] .dashboard-card {
  background: linear-gradient(0deg, rgba(32, 32, 36, 0.95) 0%, rgba(40, 40, 44, 0.88) 100%);
  border-color: rgba(255, 255, 255, 0.14);
}

[data-theme="dark"] .dashboard-card__skeleton {
  background: linear-gradient(90deg, #2a2a2e 25%, #3a3a3e 50%, #2a2a2e 75%);
  background-size: 200% 100%;
}
</style>
