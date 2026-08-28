<script setup lang="ts">
/**
 * DashboardPage - 管理后台数据看板页面
 * 展示用户、订单、收入等统计数据
 */
import { computed, onMounted, ref } from 'vue'

import DashboardCard from './DashboardCard.vue'
import GlassChart from './GlassChart.vue'
import GlassTable from './GlassTable.vue'

// 模拟数据
const stats = ref({
  totalUsers: 12580,
  totalOrders: 3456,
  totalRevenue: 892340,
  activeProjects: 28,
  userGrowth: 12.5,
  orderGrowth: 8.3,
  revenueGrowth: 15.2,
  projectGrowth: 5.7,
})

// 最近订单
const recentOrders = ref([
  { id: 1, orderNo: 'O20260817001', user: '张三', amount: 299, status: '已支付', date: '2026-08-17' },
  { id: 2, orderNo: 'O20260817002', user: '李四', amount: 199, status: '已完成', date: '2026-08-17' },
  { id: 3, orderNo: 'O20260817003', user: '王五', amount: 399, status: '已支付', date: '2026-08-16' },
  { id: 4, orderNo: 'O20260816004', user: '赵六', amount: 149, status: '已退款', date: '2026-08-16' },
  { id: 5, orderNo: 'O20260816005', user: '钱七', amount: 599, status: '已完成', date: '2026-08-16' },
])

// 图表数据
const chartData = {
  // 用户增长趋势
  userGrowth: {
    xAxis: ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月'],
    series: [
      {
        name: '新增用户',
        type: 'line',
        smooth: true,
        data: [1200, 1800, 2200, 2800, 3200, 3800, 4200, 4800],
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(16, 137, 211, 0.3)' },
              { offset: 1, color: 'rgba(16, 137, 211, 0.05)' },
            ],
          },
        },
        itemStyle: { color: '#1089d3' },
      },
    ],
  },
  // 订单统计
  orderStats: {
    xAxis: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
    series: [
      {
        name: '订单量',
        type: 'bar',
        data: [120, 200, 150, 80, 70, 110, 130],
        itemStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: '#1089d3' },
              { offset: 1, color: '#12b1d1' },
            ],
          },
          borderRadius: [4, 4, 0, 0],
        },
      },
    ],
  },
}

// 表格列定义
const orderColumns = [
  { key: 'orderNo', title: '订单号', width: '150px' },
  { key: 'user', title: '用户', width: '100px' },
  { key: 'amount', title: '金额', width: '100px', align: 'right' as const },
  { key: 'status', title: '状态', width: '100px' },
  { key: 'date', title: '日期', width: '120px' },
]

// 加载状态
const loading = ref(false)

// 组件挂载时加载数据
onMounted(() => {
  // 模拟API请求
  loading.value = true
  setTimeout(() => {
    loading.value = false
  }, 1000)
})

// 格式化金额
function formatAmount(amount: number): string {
  return `¥${amount.toLocaleString()}`
}

// 获取状态颜色
function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    '已支付': '#10b981',
    '已完成': '#3b82f6',
    '已退款': '#ef4444',
    '待支付': '#f59e0b',
  }
  return colors[status] || '#6b7280'
}
</script>

<template>
  <div class="dashboard-page">
    <!-- 页面标题 -->
    <div class="dashboard-page__header">
      <h1 class="dashboard-page__title">数据看板</h1>
      <p class="dashboard-page__subtitle">实时监控平台运营数据</p>
    </div>

    <!-- 统计卡片 -->
    <div class="dashboard-page__stats">
      <DashboardCard
        title="总用户数"
        :value="stats.totalUsers"
        icon="👥"
        color="primary"
        :trend="stats.userGrowth"
        trend-label="较上月"
        :loading="loading"
      />
      <DashboardCard
        title="总订单数"
        :value="stats.totalOrders"
        icon="📦"
        color="success"
        :trend="stats.orderGrowth"
        trend-label="较上月"
        :loading="loading"
      />
      <DashboardCard
        title="总收入"
        :value="stats.totalRevenue"
        icon="💰"
        color="warning"
        :trend="stats.revenueGrowth"
        trend-label="较上月"
        format="currency"
        :loading="loading"
      />
      <DashboardCard
        title="活跃项目"
        :value="stats.activeProjects"
        icon="🚀"
        color="info"
        :trend="stats.projectGrowth"
        trend-label="较上月"
        :loading="loading"
      />
    </div>

    <!-- 图表区域 -->
    <div class="dashboard-page__charts">
      <div class="dashboard-page__chart-card">
        <div class="dashboard-page__chart-header">
          <h3>用户增长趋势</h3>
          <span class="dashboard-page__chart-period">近8个月</span>
        </div>
        <GlassChart
          :option="{
            tooltip: { trigger: 'axis' },
            grid: { top: 20, right: 20, bottom: 30, left: 50 },
            xAxis: { type: 'category', data: chartData.userGrowth.xAxis, axisLine: { lineStyle: { color: '#e5e7eb' } } },
            yAxis: { type: 'value', axisLine: { show: false }, splitLine: { lineStyle: { color: '#f3f4f6' } } },
            series: chartData.userGrowth.series,
          }"
          height="300px"
        />
      </div>
      
      <div class="dashboard-page__chart-card">
        <div class="dashboard-page__chart-header">
          <h3>订单统计</h3>
          <span class="dashboard-page__chart-period">本周</span>
        </div>
        <GlassChart
          :option="{
            tooltip: { trigger: 'axis' },
            grid: { top: 20, right: 20, bottom: 30, left: 50 },
            xAxis: { type: 'category', data: chartData.orderStats.xAxis, axisLine: { lineStyle: { color: '#e5e7eb' } } },
            yAxis: { type: 'value', axisLine: { show: false }, splitLine: { lineStyle: { color: '#f3f4f6' } } },
            series: chartData.orderStats.series,
          }"
          height="300px"
        />
      </div>
    </div>

    <!-- 最近订单 -->
    <div class="dashboard-page__section">
      <div class="dashboard-page__section-header">
        <h3>最近订单</h3>
        <button class="dashboard-page__more-btn">查看全部</button>
      </div>
      <GlassTable
        :columns="orderColumns"
        :data="recentOrders"
        :loading="loading"
        :pagination="{ current: 1, pageSize: 5, total: 100 }"
        @pageChange="(page) => console.log('Page:', page)"
      >
        <template #cell-amount="{ value }">
          <span style="font-weight: 600; color: #10b981;">{{ formatAmount(value) }}</span>
        </template>
        <template #cell-status="{ value }">
          <span
            :style="{
              display: 'inline-block',
              padding: '2px 8px',
              borderRadius: '12px',
              fontSize: '12px',
              fontWeight: '500',
              background: `${getStatusColor(value)}15`,
              color: getStatusColor(value),
            }"
          >
            {{ value }}
          </span>
        </template>
      </GlassTable>
    </div>
  </div>
</template>

<style scoped>
.dashboard-page {
  padding: var(--space-6);
  max-width: 1400px;
  margin: 0 auto;
}

.dashboard-page__header {
  margin-bottom: var(--space-6);
}

.dashboard-page__title {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--color-text);
  margin: 0 0 var(--space-2) 0;
}

.dashboard-page__subtitle {
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
  margin: 0;
}

.dashboard-page__stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.dashboard-page__charts {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.dashboard-page__chart-card {
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.dashboard-page__chart-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-border);
}

.dashboard-page__chart-header h3 {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--color-text);
  margin: 0;
}

.dashboard-page__chart-period {
  font-size: var(--text-xs);
  color: var(--color-text-secondary);
}

.dashboard-page__section {
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.dashboard-page__section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-border);
}

.dashboard-page__section-header h3 {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--color-text);
  margin: 0;
}

.dashboard-page__more-btn {
  border: none;
  background: none;
  font-size: var(--text-sm);
  color: var(--color-primary);
  cursor: pointer;
}

.dashboard-page__more-btn:hover {
  text-decoration: underline;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .dashboard-page__stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .dashboard-page__charts {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-page {
    padding: var(--space-4);
  }
  
  .dashboard-page__stats {
    grid-template-columns: 1fr;
  }
  
  .dashboard-page__title {
    font-size: var(--text-xl);
  }
}

/* 深色模式 */
[data-theme="dark"] .dashboard-page__chart-card,
[data-theme="dark"] .dashboard-page__section {
  background: linear-gradient(0deg, rgba(32, 32, 36, 0.95) 0%, rgba(40, 40, 44, 0.88) 100%);
  border-color: rgba(255, 255, 255, 0.14);
}
</style>
