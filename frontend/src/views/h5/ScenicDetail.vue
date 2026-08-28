<template>
  <div class="h5-scenic-detail">
    <!-- ========== Loading State ========== -->
    <div v-if="loading" class="h5-loading">
      <div class="h5-loading-spinner"></div>
      <span>加载中…</span>
    </div>

    <template v-else-if="scenic">
      <!-- ========== Page Top Bar ========== -->
      <div class="h5-detail-topbar">
        <button class="h5-detail-back" @click="goBack">
          <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="20">
            <path d="M152 48l-72 80 72 80" />
          </svg>
        </button>
        <span class="h5-detail-title">景区详情</span>
        <div class="h5-detail-topbar-spacer"></div>
      </div>

      <!-- ========== Hero Image ========== -->
      <div class="h5-hero">
        <div class="h5-hero-bg">
          <img
            v-if="scenic.area.cover_url && !coverError"
            :src="scenic.area.cover_url"
            :alt="scenic.area.name"
            class="h5-hero-img"
            @error="onCoverError"
          />
          <div v-else class="h5-hero-fallback"></div>
          <div class="h5-hero-gradient"></div>
        </div>
        <div class="h5-hero-content">
          <h1 class="h5-hero-name">{{ scenic.area.name }}</h1>
          <div class="h5-hero-rating" v-if="avgScore > 0">
            <span class="h5-hero-star">★</span>
            <span>{{ avgScore.toFixed(1) }}</span>
          </div>
        </div>
      </div>

      <!-- ========== Info Grid ========== -->
      <div class="h5-info-grid">
        <div class="h5-info-cell">
          <span class="h5-info-label">开放时间</span>
          <span class="h5-info-value">{{ scenic.area.business_hours || '暂无' }}</span>
        </div>
        <div class="h5-info-divider"></div>
        <div class="h5-info-cell">
          <span class="h5-info-label">门票起</span>
          <span class="h5-info-value h5-info-price">{{ scenic.area.ticket_info || '免费' }}</span>
        </div>
        <div class="h5-info-divider"></div>
        <div class="h5-info-cell">
          <span class="h5-info-label">景区等级</span>
          <span class="h5-info-value">{{ scenicLevel }}</span>
        </div>
      </div>

      <!-- ========== 景区介绍 ========== -->
      <div class="h5-section">
        <h2 class="h5-section-title">景区介绍</h2>
        <p class="h5-section-text">{{ scenic.area.description || '暂无介绍' }}</p>
      </div>

      <!-- ========== 景区资源 ========== -->
      <div class="h5-section" v-if="scenic.resources && scenic.resources.length">
        <h2 class="h5-section-title">景区资源</h2>
        <div class="h5-resource-list">
          <div v-for="resource in scenic.resources" :key="resource.id" class="h5-resource-card">
            <div v-if="resource.images?.length" class="h5-resource-images">
              <img
                v-for="(image, imageIndex) in resource.images"
                :key="`${resource.id}-${imageIndex}`"
                :src="image"
                :alt="resource.name"
                class="h5-resource-img"
                @error="onResourceImageError"
              />
            </div>
            <div v-else class="h5-resource-placeholder">
              <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="14"><rect x="40" y="40" width="176" height="176" rx="16" /><circle cx="92" cy="96" r="16" /><path d="M48 184l48-48 32 32 24-24 56 56" /></svg>
            </div>
            <div class="h5-resource-info">
              <span class="h5-resource-name">{{ resource.name }}</span>
              <span class="h5-resource-desc">{{ resource.description || '景区特色资源' }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- ========== 可购买玩法 ========== -->
      <div class="h5-section" v-if="scenic.projects && scenic.projects.length">
        <h2 class="h5-section-title">可购买玩法</h2>
        <div class="h5-play-list">
          <div
            v-for="project in scenic.projects"
            :key="project.id"
            class="h5-play-card"
            @click="goProject(project.id)"
          >
            <div class="h5-play-cover">
              <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="12" stroke-linecap="round" stroke-linejoin="round">
                <rect x="40" y="56" width="176" height="144" rx="12" />
                <path d="M108 112l44 28-44 28z" fill="currentColor" />
              </svg>
            </div>
            <div class="h5-play-info">
              <span class="h5-play-name">{{ project.title }}</span>
              <span class="h5-play-desc">{{ project.description || '精彩体验等你来' }}</span>
              <div class="h5-play-bottom">
                <span class="h5-play-price" v-if="project.price != null">¥{{ project.price }}</span>
                <span class="h5-play-price" v-else>价格待定</span>
                <span class="h5-play-status">{{ projectStatusLabel(project.status) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ========== 征集创意 ========== -->
      <div class="h5-section">
        <h2 class="h5-section-title">征集创意</h2>
        <div class="h5-creation-prompt" @click="goPublish">
          <div class="h5-creation-icon">
            <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="16">
              <path d="M128 56v144M56 128h144" />
            </svg>
          </div>
          <div class="h5-creation-info">
            <span class="h5-creation-title">发布你的创意想法</span>
            <span class="h5-creation-sub">让景区为你量身定制专属体验</span>
          </div>
          <svg class="h5-creation-arrow" viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="18">
            <path d="M104 56l72 72-72 72" />
          </svg>
        </div>

        <!-- Existing creations list (if any) -->
        <div v-if="scenic.creations && scenic.creations.length" class="h5-creation-list">
          <div
            v-for="c in scenic.creations"
            :key="c.id"
            class="h5-creation-item"
          >
            <div class="h5-creation-item-header">
              <span class="h5-creation-item-title">{{ c.title }}</span>
              <span class="h5-creation-item-supports">{{ c.support_count }}人支持</span>
            </div>
            <p class="h5-creation-item-desc">{{ c.content }}</p>
          </div>
        </div>
      </div>

      <!-- ========== 游客评价 ========== -->
      <div class="h5-section">
        <h2 class="h5-section-title">游客评价</h2>

        <!-- Score summary -->
        <div class="h5-review-summary" v-if="avgScore > 0">
          <div class="h5-review-score-big">
            <span class="h5-review-score-num">{{ avgScore.toFixed(1) }}</span>
            <span class="h5-review-score-label">综合评分</span>
          </div>
          <div class="h5-review-count">共 {{ scenic.review_count }} 条评价</div>
        </div>

        <!-- Review list -->
        <div v-if="scenic.reviews && scenic.reviews.length" class="h5-review-list">
          <div
            v-for="(review, idx) in scenic.reviews.slice(0, 10)"
            :key="review.id ?? idx"
            class="h5-review-item"
          >
            <div class="h5-review-header">
              <div class="h5-review-avatar">
                <svg viewBox="0 0 256 256" fill="currentColor">
                  <circle cx="128" cy="96" r="40" />
                  <path d="M56 208c0-36 32-64 72-64s72 28 72 64" />
                </svg>
              </div>
              <div class="h5-review-meta">
                <span class="h5-review-nickname">{{ review.nickname || '匿名游客' }}</span>
                <span class="h5-review-date">{{ review.created_at }}</span>
              </div>
              <div class="h5-review-stars">
                <span v-for="s in 5" :key="s" class="h5-review-star" :class="{ filled: s <= Math.round(((review.fun_score || 0) + (review.service_score || 0) + (review.price_score || 0) + (review.safety_score || 0)) / 4) }">★</span>
              </div>
            </div>
            <p class="h5-review-text">{{ review.content || review.improvement || '好评' }}</p>
          </div>
        </div>

        <!-- Empty state -->
        <div v-else class="h5-review-empty">
          <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="14">
            <path d="M56 72h144v88H96l-40 32V72z" />
          </svg>
          <span>暂无评价，快来第一个点评吧</span>
        </div>
      </div>
    </template>

    <!-- ========== Error Fallback ========== -->
    <div v-else class="h5-error">
      <p>景区信息加载失败</p>
      <button class="h5-retry-btn" @click="fetchData">重新加载</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { scenicApi } from '@/api'
import type { ScenicDetail } from '@/types'
import { scenicCover } from '@/utils/images'
import { PROJECT_STATUS_LABEL } from '@/types'

const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))
const router = useRouter()
const route = useRoute()

/* ------------------------------------------------------------------ */
/*  State                                                              */
/* ------------------------------------------------------------------ */

const loading = ref(true)
const scenic = ref<ScenicDetail | null>(null)
const coverError = ref(false)

/* ------------------------------------------------------------------ */
/*  Mock Fallback                                                      */
/* ------------------------------------------------------------------ */

const mockScenic: ScenicDetail = {
  area: {
    id: 1,
    name: '石林风景区',
    province: '云南省',
    city: '昆明市',
    district: '石林彝族自治县',
    address: '云南省昆明市石林彝族自治县石林风景区',
    description:
      '石林风景区是世界自然遗产，被誉为"天下第一奇观"。景区由大石林、小石林、步哨山等片区组成，以喀斯特地貌景观著称。',
    cover_url: scenicCover(1),
    business_hours: '08:00',
    ticket_info: '¥130',
    lng: 103.28,
    lat: 24.82,
    cert_status: 1,
    status: 1,
  },
  cert_status: 1,
  resources: [],
  projects: [],
  creations: [],
  reviews: [],
  avg_scores: { overall: 4.8 },
  review_count: 2341,
}

/* ------------------------------------------------------------------ */
/*  Computed                                                           */
/* ------------------------------------------------------------------ */

const avgScore = computed(() => {
  if (!scenic.value) return 0
  const score = scenic.value.avg_scores?.overall
  return typeof score === 'number' ? score : 0
})

const scenicLevel = computed(() => {
  const cert = scenic.value?.area?.cert_status
  // cert_status: 0=未认证, 1=已认证
  if (cert === 1) return '已认证景区'
  return '待认证'
})

/* ------------------------------------------------------------------ */
/*  Methods                                                            */
/* ------------------------------------------------------------------ */

function projectStatusLabel(status: string): string {
  return PROJECT_STATUS_LABEL[status] || status
}

function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/h5/apps')
  }
}

function goProject(id: number) {
  router.push(`/h5/project/${id}`)
}

function goPublish() {
  router.push('/h5/cocreate')
}

/* ------------------------------------------------------------------ */
/*  Data Fetching                                                      */
/* ------------------------------------------------------------------ */

async function fetchData() {
  loading.value = true
  coverError.value = false
  const id = Number(route.params.id)
  if (!id) {
    scenic.value = mockScenic
    loading.value = false
    return
  }
  try {
    const res = await scenicApi.detailFull(id)
    scenic.value = res ?? mockScenic
  } catch {
    scenic.value = mockScenic
  } finally {
    loading.value = false
  }
}

function onCoverError() {
  coverError.value = true
}

function onResourceImageError(event: Event) {
  const image = event.target as HTMLImageElement
  image.hidden = true
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
/* ================================================================ */
/*  Layout & Containers                                              */
/* ================================================================ */

.h5-scenic-detail {
  position: fixed;
  inset: 0;
  z-index: 80;
  background-color: #f5f5f5;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 32px;
}
.h5-scenic-detail::-webkit-scrollbar { display: none; }

/* ================================================================ */
/*  Loading                                                          */
/* ================================================================ */

.h5-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  gap: 12px;
  color: #999;
  font-size: 14px;
}

.h5-loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #e5e5e5;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: h5-spin 0.8s linear infinite;
}

@keyframes h5-spin {
  to { transform: rotate(360deg); }
}

/* ================================================================ */
/*  Top Bar                                                          */
/* ================================================================ */

.h5-detail-topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  height: 48px;
  padding: 0 12px;
  background-color: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
}

.h5-detail-back {
  width: 36px;
  height: 36px;
  border: none;
  background: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border-radius: 50%;
  transition: background-color 0.2s;
}

.h5-detail-back:active {
  background-color: rgba(0, 0, 0, 0.06);
}

.h5-detail-back svg {
  width: 22px;
  height: 22px;
  color: #333;
}

.h5-detail-title {
  flex: 1;
  text-align: center;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.h5-detail-topbar-spacer {
  width: 36px;
}

/* ================================================================ */
/*  Hero                                                             */
/* ================================================================ */

.h5-hero {
  position: relative;
  width: 100%;
  height: 220px;
  overflow: hidden;
}

.h5-hero-bg {
  position: absolute;
  inset: 0;
}

.h5-hero-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.h5-hero-fallback {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.h5-hero-gradient {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to bottom,
    transparent 30%,
    rgba(0, 0, 0, 0.65) 100%
  );
}

.h5-hero-content {
  position: absolute;
  bottom: 20px;
  left: 16px;
  right: 16px;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
}

.h5-hero-name {
  font-size: 24px;
  font-weight: 700;
  color: #fff;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  margin: 0;
  line-height: 1.2;
}

.h5-hero-rating {
  display: flex;
  align-items: center;
  gap: 4px;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 16px;
  padding: 4px 12px;
  font-size: 14px;
  font-weight: 600;
  color: #fff;
  white-space: nowrap;
  flex-shrink: 0;
}

.h5-hero-star {
  color: #ffd700;
}

/* ================================================================ */
/*  Info Grid                                                        */
/* ================================================================ */

.h5-info-grid {
  display: flex;
  align-items: stretch;
  margin: -12px 16px 0;
  background: #fff;
  border-radius: 12px;
  padding: 16px 0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  position: relative;
  z-index: 2;
}

.h5-info-cell {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.h5-info-label {
  font-size: 12px;
  color: #999;
}

.h5-info-value {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.h5-info-price {
  color: #ff6b35;
}

.h5-info-divider {
  width: 1px;
  background: #eee;
  align-self: stretch;
  margin: 4px 0;
}

/* ================================================================ */
/*  Section                                                          */
/* ================================================================ */

.h5-section {
  margin: 16px 16px 0;
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.h5-section-title {
  font-size: 16px;
  font-weight: 700;
  color: #333;
  margin: 0 0 12px;
  padding-left: 8px;
  border-left: 3px solid #667eea;
}

.h5-section-text {
  font-size: 14px;
  line-height: 1.7;
  color: #666;
  margin: 0;
  white-space: pre-wrap;
}

/* ================================================================ */
/*  Play Cards (可购买玩法)                                           */
/* ================================================================ */

.h5-resource-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.h5-resource-card {
  display: flex;
  gap: 10px;
  padding: 10px;
  background: #fafbfc;
  border-radius: 10px;
}

.h5-resource-images,
.h5-resource-placeholder {
  width: 76px;
  height: 76px;
  flex: 0 0 76px;
  border-radius: 8px;
  overflow: hidden;
}

.h5-resource-images {
  display: flex;
  gap: 4px;
}

.h5-resource-img {
  width: 100%;
  height: 100%;
  flex: 0 0 100%;
  object-fit: cover;
}

.h5-resource-placeholder {
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: rgba(255, 255, 255, 0.85);
}

.h5-resource-placeholder svg {
  width: 34px;
  height: 34px;
}

.h5-resource-info {
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 5px;
}

.h5-resource-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.h5-resource-desc {
  color: #999;
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.h5-play-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.h5-play-card {
  display: flex;
  gap: 12px;
  padding: 12px;
  background: #fafbfc;
  border-radius: 10px;
  cursor: pointer;
  transition: background-color 0.2s, transform 0.15s;
}

.h5-play-card:active {
  transform: scale(0.98);
  background: #f0f1f3;
}

.h5-play-cover {
  width: 72px;
  height: 72px;
  border-radius: 8px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.h5-play-cover svg {
  width: 36px;
  height: 36px;
  color: #fff;
}

.h5-play-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4px;
}

.h5-play-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.h5-play-desc {
  font-size: 12px;
  color: #999;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.h5-play-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 2px;
}

.h5-play-price {
  font-size: 14px;
  font-weight: 700;
  color: #ff6b35;
}

.h5-play-status {
  font-size: 11px;
  color: #667eea;
  background: rgba(102, 126, 234, 0.08);
  border-radius: 4px;
  padding: 2px 6px;
}

/* ================================================================ */
/*  征集创意                                                          */
/* ================================================================ */

.h5-creation-prompt {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 12px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.06) 0%, rgba(118, 75, 162, 0.06) 100%);
  border: 1px dashed #667eea;
  border-radius: 10px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.h5-creation-prompt:active {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.12) 0%, rgba(118, 75, 162, 0.12) 100%);
}

.h5-creation-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.h5-creation-icon svg {
  width: 20px;
  height: 20px;
  color: #fff;
}

.h5-creation-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.h5-creation-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.h5-creation-sub {
  font-size: 12px;
  color: #999;
}

.h5-creation-arrow {
  width: 18px;
  height: 18px;
  color: #ccc;
  flex-shrink: 0;
}

.h5-creation-list {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.h5-creation-item {
  padding: 10px 12px;
  background: #fafbfc;
  border-radius: 8px;
}

.h5-creation-item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.h5-creation-item-title {
  font-size: 13px;
  font-weight: 600;
  color: #333;
}

.h5-creation-item-supports {
  font-size: 11px;
  color: #667eea;
}

.h5-creation-item-desc {
  font-size: 12px;
  color: #888;
  margin: 4px 0 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* ================================================================ */
/*  游客评价                                                          */
/* ================================================================ */

.h5-review-summary {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 12px;
}

.h5-review-score-big {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.h5-review-score-num {
  font-size: 32px;
  font-weight: 800;
  color: #ff6b35;
  line-height: 1;
}

.h5-review-score-label {
  font-size: 11px;
  color: #999;
  margin-top: 4px;
}

.h5-review-count {
  font-size: 12px;
  color: #999;
}

.h5-review-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.h5-review-item {
  padding: 12px;
  background: #fafbfc;
  border-radius: 10px;
}

.h5-review-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.h5-review-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #e8eaf0;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.h5-review-avatar svg {
  width: 20px;
  height: 20px;
  color: #bbb;
}

.h5-review-meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.h5-review-nickname {
  font-size: 13px;
  font-weight: 600;
  color: #333;
}

.h5-review-date {
  font-size: 11px;
  color: #bbb;
}

.h5-review-stars {
  display: flex;
  gap: 1px;
}

.h5-review-star {
  font-size: 12px;
  color: #ddd;
}

.h5-review-star.filled {
  color: #ffd700;
}

.h5-review-text {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
  margin: 8px 0 0;
}

.h5-review-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 24px 0;
  color: #ccc;
  font-size: 13px;
}

.h5-review-empty svg {
  width: 36px;
  height: 36px;
}

/* ================================================================ */
/*  Error                                                            */
/* ================================================================ */

.h5-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  gap: 16px;
  color: #999;
  font-size: 14px;
}

.h5-retry-btn {
  padding: 8px 24px;
  border: none;
  border-radius: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
}

.h5-retry-btn:active {
  opacity: 0.8;
}
</style>
