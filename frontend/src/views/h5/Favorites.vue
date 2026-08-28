<template>
  <div class="h5-page h5-page--active">
    <div class="h5-page-top">
      <button class="back" @click="goBack">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="15 18 9 12 15 6" />
        </svg>
      </button>
      <div class="pt-title">收藏管理</div>
    </div>
    <div class="h5-page-body">
      <div v-if="loading" class="loading-tip">加载中…</div>
      <template v-else>
        <div v-if="list.length === 0" class="empty-state">暂无收藏</div>
        <div v-else class="fav-list">
          <div v-for="item in list" :key="item.id" class="fav-card">
            <div class="fav-card__title">{{ item.title }}</div>
            <div class="fav-card__content">{{ item.content }}</div>
            <div class="fav-card__meta">
              <span class="fav-card__supports">👍 {{ item.support_count }}</span>
              <span class="fav-card__date">收藏于 {{ item.supported_at }}</span>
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
import type { FavoriteCreation } from '@/types'

const router = useRouter()
const toast = inject<(msg: string) => void>('toast')

const loading = ref(true)
const list = ref<FavoriteCreation[]>([])

function goBack() {
  router.back()
}

onMounted(async () => {
  try {
    const res = await creationApi.favorites()
    list.value = Array.isArray(res) ? res : (res.data ?? res.items ?? [])
  } catch {
    toast?.('加载收藏列表失败')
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
.fav-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.fav-card {
  background: #fff;
  border-radius: 10px;
  padding: 14px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}
.fav-card__title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  margin-bottom: 6px;
}
.fav-card__content {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 8px;
}
.fav-card__meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #999;
}
.fav-card__supports {
  color: var(--h5-primary, #e74c3c);
}
</style>
