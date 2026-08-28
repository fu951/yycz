<script setup lang="ts">
/**
 * 项目详情页 (H5)
 * ──────────────────
 * Hero → 阶段流水线 → 项目信息 → 场次卡片 → 更新日志 → 收益分享 → 底部CTA
 */
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { projectApi, tradeApi } from '@/api'
import type { Project, ProjectSession } from '@/types'

/* ---------- inject ---------- */
const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))
const router = useRouter()
const route = useRoute()

/* ---------- route param ---------- */
const projectId = computed(() => Number(route.params.id) || 1)

/* ---------- mock data (fallback) ---------- */
const mockProject: Project & { sessions: ProjectSession[] } = {
  id: 1,
  creation_id: 101,
  title: '纳西东巴文体验工坊',
  description: '体验东巴文字书写，由非遗传承人亲授，亲手制作属于你的东巴文姓名卷轴。',
  scenic_area_id: 1,
  creator_id: 10,
  operator_id: 20,
  target_users: '文化爱好者 · 亲子',
  price: 128,
  expected_launch: '2026-09-01',
  status: 'beta',
  admission_passed: true,
  test_plan: null,
  revenue_share_principle: '创意提供者可获得项目净收益的 15% 分成，支持者可获得专属体验券。',
  risk_refund_desc: null,
  update_log: 'v1.2 · 新增东巴文姓名定制服务\nv1.1 · 调整体验时长为3小时\nv1.0 · 项目正式立项',
  created_at: '2026-06-01',
  sessions: [
    { id: 1, project_id: 1, session_date: '2026-08-23', start_time: '09:00', end_time: '12:00', remaining: 8, price: 128, capacity: 20, status: 1 },
    { id: 2, project_id: 1, session_date: '2026-08-24', start_time: '14:00', end_time: '17:00', remaining: 12, price: 128, capacity: 20, status: 1 },
  ],
}

/* ---------- state ---------- */
const project = ref<Project & { sessions: ProjectSession[] } | null>(null)
const loading = ref(true)

/* ---------- package modal state ---------- */
const showPackageModal = ref(false)
const selectedSession = ref<ProjectSession | null>(null)
const quantity = ref(1)
const packageLoading = ref(false)
const selectedPrice = computed(() => selectedSession.value?.price ?? projectData.value.price ?? 0)
const totalAmount = computed(() => Number(selectedPrice.value) * quantity.value)
const hasSessions = computed(() => (projectData.value.sessions?.length ?? 0) > 0)

/* ---------- computed helpers ---------- */
const projectData = computed(() => project.value || mockProject)

const statusBadgeText = computed(() => {
  const map: Record<string, string> = {
    idea: '创意征集中',
    scenic_review: '方案评审中',
    beta: '内测报名中',
    operating: '正式上线',
    review: '收益结算中',
  }
  return map[projectData.value.status] || '进行中'
})

/** 阶段流水线定义 */
interface StageItem {
  key: string
  label: string
}

const stages: StageItem[] = [
  { key: 'idea', label: '创意征集' },
  { key: 'scenic_review', label: '方案评审' },
  { key: 'beta', label: '内测招募' },
  { key: 'operating', label: '正式上线' },
  { key: 'review', label: '收益结算' },
]

const currentStageIndex = computed(() => {
  return stages.findIndex((s) => s.key === projectData.value.status)
})

function stageState(idx: number): 'done' | 'active' | 'pending' {
  if (idx < currentStageIndex.value) return 'done'
  if (idx === currentStageIndex.value) return 'active'
  return 'pending'
}

/** 项目来源（景区名 → 简单映射） */
const sourceLabel = computed(() => {
  // In real data this would come from scenic_area relation
  return '共创广场 · 游客原创'
})

/** 支持人数 */
const supportCount = computed(() => {
  // Mock: show a realistic number
  return 136
})

/** 更新日志行 */
const updateLogLines = computed(() => {
  return (projectData.value.update_log || '').split('\n').filter(Boolean)
})

/** 日期格式化 */
function formatDate(dateStr: string | null): string {
  if (!dateStr) return '--'
  const d = new Date(dateStr)
  const m = d.getMonth() + 1
  const day = d.getDate()
  const weekdays = ['日', '一', '二', '三', '四', '五', '六']
  return `${m}月${day}日 周${weekdays[d.getDay()]}`
}

function formatWeekday(dateStr: string): string {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return weekdays[d.getDay()]
}

/* ---------- actions ---------- */
function goBack() {
  router.back()
}

function openPackageModal(prefill?: ProjectSession) {
  if (prefill) {
    if (prefill.remaining <= 0) { toast('该场次已满员'); return }
    selectedSession.value = prefill
  } else if (!selectedSession.value && projectData.value.sessions?.length) {
    const firstAvailable = projectData.value.sessions.find(s => s.remaining > 0) || null
    selectedSession.value = firstAvailable
  }
  quantity.value = 1
  showPackageModal.value = true
}

function closePackageModal() {
  if (packageLoading.value) return
  showPackageModal.value = false
}

function selectSession(s: ProjectSession) {
  if (s.remaining <= 0) return
  selectedSession.value = s
  quantity.value = 1
}

function incQty() {
  const max = Math.min(5, selectedSession.value?.remaining ?? 1)
  if (quantity.value < max) quantity.value++
}

function decQty() {
  if (quantity.value > 1) quantity.value--
}

async function confirmPackage() {
  if (!selectedSession.value) { toast('请选择场次'); return }
  if (!projectId.value) { toast('项目信息不完整'); return }
  packageLoading.value = true
  try {
    const order = await tradeApi.createOrder({
      project_id: projectId.value,
      session_id: selectedSession.value.id,
      quantity: quantity.value,
    })
    if (order?.id) {
      toast('订单创建成功 ✅')
      showPackageModal.value = false
      router.push(`/h5/order/${order.id}?autoPay=1`)
    }
  } catch (e: any) {
    const msg = e?.message || '购票失败'
    if (msg.includes('实名')) {
      toast('购票需先实名认证，请前往「我的-实名认证」')
      router.push('/h5/profile')
    } else {
      toast(msg)
    }
  } finally {
    packageLoading.value = false
  }
}

async function onBuySession(session: ProjectSession) {
  openPackageModal(session)
}

function onEnroll() {
  if (!hasSessions.value) { toast('暂无可用场次'); return }
  openPackageModal()
}

/* ---------- data fetch ---------- */
async function fetchDetail() {
  loading.value = true
  try {
    // detail 接口已包含 sessions，无需单独请求
    const detail = await projectApi.detail(projectId.value)
    project.value = detail as any
  } catch {
    // fallback to mock
    project.value = { ...mockProject }
  } finally {
    loading.value = false
  }
}

/* ---------- lifecycle ---------- */
onMounted(fetchDetail)
</script>

<template>
  <div class="h5-project-detail">
    <!-- ========== Page Top Bar ========== -->
    <div class="h5-pd-topbar">
      <button class="h5-pd-back" @click="goBack" aria-label="返回">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M15 18l-6-6 6-6" />
        </svg>
      </button>
      <span class="h5-pd-topbar-title">项目详情</span>
      <div class="h5-pd-topbar-spacer" />
    </div>

    <!-- ========== Loading ========== -->
    <div v-if="loading" class="h5-pd-loading">
      <div class="h5-pd-loading-spinner" />
      <span>加载中…</span>
    </div>

    <template v-else>
      <!-- ========== Hero Section ========== -->
      <div class="h5-pd-hero">
        <div class="h5-pd-hero-bg" />
        <div class="h5-pd-hero-content">
          <span class="h5-pd-hero-badge">{{ statusBadgeText }}</span>
          <h1 class="h5-pd-hero-title">{{ projectData.title }}</h1>
          <p class="h5-pd-hero-desc">{{ projectData.description }}</p>
        </div>
        <!-- Decorative elements -->
        <div class="h5-pd-hero-deco h5-pd-hero-deco-1" />
        <div class="h5-pd-hero-deco h5-pd-hero-deco-2" />
      </div>

      <!-- ========== Stage Flow ========== -->
      <div class="h5-pd-card h5-pd-stage-card">
        <h3 class="h5-pd-section-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h5-pd-section-icon">
            <path d="M12 20h9" /><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z" />
          </svg>
          项目进程
        </h3>
        <div class="h5-pd-stepper">
          <div
            v-for="(stage, idx) in stages"
            :key="stage.key"
            class="h5-pd-step"
            :class="`h5-pd-step--${stageState(idx)}`"
          >
            <div class="h5-pd-step-node">
              <svg v-if="stageState(idx) === 'done'" class="h5-pd-step-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 6L9 17l-5-5" />
              </svg>
              <span v-else class="h5-pd-step-num">{{ idx + 1 }}</span>
            </div>
            <span class="h5-pd-step-label">{{ stage.label }}</span>
            <div v-if="idx < stages.length - 1" class="h5-pd-step-line" />
          </div>
        </div>
      </div>

      <!-- ========== Project Info ========== -->
      <div class="h5-pd-card h5-pd-info-card">
        <h3 class="h5-pd-section-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h5-pd-section-icon">
            <circle cx="12" cy="12" r="10" /><path d="M12 16v-4M12 8h.01" />
          </svg>
          项目信息
        </h3>
        <div class="h5-pd-info-rows">
          <div class="h5-pd-info-row">
            <span class="h5-pd-info-label">项目来源</span>
            <span class="h5-pd-info-value">{{ sourceLabel }}</span>
          </div>
          <div class="h5-pd-info-row">
            <span class="h5-pd-info-label">目标游客</span>
            <span class="h5-pd-info-value h5-pd-info-value--highlight">{{ projectData.target_users || '不限' }}</span>
          </div>
          <div class="h5-pd-info-row">
            <span class="h5-pd-info-label">责任主体</span>
            <span class="h5-pd-info-value">景区运营方</span>
          </div>
          <div class="h5-pd-info-row">
            <span class="h5-pd-info-label">支持人数</span>
            <span class="h5-pd-info-value h5-pd-info-value--num">{{ supportCount }}</span>
          </div>
        </div>
      </div>

      <!-- ========== Session Cards ========== -->
      <div id="h5-sessions" class="h5-pd-card h5-pd-sessions-card">
        <h3 class="h5-pd-section-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h5-pd-section-icon">
            <rect x="3" y="4" width="18" height="18" rx="2" ry="2" /><line x1="16" y1="2" x2="16" y2="6" /><line x1="8" y1="2" x2="8" y2="6" /><line x1="3" y1="10" x2="21" y2="10" />
          </svg>
          可选场次
        </h3>
        <div class="h5-pd-sessions-list">
          <div
            v-for="session in projectData.sessions"
            :key="session.id"
            class="h5-pd-session"
            :class="{ 'h5-pd-session--full': session.remaining <= 0 }"
          >
            <div class="h5-pd-session-date">
              <div class="h5-pd-session-day">{{ new Date(session.session_date).getDate() }}</div>
              <div class="h5-pd-session-month">{{ new Date(session.session_date).getMonth() + 1 }}月</div>
              <div class="h5-pd-session-weekday">{{ formatWeekday(session.session_date) }}</div>
            </div>
            <div class="h5-pd-session-info">
              <div class="h5-pd-session-time">{{ session.start_time }} - {{ session.end_time }}</div>
              <div class="h5-pd-session-meta">
                <span class="h5-pd-session-price">¥{{ session.price }}</span>
                <span class="h5-pd-session-remaining" :class="{ 'h5-pd-session-remaining--low': session.remaining <= 5 && session.remaining > 0 }">
                  余{{ session.remaining }}位
                </span>
              </div>
            </div>
            <button
              class="h5-pd-session-btn"
              :disabled="session.remaining <= 0"
              @click="onBuySession(session)"
            >
              {{ session.remaining > 0 ? '购票' : '已满' }}
            </button>
          </div>

          <!-- Empty sessions state -->
          <div v-if="!projectData.sessions || projectData.sessions.length === 0" class="h5-pd-sessions-empty">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="4" width="18" height="18" rx="2" ry="2" /><line x1="16" y1="2" x2="16" y2="6" /><line x1="8" y1="2" x2="8" y2="6" /><line x1="3" y1="10" x2="21" y2="10" />
            </svg>
            <span>暂无可用场次，敬请期待</span>
          </div>
        </div>
      </div>

      <!-- ========== Update Log ========== -->
      <div v-if="updateLogLines.length > 0" class="h5-pd-card h5-pd-log-card">
        <h3 class="h5-pd-section-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h5-pd-section-icon">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" />
          </svg>
          更新日志
        </h3>
        <div class="h5-pd-log-list">
          <div
            v-for="(line, idx) in updateLogLines"
            :key="idx"
            class="h5-pd-log-item"
          >
            <div class="h5-pd-log-dot" />
            <span>{{ line }}</span>
          </div>
        </div>
      </div>

      <!-- ========== Revenue Sharing ========== -->
      <div class="h5-pd-card h5-pd-revenue-card">
        <h3 class="h5-pd-section-title">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h5-pd-section-icon">
            <line x1="12" y1="1" x2="12" y2="23" /><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
          </svg>
          收益分享
        </h3>
        <p class="h5-pd-revenue-text">{{ projectData.revenue_share_principle || '收益分享规则待公布' }}</p>
      </div>

      <!-- ========== Spacer for bottom CTA ========== -->
      <div class="h5-pd-bottom-spacer" />
    </template>

    <!-- ========== Bottom CTA Bar ========== -->
    <div class="h5-pd-cta-bar">
      <div class="h5-pd-cta-price">
        <span class="h5-pd-cta-price-symbol">¥</span>
        <span class="h5-pd-cta-price-num">{{ projectData.price || 0 }}</span>
        <span class="h5-pd-cta-price-unit">起</span>
      </div>
      <button class="h5-pd-cta-btn" @click="onEnroll">
        立即报名
      </button>
    </div>

    <!-- ========== Package Modal (centered) ========== -->
    <Teleport to="body">
      <Transition name="h5-pd-package">
        <div v-if="showPackageModal" class="h5-pd-package-mask" @click.self="closePackageModal">
          <div class="h5-pd-package-card">
            <div class="h5-pd-package-head">
              <span class="h5-pd-package-title">选择套餐</span>
              <button class="h5-pd-package-close" @click="closePackageModal" aria-label="关闭">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M18 6L6 18M6 6l12 12" /></svg>
              </button>
            </div>
            <div v-if="!projectData.sessions?.length" class="h5-pd-package-empty">暂无可用场次，敬请期待</div>
            <template v-else>
              <div class="h5-pd-package-sessions">
                <button
                  v-for="s in projectData.sessions"
                  :key="s.id"
                  class="h5-pd-package-session"
                  :class="{ active: selectedSession?.id === s.id, full: s.remaining <= 0 }"
                  :disabled="s.remaining <= 0"
                  @click="selectSession(s)"
                >
                  <div class="h5-pd-package-session-date">{{ new Date(s.session_date).getDate() }}日 · {{ formatWeekday(s.session_date) }}</div>
                  <div class="h5-pd-package-session-time">{{ s.start_time }}-{{ s.end_time }}</div>
                  <div class="h5-pd-package-session-meta">
                    <span class="h5-pd-package-price">¥{{ s.price }}</span>
                    <span class="h5-pd-package-remaining" :class="{ low: s.remaining <= 5 && s.remaining > 0 }">{{ s.remaining <= 0 ? '已满' : `余${s.remaining}位` }}</span>
                  </div>
                </button>
              </div>
              <div class="h5-pd-package-qty">
                <span class="h5-pd-package-qty-label">数量</span>
                <div class="h5-pd-package-stepper">
                  <button class="h5-pd-package-step" :disabled="quantity <= 1" @click="decQty">−</button>
                  <span class="h5-pd-package-qty-num">{{ quantity }}</span>
                  <button class="h5-pd-package-step" :disabled="quantity >= Math.min(5, selectedSession?.remaining ?? 1)" @click="incQty">+</button>
                </div>
              </div>
              <div class="h5-pd-package-total">
                <span>合计</span><span class="h5-pd-package-total-price">¥{{ totalAmount }}</span>
              </div>
              <button class="h5-pd-package-confirm" :disabled="!selectedSession || packageLoading" @click="confirmPackage">
                <span v-if="packageLoading" class="h5-pd-package-spinner" />
                <span>{{ packageLoading ? '创建中…' : `确认购买 ¥${totalAmount}` }}</span>
              </button>
            </template>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
/* ================================================================
   Project Detail – H5 Scoped Styles
   All classes prefixed with h5-pd- (project-detail)
   ================================================================ */

/* ---------- Page Container ---------- */
.h5-project-detail {
  position: fixed;
  inset: 0;
  z-index: 80;
  background: #f5f6fa;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 80px;
}
.h5-project-detail::-webkit-scrollbar { display: none; }

/* ---------- Top Bar ---------- */
.h5-pd-topbar {
  position: sticky;
  top: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  height: 48px;
  padding: 0 12px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.h5-pd-back {
  width: 36px;
  height: 36px;
  border: none;
  background: transparent;
  border-radius: 10px;
  display: grid;
  place-items: center;
  cursor: pointer;
  color: #333;
  transition: background 0.2s;
}

.h5-pd-back:active {
  background: rgba(0, 0, 0, 0.06);
}

.h5-pd-back svg {
  width: 22px;
  height: 22px;
}

.h5-pd-topbar-title {
  flex: 1;
  text-align: center;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a2e;
  margin-right: 36px;
}

.h5-pd-topbar-spacer {
  width: 36px;
  flex-shrink: 0;
}

/* ---------- Loading ---------- */
.h5-pd-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 80px 0;
  color: #999;
  font-size: 14px;
}

.h5-pd-loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #e8e8f0;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: h5-pd-spin 0.8s linear infinite;
}

@keyframes h5-pd-spin {
  to { transform: rotate(360deg); }
}

/* ---------- Hero Section ---------- */
.h5-pd-hero {
  position: relative;
  overflow: hidden;
  padding: 32px 20px 28px;
}

.h5-pd-hero-bg {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  z-index: 0;
}

.h5-pd-hero-deco {
  position: absolute;
  border-radius: 50%;
  opacity: 0.12;
  background: #fff;
  z-index: 0;
}

.h5-pd-hero-deco-1 {
  width: 120px;
  height: 120px;
  top: -30px;
  right: -20px;
}

.h5-pd-hero-deco-2 {
  width: 80px;
  height: 80px;
  bottom: -10px;
  left: 20px;
}

.h5-pd-hero-content {
  position: relative;
  z-index: 1;
}

.h5-pd-hero-badge {
  display: inline-block;
  padding: 4px 14px;
  background: rgba(255, 255, 255, 0.22);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
  color: #fff;
  letter-spacing: 0.5px;
  margin-bottom: 14px;
}

.h5-pd-hero-title {
  margin: 0 0 10px;
  font-size: 24px;
  font-weight: 700;
  color: #fff;
  line-height: 1.3;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.h5-pd-hero-desc {
  margin: 0;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.85);
  line-height: 1.6;
}

/* ---------- Card Base ---------- */
.h5-pd-card {
  margin: 12px 16px;
  padding: 18px 16px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

/* ---------- Section Title ---------- */
.h5-pd-section-title {
  display: flex;
  align-items: center;
  gap: 6px;
  margin: 0 0 16px;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a2e;
}

.h5-pd-section-icon {
  width: 18px;
  height: 18px;
  color: #667eea;
  flex-shrink: 0;
}

/* ================================================================
   Stage Flow Stepper
   ================================================================ */
.h5-pd-stepper {
  display: flex;
  align-items: flex-start;
  overflow-x: auto;
  gap: 0;
  padding: 4px 0;
  -webkit-overflow-scrolling: touch;
}

.h5-pd-stepper::-webkit-scrollbar {
  display: none;
}

.h5-pd-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  flex: 1;
  min-width: 64px;
}

.h5-pd-step-node {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  font-size: 12px;
  font-weight: 600;
  position: relative;
  z-index: 2;
  transition: all 0.3s ease;
}

.h5-pd-step--done .h5-pd-step-node {
  background: linear-gradient(135deg, #43e97b, #38d9a9);
  color: #fff;
}

.h5-pd-step--active .h5-pd-step-node {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.25);
}

.h5-pd-step--pending .h5-pd-step-node {
  background: #e8e8f0;
  color: #aaa;
}

.h5-pd-step-check {
  width: 16px;
  height: 16px;
}

.h5-pd-step-num {
  line-height: 1;
}

.h5-pd-step-label {
  margin-top: 8px;
  font-size: 11px;
  color: #999;
  text-align: center;
  white-space: nowrap;
}

.h5-pd-step--done .h5-pd-step-label {
  color: #43e97b;
}

.h5-pd-step--active .h5-pd-step-label {
  color: #667eea;
  font-weight: 600;
}

.h5-pd-step-line {
  position: absolute;
  top: 14px;
  left: calc(50% + 16px);
  right: calc(-50% + 16px);
  height: 2px;
  z-index: 1;
}

.h5-pd-step--done .h5-pd-step-line {
  background: linear-gradient(90deg, #43e97b, #38d9a9);
}

.h5-pd-step--active .h5-pd-step-line {
  background: linear-gradient(90deg, #667eea, #e8e8f0);
}

.h5-pd-step--pending .h5-pd-step-line {
  background: #e8e8f0;
}

/* ================================================================
   Project Info
   ================================================================ */
.h5-pd-info-rows {
  display: flex;
  flex-direction: column;
}

.h5-pd-info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #f0f1f5;
}

.h5-pd-info-row:last-child {
  border-bottom: none;
}

.h5-pd-info-label {
  font-size: 14px;
  color: #999;
}

.h5-pd-info-value {
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.h5-pd-info-value--highlight {
  color: #667eea;
}

.h5-pd-info-value--num {
  color: #f5576c;
  font-weight: 700;
  font-size: 16px;
}

/* ================================================================
   Session Cards
   ================================================================ */
.h5-pd-sessions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.h5-pd-session {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px;
  background: #f8f9fe;
  border-radius: 12px;
  border: 1.5px solid transparent;
  transition: border-color 0.2s, background 0.2s;
}

.h5-pd-session:not(.h5-pd-session--full):active {
  border-color: #667eea;
  background: #f0f2ff;
}

.h5-pd-session--full {
  opacity: 0.55;
}

.h5-pd-session-date {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 52px;
  padding: 8px 6px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.h5-pd-session-day {
  font-size: 22px;
  font-weight: 700;
  color: #667eea;
  line-height: 1;
}

.h5-pd-session-month {
  font-size: 11px;
  color: #999;
  margin-top: 2px;
}

.h5-pd-session-weekday {
  font-size: 10px;
  color: #bbb;
  margin-top: 2px;
}

.h5-pd-session-info {
  flex: 1;
  min-width: 0;
}

.h5-pd-session-time {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.h5-pd-session-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 4px;
}

.h5-pd-session-price {
  font-size: 16px;
  font-weight: 700;
  color: #f5576c;
}

.h5-pd-session-remaining {
  font-size: 12px;
  color: #43e97b;
  font-weight: 500;
}

.h5-pd-session-remaining--low {
  color: #fa709a;
}

.h5-pd-session-btn {
  flex-shrink: 0;
  padding: 8px 20px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
  border: none;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.2s, transform 0.2s;
}

.h5-pd-session-btn:active {
  transform: scale(0.96);
}

.h5-pd-session-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.h5-pd-sessions-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 24px 0;
  color: #ccc;
  font-size: 13px;
}

.h5-pd-sessions-empty svg {
  width: 36px;
  height: 36px;
}

/* ================================================================
   Update Log
   ================================================================ */
.h5-pd-log-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.h5-pd-log-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  font-size: 13px;
  color: #666;
  line-height: 1.6;
}

.h5-pd-log-dot {
  flex-shrink: 0;
  width: 7px;
  height: 7px;
  margin-top: 6px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea, #764ba2);
}

/* ================================================================
   Revenue Sharing
   ================================================================ */
.h5-pd-revenue-text {
  margin: 0;
  font-size: 14px;
  color: #666;
  line-height: 1.8;
  padding: 12px 14px;
  background: linear-gradient(135deg, #f8f9fe, #f0f2ff);
  border-radius: 10px;
  border-left: 3px solid #667eea;
}

/* ================================================================
   Bottom CTA Bar
   ================================================================ */
.h5-pd-bottom-spacer {
  height: 20px;
}

.h5-pd-cta-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 200;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  padding-bottom: max(12px, env(safe-area-inset-bottom));
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(12px);
  border-top: 1px solid rgba(0, 0, 0, 0.06);
}

.h5-pd-cta-price {
  display: flex;
  align-items: baseline;
}

.h5-pd-cta-price-symbol {
  font-size: 14px;
  font-weight: 600;
  color: #f5576c;
}

.h5-pd-cta-price-num {
  font-size: 28px;
  font-weight: 800;
  color: #f5576c;
  line-height: 1;
  margin: 0 2px;
}

.h5-pd-cta-price-unit {
  font-size: 12px;
  color: #999;
}

.h5-pd-cta-btn {
  flex-shrink: 0;
  padding: 14px 40px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
  border: none;
  border-radius: 24px;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.5px;
  cursor: pointer;
  box-shadow: 0 4px 16px rgba(102, 126, 234, 0.35);
  transition: transform 0.2s, box-shadow 0.2s;
}

.h5-pd-cta-btn:active {
  transform: scale(0.97);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.25);
}

/* ---------- Package Modal (centered) ---------- */
.h5-pd-package-mask {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: grid;
  place-items: center;
  padding: 16px;
  background: rgba(15, 12, 30, 0.48);
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
}
.h5-pd-package-card {
  width: 100%;
  max-width: 360px;
  max-height: min(82vh, 560px);
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  background: #fff;
  border-radius: 20px;
  padding: 18px 16px calc(env(safe-area-inset-bottom, 0px) + 16px);
  box-shadow: 0 24px 48px rgba(0, 0, 0, 0.18);
}
.h5-pd-package-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}
.h5-pd-package-title { font-size: 16px; font-weight: 800; color: #1a1a2e; }
.h5-pd-package-close {
  width: 32px; height: 32px; border-radius: 50%; border: 0;
  background: #f3f4f6; color: #6b7280; display: grid; place-items: center; cursor: pointer;
}
.h5-pd-package-close svg { width: 16px; height: 16px; }
.h5-pd-package-empty { text-align: center; padding: 24px 0; color: #9ca3af; font-size: 13px; }
.h5-pd-package-sessions { display: flex; flex-direction: column; gap: 10px; }
.h5-pd-package-session {
  text-align: left;
  width: 100%;
  padding: 12px 14px;
  border-radius: 14px;
  border: 1.5px solid #e8e8f0;
  background: #f8f9fe;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}
.h5-pd-package-session.active { border-color: #667eea; background: #eef0ff; }
.h5-pd-package-session.full { opacity: 0.45; cursor: not-allowed; }
.h5-pd-package-session-date { font-size: 13px; font-weight: 700; color: #333; }
.h5-pd-package-session-time { font-size: 12px; color: #666; margin-top: 2px; }
.h5-pd-package-session-meta { display: flex; align-items: center; gap: 8px; margin-top: 6px; }
.h5-pd-package-price { font-size: 15px; font-weight: 800; color: #f5576c; }
.h5-pd-package-remaining { font-size: 12px; color: #43e97b; }
.h5-pd-package-remaining.low { color: #fa709a; }
.h5-pd-package-qty {
  display: flex; align-items: center; justify-content: space-between;
  margin-top: 16px; padding: 12px 4px 0; border-top: 1px solid #f0f1f5;
}
.h5-pd-package-qty-label { font-size: 14px; font-weight: 600; color: #333; }
.h5-pd-package-stepper { display: flex; align-items: center; gap: 10px; }
.h5-pd-package-step {
  width: 32px; height: 32px; border-radius: 50%; border: 1px solid #e5e7eb;
  background: #fff; font-size: 18px; line-height: 1; display: grid; place-items: center; cursor: pointer;
}
.h5-pd-package-step:disabled { opacity: 0.35; cursor: not-allowed; }
.h5-pd-package-qty-num { min-width: 24px; text-align: center; font-weight: 700; }
.h5-pd-package-total {
  display: flex; align-items: center; justify-content: space-between;
  margin-top: 14px; padding: 12px 14px; border-radius: 12px; background: #f9fafb;
  font-size: 14px; font-weight: 600;
}
.h5-pd-package-total-price { font-size: 18px; font-weight: 800; color: #f5576c; }
.h5-pd-package-confirm {
  width: 100%; margin-top: 14px; padding: 14px; border-radius: 14px; border: 0;
  background: linear-gradient(135deg, #667eea, #764ba2); color: #fff;
  font-size: 15px; font-weight: 700; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 8px;
}
.h5-pd-package-confirm:disabled { opacity: 0.5; cursor: not-allowed; }
.h5-pd-package-spinner {
  width: 16px; height: 16px; border: 2px solid rgba(255,255,255,0.35); border-top-color: #fff;
  border-radius: 50%; animation: h5-pd-spin 0.6s linear infinite;
}
.h5-pd-package-enter-active, .h5-pd-package-leave-active { transition: opacity 0.2s; }
.h5-pd-package-enter-from, .h5-pd-package-leave-to { opacity: 0; }
.h5-pd-package-enter-active .h5-pd-package-card, .h5-pd-package-leave-active .h5-pd-package-card { transition: transform 0.28s cubic-bezier(0.22, 0.75, 0.3, 1), opacity 0.2s; }
.h5-pd-package-enter-from .h5-pd-package-card { transform: scale(0.96) translateY(8px); }
.h5-pd-package-leave-to .h5-pd-package-card { transform: scale(0.96) translateY(8px); }
</style>
