<template>
  <div class="h5-page h5-page--active h5-creations">
    <!-- ===== Page Header ===== -->
    <div class="h5-creations-header">
      <button class="h5-creations-back" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M15 18l-6-6 6-6" />
        </svg>
      </button>
      <h1 class="h5-creations-title">我的创意</h1>
      <div class="h5-creations-header-spacer"></div>
    </div>

    <!-- ===== Tab Bar ===== -->
    <div class="h5-creations-tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        :class="['h5-creations-tab', { active: activeTab === tab.key }]"
        @click="activeTab = tab.key"
      >
        {{ tab.label }}
        <span v-if="getTabCount(tab.key) > 0" class="h5-creations-tab-badge">{{ getTabCount(tab.key) }}</span>
      </button>
    </div>

    <!-- ===== Creations List ===== -->
    <div class="h5-creations-list" v-if="filteredCreations.length > 0">
      <div
        v-for="creation in filteredCreations"
        :key="creation.id"
        class="h5-creations-card"
      >
        <!-- Card Header -->
        <div class="h5-creations-card-header">
          <span :class="['h5-creations-status-badge', getStatusClass(creation.status)]">
            {{ getStatusLabel(creation.status) }}
          </span>
          <span class="h5-creations-date">{{ formatDate(creation.created_at) }}</span>
        </div>

        <!-- Card Body -->
        <div class="h5-creations-card-body">
          <h3 class="h5-creations-card-title">{{ creation.title }}</h3>
          <p class="h5-creations-card-content">{{ creation.content }}</p>
          <div class="h5-creations-card-meta">
            <span class="h5-creations-meta-item" v-if="creation.exp_type">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M12 2L2 7l10 5 10-5-10-5z" />
              </svg>
              {{ creation.exp_type }}
            </span>
            <span class="h5-creations-meta-item" v-if="creation.with_whom">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="8" r="4" />
                <path d="M4 20c0-4 3.6-8 8-8s8 4 8 8" />
              </svg>
              {{ creation.with_whom }}
            </span>
            <span class="h5-creations-meta-item h5-creations-meta-item--support">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                <path d="M22 4L12 14.01l-3-3" />
              </svg>
              {{ creation.support_count }} 票
            </span>
          </div>
        </div>

        <!-- Card Actions -->
        <div class="h5-creations-card-actions">
          <button
            v-if="creation.status === 'pending'"
            class="h5-creations-btn h5-creations-btn-ghost"
            @click="editCreation(creation)"
          >
            编辑
          </button>
          <button
            class="h5-creations-btn h5-creations-btn-primary"
            @click="viewDetail(creation)"
          >
            查看详情
          </button>
        </div>
      </div>
    </div>

    <!-- ===== Empty State ===== -->
    <div v-else-if="!loading" class="h5-creations-empty">
      <div class="h5-creations-empty-icon">
        <svg viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M60 20L20 40l40 20 40-20-40-20z" stroke-opacity="0.25" />
          <path d="M20 60l40 20 40-20" stroke-opacity="0.2" />
          <path d="M20 80l40 20 40-20" stroke-opacity="0.15" />
        </svg>
      </div>
      <p class="h5-creations-empty-text">暂无创意记录</p>
      <p class="h5-creations-empty-sub">去共创广场提交你的想法吧</p>
      <button class="h5-creations-empty-btn" @click="goCreate">去共创</button>
    </div>

    <!-- ===== Loading ===== -->
    <div v-if="loading" class="h5-creations-loading">
      <div class="h5-creations-spinner"></div>
      <span>加载中...</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { userApi } from '@/api'
import type { Creation } from '@/types'

const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))

/* ------------------------------------------------------------------ */
/*  Types & Constants                                                  */
/* ------------------------------------------------------------------ */

type TabKey = 'all' | 'pending' | 'confirmed' | 'rejected'

const tabs: { key: TabKey; label: string; statuses: string[] }[] = [
  { key: 'all',       label: '全部',     statuses: [] },
  { key: 'pending',   label: '审核中',   statuses: ['pending'] },
  { key: 'confirmed', label: '已通过',   statuses: ['confirmed'] },
  { key: 'rejected',  label: '已驳回',   statuses: ['rejected'] },
]

const STATUS_MAP: Record<string, { label: string; color: string; bg: string }> = {
  pending:    { label: '审核中', color: '#d97706', bg: '#fef3c7' },
  confirmed:  { label: '已通过', color: '#059669', bg: '#d1fae5' },
  rejected:   { label: '已驳回', color: '#dc2626', bg: '#fee2e2' },
  graduated:  { label: '已毕业', color: '#7c3aed', bg: '#ede9fe' },
}

const mockCreations: Creation[] = [
  { id: 1, user_id: 1, scenic_area_id: 1, title: '纳西东巴文体验工坊', content: '让游客亲手体验古老的东巴文字书写，感受纳西族文化的魅力', exp_type: '文化体验', with_whom: '亲子/朋友', price_min: 88, price_max: 168, duration_min: 120, expect_date: '2026-09', internal_test_willing: true, refundable_deposit_willing: false, status: 'confirmed', support_count: 42, intention_count: 15, view_count: 230, is_confirmed: true, reject_reason: null, created_at: '2026-08-01T10:00:00' },
  { id: 2, user_id: 1, scenic_area_id: 2, title: '白族扎染体验课', content: '在洱海边体验传统扎染工艺，制作属于自己的扎染作品', exp_type: '手作体验', with_whom: '闺蜜', price_min: 68, price_max: 128, duration_min: 90, expect_date: '2026-10', internal_test_willing: true, refundable_deposit_willing: true, status: 'pending', support_count: 18, intention_count: 8, view_count: 156, is_confirmed: false, reject_reason: null, created_at: '2026-08-10T14:30:00' },
  { id: 3, user_id: 1, scenic_area_id: 1, title: '星空露营观星团', content: '在玉龙雪山脚下露营，专业天文望远镜观星', exp_type: '户外探险', with_whom: '朋友', price_min: 299, price_max: 399, duration_min: 360, expect_date: '2026-08', internal_test_willing: false, refundable_deposit_willing: false, status: 'rejected', support_count: 5, intention_count: 2, view_count: 89, is_confirmed: false, reject_reason: '季节不匹配', created_at: '2026-07-20T09:00:00' },
]

/* ------------------------------------------------------------------ */
/*  State                                                              */
/* ------------------------------------------------------------------ */

const router = useRouter()
const loading = ref(true)
const creations = ref<Creation[]>([])
const activeTab = ref<TabKey>('all')

/* ------------------------------------------------------------------ */
/*  Computed                                                           */
/* ------------------------------------------------------------------ */

const filteredCreations = computed(() => {
  if (activeTab.value === 'all') return creations.value
  const tab = tabs.find(t => t.key === activeTab.value)
  if (!tab || tab.statuses.length === 0) return creations.value
  return creations.value.filter(c => tab.statuses.includes(c.status))
})

function getTabCount(key: TabKey): number {
  if (key === 'all') return creations.value.length
  const tab = tabs.find(t => t.key === key)
  if (!tab || tab.statuses.length === 0) return 0
  return creations.value.filter(c => tab.statuses.includes(c.status)).length
}

/* ------------------------------------------------------------------ */
/*  Helpers                                                            */
/* ------------------------------------------------------------------ */

function getStatusLabel(status: string): string {
  return STATUS_MAP[status]?.label ?? '未知'
}

function getStatusClass(status: string): string {
  const map: Record<string, string> = {
    pending:   'status-orange',
    confirmed: 'status-green',
    rejected:  'status-red',
    graduated: 'status-purple',
  }
  return map[status] ?? 'status-dim'
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

/* ------------------------------------------------------------------ */
/*  Actions                                                            */
/* ------------------------------------------------------------------ */

function goBack() {
  router.back()
}

function goCreate() {
  router.push('/h5/cocreate')
}

function editCreation(creation: Creation) {
  // TODO: navigate to edit page
  toast(`编辑功能开发中: ${creation.title}`)
}

function viewDetail(creation: Creation) {
  // 创意可能已转化为项目，尝试跳转项目详情
  if (creation.is_confirmed) {
    toast('该创意已立项，正在跳转…')
    // 后端 myCreations 返回的数据可能包含 project_id
    const pid = (creation as any).project_id
    if (pid) {
      router.push(`/h5/project/${pid}`)
      return
    }
  }
  toast('该创意暂未立项，请等待景区评审')
}

/* ------------------------------------------------------------------ */
/*  Data Loading                                                       */
/* ------------------------------------------------------------------ */

onMounted(async () => {
  loading.value = true
  try {
    const res = await userApi.myCreations()
    if (res && Array.isArray(res) && res.length > 0) {
      creations.value = res
    } else {
      creations.value = mockCreations
    }
  } catch {
    creations.value = mockCreations
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.h5-page--active { transform: none !important; }
/* ================================================================ */
/*  My Creations Page                                                */
/* ================================================================ */

.h5-creations {
  position: fixed;
  inset: 0;
  z-index: 80;
  background: #f5f5f7;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 16px;
}
.h5-creations::-webkit-scrollbar { display: none; }

/* ---- Header ---- */
.h5-creations-header {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #fff;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  position: sticky;
  top: 0;
  z-index: 10;
}

.h5-creations-back {
  width: 36px;
  height: 36px;
  border: none;
  background: #f3f4f6;
  border-radius: 10px;
  display: grid;
  place-items: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: background 0.2s;
}

.h5-creations-back:active {
  background: #e5e7eb;
}

.h5-creations-back svg {
  width: 20px;
  height: 20px;
  color: #374151;
}

.h5-creations-title {
  flex: 1;
  text-align: center;
  font-size: 17px;
  font-weight: 600;
  color: #111827;
  margin: 0;
}

.h5-creations-header-spacer {
  width: 36px;
  flex-shrink: 0;
}

/* ---- Tab Bar ---- */
.h5-creations-tabs {
  display: flex;
  gap: 6px;
  padding: 12px 16px;
  background: #fff;
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  position: sticky;
  top: 60px;
  z-index: 10;
}

.h5-creations-tabs::-webkit-scrollbar {
  display: none;
}

.h5-creations-tab {
  flex: 1;
  min-width: 0;
  padding: 8px 4px;
  border: none;
  background: #f3f4f6;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.25s ease;
  white-space: nowrap;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

.h5-creations-tab.active {
  background: linear-gradient(135deg, #7c3aed, #a855f7);
  color: #fff;
  box-shadow: 0 2px 8px rgba(124, 58, 237, 0.3);
}

.h5-creations-tab-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 16px;
  height: 16px;
  padding: 0 4px;
  border-radius: 8px;
  font-size: 10px;
  font-weight: 600;
  background: rgba(107, 114, 128, 0.15);
  color: #6b7280;
}

.h5-creations-tab.active .h5-creations-tab-badge {
  background: rgba(255, 255, 255, 0.25);
  color: #fff;
}

/* ---- Creations List ---- */
.h5-creations-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 12px 16px;
}

/* ---- Creation Card ---- */
.h5-creations-card {
  background: #fff;
  border-radius: 14px;
  overflow: hidden;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
  transition: transform 0.2s ease;
}

.h5-creations-card:active {
  transform: scale(0.99);
}

/* -- Card Header -- */
.h5-creations-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px 0;
}

.h5-creations-status-badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.h5-creations-status-badge.status-orange {
  color: #d97706;
  background: #fef3c7;
}

.h5-creations-status-badge.status-green {
  color: #059669;
  background: #d1fae5;
}

.h5-creations-status-badge.status-red {
  color: #dc2626;
  background: #fee2e2;
}

.h5-creations-status-badge.status-purple {
  color: #7c3aed;
  background: #ede9fe;
}

.h5-creations-status-badge.status-dim {
  color: #9ca3af;
  background: #f3f4f6;
}

.h5-creations-date {
  font-size: 12px;
  color: #9ca3af;
}

/* -- Card Body -- */
.h5-creations-card-body {
  padding: 12px 16px;
}

.h5-creations-card-title {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
  margin: 0 0 6px;
  line-height: 1.4;
}

.h5-creations-card-content {
  font-size: 13px;
  color: #6b7280;
  line-height: 1.5;
  margin: 0 0 10px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.h5-creations-card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.h5-creations-meta-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #9ca3af;
}

.h5-creations-meta-item svg {
  width: 14px;
  height: 14px;
  flex-shrink: 0;
}

.h5-creations-meta-item--support {
  color: #7c3aed;
  font-weight: 500;
}

/* -- Card Actions -- */
.h5-creations-card-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  padding: 8px 16px 14px;
}

.h5-creations-btn {
  padding: 7px 16px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  border: none;
  white-space: nowrap;
}

.h5-creations-btn:active {
  transform: scale(0.96);
}

.h5-creations-btn-ghost {
  background: transparent;
  color: #7c3aed;
  border: 1px solid #e5e7eb;
}

.h5-creations-btn-ghost:active {
  background: #f9fafb;
}

.h5-creations-btn-primary {
  background: linear-gradient(135deg, #7c3aed, #a855f7);
  color: #fff;
  box-shadow: 0 2px 6px rgba(124, 58, 237, 0.25);
}

.h5-creations-btn-primary:active {
  box-shadow: 0 1px 3px rgba(124, 58, 237, 0.3);
}

/* ---- Empty State ---- */
.h5-creations-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 32px;
  text-align: center;
}

.h5-creations-empty-icon {
  width: 100px;
  height: 100px;
  color: #d1d5db;
  margin-bottom: 20px;
}

.h5-creations-empty-icon svg {
  width: 100%;
  height: 100%;
}

.h5-creations-empty-text {
  font-size: 16px;
  font-weight: 600;
  color: #6b7280;
  margin: 0 0 6px;
}

.h5-creations-empty-sub {
  font-size: 13px;
  color: #9ca3af;
  margin: 0 0 24px;
}

.h5-creations-empty-btn {
  padding: 10px 32px;
  border: none;
  border-radius: 24px;
  background: linear-gradient(135deg, #7c3aed, #a855f7);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
  transition: transform 0.2s ease;
}

.h5-creations-empty-btn:active {
  transform: scale(0.96);
}

/* ---- Loading ---- */
.h5-creations-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 40px;
  font-size: 13px;
  color: #9ca3af;
}

.h5-creations-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid #e5e7eb;
  border-top-color: #7c3aed;
  border-radius: 50%;
  animation: h5-creations-spin 0.6s linear infinite;
}

@keyframes h5-creations-spin {
  to { transform: rotate(360deg); }
}
</style>
