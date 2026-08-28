<script setup lang="ts">
/**
 * GlassTable - 玻璃拟态数据表格组件
 * 支持排序、筛选、分页、加载状态
 */
import { computed, ref, watch } from 'vue'
import DOMPurify from 'dompurify'

export interface TableColumn {
  key: string
  title: string
  width?: string
  sortable?: boolean
  filterable?: boolean
  fixed?: 'left' | 'right'
  align?: 'left' | 'center' | 'right'
  render?: (value: any, row: any, index: number) => string
}

export interface TablePagination {
  current: number
  pageSize: number
  total: number
  pageSizeOptions?: number[]
}

const props = withDefaults(defineProps<{
  columns: TableColumn[]
  data: any[]
  loading?: boolean
  pagination?: TablePagination | false
  rowKey?: string | ((row: any) => string | number)
  bordered?: boolean
  striped?: boolean
  hoverable?: boolean
  size?: 'small' | 'medium' | 'large'
  emptyText?: string
}>(), {
  loading: false,
  pagination: () => ({ current: 1, pageSize: 10, total: 0 }),
  rowKey: 'id',
  bordered: true,
  striped: false,
  hoverable: true,
  size: 'medium',
  emptyText: '暂无数据',
})

const emit = defineEmits<{
  (e: 'sort', key: string, order: 'asc' | 'desc' | null): void
  (e: 'filter', key: string, value: any): void
  (e: 'pageChange', page: number): void
  (e: 'pageSizeChange', size: number): void
  (e: 'rowClick', row: any, index: number): void
}>()

// 排序状态
const sortKey = ref<string>('')
const sortOrder = ref<'asc' | 'desc' | null>(null)

// 筛选状态
const filterValues = ref<Record<string, any>>({})

// 计算行Key
function getRowKey(row: any): string | number {
  if (typeof props.rowKey === 'function') {
    return props.rowKey(row)
  }
  return row[props.rowKey] || row.id
}

// 处理排序
function handleSort(key: string) {
  if (sortKey.value === key) {
    if (sortOrder.value === 'asc') {
      sortOrder.value = 'desc'
    } else if (sortOrder.value === 'desc') {
      sortOrder.value = null
      sortKey.value = ''
    }
  } else {
    sortKey.value = key
    sortOrder.value = 'asc'
  }
  emit('sort', sortKey.value, sortOrder.value)
}

// 处理筛选
function handleFilter(key: string, value: any) {
  filterValues.value[key] = value
  emit('filter', key, value)
}

// 处理分页
function handlePageChange(page: number) {
  emit('pageChange', page)
}

function handlePageSizeChange(size: number) {
  emit('pageSizeChange', size)
}

// 处理行点击
function handleRowClick(row: any, index: number) {
  emit('rowClick', row, index)
}

// 排序图标
function getSortIcon(key: string) {
  if (sortKey.value !== key) return '↕'
  return sortOrder.value === 'asc' ? '↑' : '↓'
}

// 计算表格样式
const tableClass = computed(() => ({
  'glass-table': true,
  'glass-table--bordered': props.bordered,
  'glass-table--striped': props.striped,
  'glass-table--hoverable': props.hoverable,
  [`glass-table--${props.size}`]: true,
}))
</script>

<template>
  <div class="glass-table-wrapper">
    <!-- 加载状态 -->
    <div v-if="loading" class="glass-table-loading">
      <div class="glass-table-spinner"></div>
      <span>加载中...</span>
    </div>

    <!-- 表格容器 -->
    <div class="glass-table-container">
      <table :class="tableClass">
        <!-- 表头 -->
        <thead class="glass-table-thead">
          <tr>
            <th
              v-for="col in columns"
              :key="col.key"
              class="glass-table-th"
              :class="{
                'glass-table-th--sortable': col.sortable,
                [`glass-table-th--${col.align || 'left'}`]: true,
                'glass-table-th--fixed-left': col.fixed === 'left',
                'glass-table-th--fixed-right': col.fixed === 'right',
              }"
              :style="{ width: col.width }"
              @click="col.sortable && handleSort(col.key)"
            >
              <div class="glass-table-th-content">
                <span>{{ col.title }}</span>
                <span v-if="col.sortable" class="glass-table-sort-icon">
                  {{ getSortIcon(col.key) }}
                </span>
              </div>
            </th>
          </tr>
        </thead>

        <!-- 表体 -->
        <tbody class="glass-table-tbody">
          <template v-if="data.length > 0">
            <tr
              v-for="(row, index) in data"
              :key="getRowKey(row)"
              class="glass-table-tr"
              @click="handleRowClick(row, index)"
            >
              <td
                v-for="col in columns"
                :key="col.key"
                class="glass-table-td"
                :class="{
                  [`glass-table-td--${col.align || 'left'}`]: true,
                  'glass-table-td--fixed-left': col.fixed === 'left',
                  'glass-table-td--fixed-right': col.fixed === 'right',
                }"
              >
                <slot :name="`cell-${col.key}`" :row="row" :index="index" :value="row[col.key]">
                  <span v-if="col.render" v-html="DOMPurify.sanitize(col.render(row[col.key], row, index))"></span>
                  <span v-else>{{ row[col.key] }}</span>
                </slot>
              </td>
            </tr>
          </template>
          <tr v-else class="glass-table-empty">
            <td :colspan="columns.length">
              <slot name="empty">
                <div class="glass-table-empty-content">
                  <svg viewBox="0 0 24 24" width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5">
                    <path d="M20 7H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2Z" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                  <p>{{ emptyText }}</p>
                </div>
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 分页 -->
    <div v-if="pagination" class="glass-table-pagination">
      <div class="glass-table-pagination-info">
        共 {{ pagination.total }} 条，第 {{ pagination.current }}/{{ Math.ceil(pagination.total / pagination.pageSize) }} 页
      </div>
      <div class="glass-table-pagination-buttons">
        <button
          class="glass-pagination-btn"
          :disabled="pagination.current <= 1"
          @click="handlePageChange(pagination.current - 1)"
        >
          上一页
        </button>
        <button
          v-for="page in Math.ceil(pagination.total / pagination.pageSize)"
          :key="page"
          class="glass-pagination-btn"
          :class="{ 'glass-pagination-btn--active': page === pagination.current }"
          @click="handlePageChange(page)"
        >
          {{ page }}
        </button>
        <button
          class="glass-pagination-btn"
          :disabled="pagination.current >= Math.ceil(pagination.total / pagination.pageSize)"
          @click="handlePageChange(pagination.current + 1)"
        >
          下一页
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.glass-table-wrapper {
  width: 100%;
  position: relative;
}

.glass-table-container {
  width: 100%;
  overflow-x: auto;
  border-radius: var(--radius-lg);
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.08);
}

.glass-table {
  width: 100%;
  border-collapse: collapse;
  border-spacing: 0;
  font-size: var(--text-sm);
}

/* 表头 */
.glass-table-thead {
  background: rgba(255, 255, 255, 0.6);
}

.glass-table-th {
  padding: var(--space-3) var(--space-4);
  text-align: left;
  font-weight: 600;
  color: var(--color-text);
  border-bottom: 1px solid var(--color-border);
  white-space: nowrap;
}

.glass-table-th--sortable {
  cursor: pointer;
  user-select: none;
}

.glass-table-th--sortable:hover {
  background: rgba(0, 0, 0, 0.02);
}

.glass-table-th-content {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.glass-table-sort-icon {
  color: var(--color-text-secondary);
  font-size: 12px;
}

/* 表体 */
.glass-table-tbody {
  background: transparent;
}

.glass-table-tr {
  transition: background 0.2s ease;
}

.glass-table-tr:hover {
  background: rgba(0, 0, 0, 0.02);
}

.glass-table-td {
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
  color: var(--color-text);
}

/* 对齐 */
.glass-table-th--left,
.glass-table-td--left {
  text-align: left;
}

.glass-table-th--center,
.glass-table-td--center {
  text-align: center;
}

.glass-table-th--right,
.glass-table-td--right {
  text-align: right;
}

/* 固定列 */
.glass-table-th--fixed-left,
.glass-table-td--fixed-left {
  position: sticky;
  left: 0;
  z-index: 1;
  background: inherit;
}

.glass-table-th--fixed-right,
.glass-table-td--fixed-right {
  position: sticky;
  right: 0;
  z-index: 1;
  background: inherit;
}

/* 斑马纹 */
.glass-table--striped .glass-table-tr:nth-child(even) {
  background: rgba(0, 0, 0, 0.01);
}

/* 边框 */
.glass-table--bordered .glass-table-th,
.glass-table--bordered .glass-table-td {
  border: 1px solid var(--color-border);
}

/* 尺寸 */
.glass-table--small .glass-table-th,
.glass-table--small .glass-table-td {
  padding: var(--space-2) var(--space-3);
  font-size: var(--text-xs);
}

.glass-table--large .glass-table-th,
.glass-table--large .glass-table-td {
  padding: var(--space-4) var(--space-5);
  font-size: var(--text-md);
}

/* 空状态 */
.glass-table-empty {
  background: transparent;
}

.glass-table-empty-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-10);
  color: var(--color-text-secondary);
}

.glass-table-empty-content p {
  margin-top: var(--space-3);
  font-size: var(--text-sm);
}

/* 加载状态 */
.glass-table-loading {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
  z-index: 10;
  border-radius: var(--radius-lg);
  color: var(--color-text-secondary);
  font-size: var(--text-sm);
}

.glass-table-spinner {
  width: 24px;
  height: 24px;
  border: 2px solid var(--color-border);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: var(--space-2);
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 分页 */
.glass-table-pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4);
  margin-top: var(--space-4);
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
}

.glass-table-pagination-info {
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
}

.glass-table-pagination-buttons {
  display: flex;
  gap: var(--space-2);
}

.glass-pagination-btn {
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.8);
  color: var(--color-text);
  font-size: var(--text-sm);
  cursor: pointer;
  transition: all 0.2s ease;
}

.glass-pagination-btn:hover:not(:disabled) {
  background: var(--color-primary);
  color: white;
  border-color: var(--color-primary);
}

.glass-pagination-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.glass-pagination-btn--active {
  background: var(--color-primary);
  color: white;
  border-color: var(--color-primary);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .glass-table-pagination {
    flex-direction: column;
    gap: var(--space-3);
    align-items: stretch;
  }

  .glass-table-pagination-info {
    text-align: center;
  }

  .glass-table-pagination-buttons {
    justify-content: center;
  }
}
</style>
