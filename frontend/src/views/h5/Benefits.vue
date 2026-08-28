<template>
  <div class="h5-page h5-page--active">
    <div class="h5-page-top">
      <button class="back" @click="goBack">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="15 18 9 12 15 6" />
        </svg>
      </button>
      <div class="pt-title">我的权益</div>
    </div>
    <div class="h5-page-body">
      <div v-if="loading" class="loading-tip">加载中…</div>
      <template v-else>
        <div v-if="list.length === 0" class="empty-state">暂无权益</div>
        <div v-else class="benefit-list">
          <div v-for="(item, idx) in list" :key="idx" class="benefit-card">
            <div class="benefit-card__icon">🎁</div>
            <div class="benefit-card__info">
              <div class="benefit-card__name">{{ item.name }}</div>
              <div class="benefit-card__desc">{{ item.desc }}</div>
              <div class="benefit-card__expire">有效期至 {{ item.expire }}</div>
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
import { userApi } from '@/api'
// import type { UserBenefit } from '@/types' // not yet exported; use any

const router = useRouter()
const toast = inject<(msg: string) => void>('toast')

const loading = ref(true)
const list = ref<any[]>([])

function goBack() {
  router.back()
}

onMounted(async () => {
  try {
    const res = await userApi.benefits()
    list.value = Array.isArray(res) ? res : (res.data ?? res.items ?? [])
  } catch {
    toast?.('加载权益列表失败')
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
.benefit-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.benefit-card {
  display: flex;
  align-items: center;
  background: #fff;
  border-radius: 10px;
  padding: 14px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}
.benefit-card__icon {
  font-size: 28px;
  margin-right: 12px;
  flex-shrink: 0;
}
.benefit-card__info {
  flex: 1;
  min-width: 0;
}
.benefit-card__name {
  font-size: 15px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}
.benefit-card__desc {
  font-size: 13px;
  color: #666;
  margin-bottom: 4px;
}
.benefit-card__expire {
  font-size: 12px;
  color: #999;
}
</style>
