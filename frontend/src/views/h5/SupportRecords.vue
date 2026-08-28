<template>
  <div class="h5-page h5-page--active">
    <div class="h5-page-top">
      <button class="back" @click="goBack">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="15 18 9 12 15 6" />
        </svg>
      </button>
      <div class="pt-title">支持记录</div>
    </div>
    <div class="h5-page-body">
      <div v-if="loading" class="loading-tip">加载中…</div>
      <template v-else>
        <div v-if="list.length === 0" class="empty-state">暂无支持记录</div>
        <div v-else class="record-list">
          <div v-for="item in list" :key="item.id" class="record-card">
            <div class="record-card__header">
              <div class="record-card__title">{{ item.title }}</div>
              <span class="record-card__badge" :class="{ 'record-card__badge--valid': item.valid }">
                {{ item.valid ? '有效' : '无效' }}
              </span>
            </div>
            <div class="record-card__body">
              <span class="record-card__type">{{ item.sup_type_label }}</span>
              <span class="record-card__amount">¥{{ item.amount }}</span>
            </div>
            <div class="record-card__footer">
              <span class="record-card__date">{{ item.created_at }}</span>
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, inject, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { creationApi } from '@/api'
import type { CreationSupportRecord } from '@/types'

const router = useRouter()
const toast = inject<(msg: string) => void>('toast')

const loading = ref(true)
const list = ref<CreationSupportRecord[]>([])

function goBack() {
  router.back()
}

onMounted(async () => {
  try {
    const res = await creationApi.mySupports()
    list.value = Array.isArray(res) ? res : (res.data ?? res.items ?? [])
  } catch {
    toast?.('加载支持记录失败')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.h5-page--active { transform: none !important; }
.loading-tip {
  text-align: center;
  padding: 40px 0;
  color: #999;
}
.empty-state {
  text-align: center;
  padding: 60px 0;
  color: #999;
  font-size: 14px;
}
.record-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.record-card {
  background: #fff;
  border-radius: 10px;
  padding: 14px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}
.record-card__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.record-card__title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.record-card__badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 10px;
  background: #f0f0f0;
  color: #999;
  flex-shrink: 0;
  margin-left: 8px;
}
.record-card__badge--valid {
  background: #e6f7e6;
  color: #52c41a;
}
.record-card__body {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.record-card__type {
  font-size: 13px;
  color: #666;
}
.record-card__amount {
  font-size: 16px;
  font-weight: 600;
  color: var(--h5-primary, #e74c3c);
}
.record-card__footer {
  font-size: 12px;
  color: #999;
}
</style>
