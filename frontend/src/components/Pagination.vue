<script setup lang="ts">
/** 通用分页组件：总数 + 上一页/下一页 + 页码 */
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  total: number
  page: number
  pageSize?: number
}>(), { pageSize: 10 })

const emit = defineEmits<{ (e: 'update:page', page: number): void }>()

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.pageSize)))

function go(p: number) {
  if (p < 1 || p > totalPages.value || p === props.page) return
  emit('update:page', p)
}
</script>

<template>
  <div class="pagination" v-if="total > 0">
    <span class="pagination__info">共 {{ total }} 条</span>
    <div class="pagination__ctrl">
      <button class="glass-btn glass-btn--sm" :class="{ 'glass-btn--disabled': page <= 1 }" @click="go(page - 1)">‹ 上一页</button>
      <span class="pagination__page">{{ page }} / {{ totalPages }}</span>
      <button class="glass-btn glass-btn--sm" :class="{ 'glass-btn--disabled': page >= totalPages }" @click="go(page + 1)">下一页 ›</button>
    </div>
  </div>
</template>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-1) 0;
}
.pagination__info { font-size: var(--text-xs); color: var(--color-text-secondary); }
.pagination__ctrl { display: flex; align-items: center; gap: var(--space-3); }
.pagination__page { font-size: var(--text-sm); font-weight: 600; min-width: 64px; text-align: center; }
.glass-btn--sm { padding: 6px 12px; font-size: var(--text-xs); }
</style>
