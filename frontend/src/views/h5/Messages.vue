<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { userApi } from '@/api'
import type { Notification } from '@/types'

const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))
const router = useRouter()

/* ---------- Data ---------- */
const messages = ref<Notification[]>([])
const loading = ref(false)
const activeCategory = ref('all')
const showDetail = ref(false)
const detailMsg = ref<Notification | null>(null)

const categories = [
  { key: 'project', label: '项目', gradient: 'linear-gradient(135deg, #7C3AED, #A78BFA)', badge: 3 },
  { key: 'order', label: '订单', gradient: 'linear-gradient(135deg, #3B82F6, #60A5FA)', badge: 1 },
  { key: 'audit', label: '审核', gradient: 'linear-gradient(135deg, #F59E0B, #FBBF24)', badge: 0 },
  { key: 'system', label: '系统', gradient: 'linear-gradient(135deg, #10B981, #34D399)', badge: 0 },
]

const typeGradients: Record<string, string> = {
  project: 'linear-gradient(135deg, #7C3AED, #A78BFA)',
  order: 'linear-gradient(135deg, #3B82F6, #60A5FA)',
  audit: 'linear-gradient(135deg, #F59E0B, #FBBF24)',
  system: 'linear-gradient(135deg, #10B981, #34D399)',
}

const typeIcons: Record<string, string> = {
  project: 'M128 32l28 60 64 8-48 44 14 64-58-32-58 32 14-64-48-44 64-8z',
  order: 'rect',
  audit: 'path-shield',
  system: 'circle',
}

/* ---------- Mock data ---------- */
const mockMessages: Notification[] = [
  { id: 1, notif_type: 'project', title: '项目进展通知', content: '你支持的「东巴文体验工坊」已进入内测招募阶段', link: null, is_read: false, created_at: '10分钟前' },
  { id: 2, notif_type: 'order', title: '购票成功', content: '您已成功购买「东巴文体验工坊」8月23日场次', link: null, is_read: false, created_at: '2小时前' },
  { id: 3, notif_type: 'system', title: '实名认证通过', content: '恭喜！您的实名认证已审核通过，可正常购票', link: null, is_read: true, created_at: '昨天' },
]

/* ---------- Computed ---------- */
const filteredMessages = computed(() => {
  if (activeCategory.value === 'all') return messages.value
  return messages.value.filter((m) => m.notif_type === activeCategory.value)
})

const totalUnread = computed(() => messages.value.filter((m) => !m.is_read).length)

/* ---------- Methods ---------- */
async function fetchMessages() {
  loading.value = true
  try {
    const res = await userApi.notifications()
    if (res && res.length > 0) {
      messages.value = res
    } else {
      messages.value = mockMessages
    }
  } catch {
    messages.value = mockMessages
  } finally {
    loading.value = false
  }
}

function viewMessage(msg: Notification) {
  if (!msg.is_read) {
    msg.is_read = true
    userApi.readNotification(msg.id).catch(() => {})
  }
  detailMsg.value = msg
  showDetail.value = true
}

function closeDetail() {
  showDetail.value = false
}

function goDetailLink() {
  const link = detailMsg.value?.link
  if (link) {
    showDetail.value = false
    router.push(link)
  }
}

function selectCategory(key: string) {
  activeCategory.value = key
}

async function markAllRead() {
  try {
    await userApi.readAll()
  } catch {
    // ignore
  }
  messages.value.forEach((m) => {
    m.is_read = true
  })
}

function goBack() {
  router.back()
}

/* ---------- Lifecycle ---------- */
onMounted(fetchMessages)
</script>

<template>
  <div class="h5-page active h5-messages-page">
    <!-- Page top -->
    <div class="h5-page-top">
      <button class="back" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="15 18 9 12 15 6" />
        </svg>
      </button>
      <span class="pt-title">消息中心</span>
      <button class="h5-mark-all-read" @click="markAllRead">全部已读</button>
    </div>

    <!-- Scrollable body -->
    <div class="h5-page-body h5-msg-body">
      <!-- Category icons -->
      <div class="h5-msg-categories">
        <div
          v-for="cat in categories"
          :key="cat.key"
          class="h5-msg-cat-item"
          :class="{ active: activeCategory === cat.key }"
          @click="selectCategory(cat.key)"
        >
          <div class="h5-msg-cat-circle" :style="{ background: cat.gradient }">
            <svg viewBox="0 0 256 256" class="h5-msg-cat-icon">
              <!-- Star (project) -->
              <path v-if="cat.key === 'project'" d="M128 32l28 60 64 8-48 44 14 64-58-32-58 32 14-64-48-44 64-8z" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" />
              <!-- Calendar (order) -->
              <template v-else-if="cat.key === 'order'">
                <rect x="40" y="56" width="176" height="144" rx="12" fill="none" stroke="white" stroke-width="12" />
                <path d="M40 96h176" fill="none" stroke="white" stroke-width="12" />
              </template>
              <!-- Shield (audit) -->
              <path v-else-if="cat.key === 'audit'" d="M128 32l80 32v56c0 48-32 80-80 104-48-24-80-56-80-104V64z" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" />
              <!-- Clock (system) -->
              <template v-else>
                <circle cx="128" cy="128" r="96" fill="none" stroke="white" stroke-width="12" />
                <path d="M128 80v48l32 16" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" />
              </template>
            </svg>
            <!-- Badge -->
            <div v-if="cat.badge > 0" class="h5-msg-cat-badge">{{ cat.badge }}</div>
          </div>
          <span class="h5-msg-cat-label">{{ cat.label }}</span>
        </div>
      </div>

      <!-- Loading skeleton -->
      <div v-if="loading && filteredMessages.length === 0" class="h5-msg-list">
        <div v-for="n in 3" :key="n" class="h5-msg-item h5-msg-skeleton">
          <div class="h5-msg-icon" style="opacity:.4"></div>
          <div class="h5-msg-content">
            <div style="height:14px;width:60%;background:var(--h5-surface-2);border-radius:6px;margin-bottom:6px"></div>
            <div style="height:11px;width:80%;background:var(--h5-surface-2);border-radius:6px"></div>
          </div>
        </div>
      </div>

      <!-- Message list -->
      <div v-else class="h5-msg-list">
        <div
          v-for="msg in filteredMessages"
          :key="msg.id"
          class="h5-msg-item"
          @click="viewMessage(msg)"
        >
          <div class="h5-msg-icon" :style="{ background: typeGradients[msg.notif_type] || typeGradients.system }">
            <svg viewBox="0 0 256 256" class="h5-msg-icon-svg">
              <path v-if="msg.notif_type === 'project'" d="M128 32l28 60 64 8-48 44 14 64-58-32-58 32 14-64-48-44 64-8z" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" />
              <template v-else-if="msg.notif_type === 'order'">
                <rect x="40" y="56" width="176" height="144" rx="12" fill="none" stroke="white" stroke-width="12" />
                <path d="M40 96h176" fill="none" stroke="white" stroke-width="12" />
              </template>
              <path v-else-if="msg.notif_type === 'audit'" d="M128 32l80 32v56c0 48-32 80-80 104-48-24-80-56-80-104V64z" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" />
              <template v-else>
                <circle cx="128" cy="128" r="96" fill="none" stroke="white" stroke-width="12" />
                <path d="M128 80v48l32 16" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" />
              </template>
            </svg>
          </div>
          <div class="h5-msg-content">
            <div class="h5-msg-header">
              <span class="h5-msg-title">{{ msg.title }}</span>
              <span class="h5-msg-time">{{ msg.created_at }}</span>
            </div>
            <div class="h5-msg-desc">{{ msg.content }}</div>
          </div>
        </div>
      </div>

      <!-- Empty state -->
      <div v-if="!loading && filteredMessages.length === 0" class="h5-msg-empty">
        <svg viewBox="0 0 24 24" fill="none" stroke="var(--h5-dim)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="width:48px;height:48px;margin-bottom:12px">
          <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
          <path d="M13.73 21a2 2 0 0 1-3.46 0" />
        </svg>
        <div class="h5-msg-empty-text">暂无消息</div>
      </div>
    </div>

    <!-- Detail popup -->
    <Teleport to="body">
      <Transition name="h5-fade">
        <div v-if="showDetail" class="h5-msg-mask" @click.self="closeDetail">
          <div class="h5-msg-detail">
            <div class="h5-msg-detail-head">
              <div class="h5-msg-detail-icon" :style="{ background: typeGradients[detailMsg?.notif_type || 'system'] || typeGradients.system }">
                <svg viewBox="0 0 256 256" width="20" height="20">
                  <path v-if="detailMsg?.notif_type === 'project'" d="M128 32l28 60 64 8-48 44 14 64-58-32-58 32 14-64-48-44 64-8z" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" />
                  <template v-else-if="detailMsg?.notif_type === 'order'">
                    <rect x="40" y="56" width="176" height="144" rx="12" fill="none" stroke="white" stroke-width="12" />
                    <path d="M40 96h176" fill="none" stroke="white" stroke-width="12" />
                  </template>
                  <path v-else-if="detailMsg?.notif_type === 'audit'" d="M128 32l80 32v56c0 48-32 80-80 104-48-24-80-56-80-104V64z" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" />
                  <template v-else>
                    <circle cx="128" cy="128" r="96" fill="none" stroke="white" stroke-width="12" />
                    <path d="M128 80v48l32 16" fill="none" stroke="white" stroke-width="12" stroke-linecap="round" />
                  </template>
                </svg>
              </div>
              <div class="h5-msg-detail-meta">
                <div class="h5-msg-detail-title">{{ detailMsg?.title }}</div>
                <div class="h5-msg-detail-time">{{ detailMsg?.created_at }}</div>
              </div>
              <button class="h5-msg-detail-close" @click="closeDetail">✕</button>
            </div>
            <div class="h5-msg-detail-body">{{ detailMsg?.content || '暂无详情' }}</div>
            <div v-if="detailMsg?.link" class="h5-msg-detail-actions">
              <button class="h5-msg-detail-go" @click="goDetailLink">查看关联内容 →</button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.h5-messages-page {
  transform: translateX(0);
}

.h5-msg-body {
  padding-top: calc(env(safe-area-inset-top) + 64px);
}

/* Mark all read button */
.h5-mark-all-read {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: var(--h5-pink, #FF6B9D);
  font-size: 13px;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 20px;
  cursor: pointer;
}

/* Categories */
.h5-msg-categories {
  display: flex;
  justify-content: space-around;
  padding: 20px 16px;
  margin-bottom: 8px;
}

.h5-msg-cat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.h5-msg-cat-circle {
  position: relative;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  transition: transform 0.2s;
}

.h5-msg-cat-item.active .h5-msg-cat-circle {
  transform: scale(1.1);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.h5-msg-cat-icon {
  width: 32px;
  height: 32px;
}

.h5-msg-cat-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  min-width: 20px;
  height: 20px;
  border-radius: 10px;
  background: #EF4444;
  color: white;
  font-size: 11px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 5px;
  border: 2px solid var(--h5-bg, #0F0F1A);
}

.h5-msg-cat-label {
  font-size: 13px;
  color: var(--h5-text, #E2E8F0);
  font-weight: 500;
}

.h5-msg-cat-item.active .h5-msg-cat-label {
  color: var(--h5-pink, #FF6B9D);
}

/* Message list */
.h5-msg-list {
  padding: 0 16px;
}

.h5-msg-item {
  display: flex;
  gap: 12px;
  padding: 16px 0;
  border-bottom: 1px solid var(--h5-border, rgba(255, 255, 255, 0.06));
}

.h5-msg-item:last-child {
  border-bottom: none;
}

.h5-msg-icon {
  flex-shrink: 0;
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: grid;
  place-items: center;
}

.h5-msg-icon-svg {
  width: 24px;
  height: 24px;
}

.h5-msg-content {
  flex: 1;
  min-width: 0;
}

.h5-msg-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.h5-msg-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--h5-text, #E2E8F0);
}

.h5-msg-time {
  font-size: 12px;
  color: var(--h5-dim, #94A3B8);
  flex-shrink: 0;
}

.h5-msg-desc {
  font-size: 13px;
  color: var(--h5-dim, #94A3B8);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Loading skeleton */
.h5-msg-skeleton {
  border-bottom: 1px solid var(--h5-border, rgba(255, 255, 255, 0.06));
}

/* Empty state */
.h5-msg-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 48px 0;
}

.h5-msg-empty-text {
  font-size: 14px;
  color: var(--h5-dim);
  font-weight: 600;
}

/* Detail popup */
.h5-msg-mask {
  position: fixed;
  inset: 0;
  z-index: 9999;
  background: rgba(0, 0, 0, 0.55);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.h5-msg-detail {
  width: 100%;
  max-width: 420px;
  background: var(--h5-card, #1e293b);
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
}
.h5-msg-detail-head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}
.h5-msg-detail-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
}
.h5-msg-detail-meta {
  flex: 1;
  min-width: 0;
}
.h5-msg-detail-title {
  font-size: 15px;
  font-weight: 700;
  color: var(--h5-text, #e2e8f0);
}
.h5-msg-detail-time {
  font-size: 11px;
  color: var(--h5-dim, #94a3b8);
  margin-top: 2px;
}
.h5-msg-detail-close {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.08);
  color: var(--h5-dim, #94a3b8);
  font-size: 14px;
  cursor: pointer;
  flex-shrink: 0;
}
.h5-msg-detail-body {
  font-size: 14px;
  line-height: 1.7;
  color: var(--h5-text, #e2e8f0);
  white-space: pre-wrap;
  word-break: break-word;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 10px;
  padding: 14px;
}
.h5-msg-detail-actions {
  margin-top: 14px;
  text-align: right;
}
.h5-msg-detail-go {
  border: none;
  background: var(--h5-pink, #ff6b9d);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  padding: 8px 16px;
  border-radius: 20px;
  cursor: pointer;
}
.h5-fade-enter-active,
.h5-fade-leave-active {
  transition: opacity 0.2s;
}
.h5-fade-enter-from,
.h5-fade-leave-to {
  opacity: 0;
}
.h5-msg-item {
  cursor: pointer;
}
</style>
