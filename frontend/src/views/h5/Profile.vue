<template>
  <div class="h5-profile">
    <!-- ==================== Page Top (transparent overlay) ==================== -->
    <div class="h5-profile-topbar">
      <button class="h5-profile-topbar-btn" @click="goBack">
        <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="20" stroke-linecap="round" stroke-linejoin="round">
          <path d="M168 48L88 128l80 80" />
        </svg>
      </button>
      <span class="h5-profile-topbar-title">我的</span>
      <button class="h5-profile-topbar-btn" @click="openSettings">
        <svg viewBox="0 0 256 256" fill="currentColor">
          <circle cx="128" cy="56" r="14" />
          <circle cx="128" cy="128" r="14" />
          <circle cx="128" cy="200" r="14" />
        </svg>
      </button>
    </div>

    <!-- ==================== Profile Header Card ==================== -->
    <div class="h5-profile-header">
      <div class="h5-profile-avatar">
        {{ avatarLetter }}
      </div>
      <div class="h5-profile-info">
        <div class="h5-profile-name-row">
          <span class="h5-profile-name">{{ user.nickname || '游客' }}</span>
          <span class="h5-profile-id">ID: YSJ20260818</span>
        </div>
        <div class="h5-profile-badges">
          <span v-if="user.real_name_verified" class="h5-profile-badge h5-profile-badge--verified">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" width="12" height="12">
              <path d="M9 12l2 2 4-4" />
              <circle cx="12" cy="12" r="10" />
            </svg>
            已实名认证
          </span>
          <span v-else class="h5-profile-badge h5-profile-badge--unverified" @click="handleVerify">
            未认证 · 点击认证
          </span>
        </div>
      </div>
      <!-- Stats row -->
      <div class="h5-profile-stats">
        <div class="h5-profile-stat" v-for="stat in stats" :key="stat.label">
          <span class="h5-profile-stat-value">{{ stat.value }}</span>
          <span class="h5-profile-stat-label">{{ stat.label }}</span>
        </div>
      </div>
    </div>

    <!-- ==================== Menu Group 1 ==================== -->
    <div class="h5-profile-menu-group">
      <div class="h5-profile-menu-item" @click="handleVerify">
        <div class="h5-profile-menu-icon h5-profile-menu-icon--cyan">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
            <path d="M9 12l2 2 4-4" />
          </svg>
        </div>
        <span class="h5-profile-menu-label">实名认证</span>
        <span v-if="user.real_name_verified" class="h5-profile-menu-badge h5-profile-menu-badge--cyan">已认证</span>
        <svg v-else class="h5-profile-menu-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 18l6-6-6-6" />
        </svg>
      </div>
      <div class="h5-profile-menu-item" @click="navigate('/h5/my-creations')">
        <div class="h5-profile-menu-icon h5-profile-menu-icon--purple">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 2L2 7l10 5 10-5-10-5z" />
            <path d="M2 17l10 5 10-5" />
            <path d="M2 12l10 5 10-5" />
          </svg>
        </div>
        <span class="h5-profile-menu-label">我的创意</span>
        <svg class="h5-profile-menu-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 18l6-6-6-6" />
        </svg>
      </div>
      <div class="h5-profile-menu-item" @click="navigate('/h5/trips')">
        <div class="h5-profile-menu-icon h5-profile-menu-icon--blue">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="3" width="18" height="18" rx="3" />
            <path d="M3 9h18" />
            <path d="M9 21V9" />
          </svg>
        </div>
        <span class="h5-profile-menu-label">订单管理</span>
        <svg class="h5-profile-menu-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 18l6-6-6-6" />
        </svg>
      </div>
    </div>

    <!-- ==================== Menu Group 2 ==================== -->
    <div class="h5-profile-menu-group">
      <div class="h5-profile-menu-item" @click="navigate('/h5/favorites')">
        <div class="h5-profile-menu-icon h5-profile-menu-icon--pink">
          <svg viewBox="0 0 24 24" fill="currentColor" stroke="none">
            <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" />
          </svg>
        </div>
        <span class="h5-profile-menu-label">收藏管理</span>
        <svg class="h5-profile-menu-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 18l6-6-6-6" />
        </svg>
      </div>
      <div class="h5-profile-menu-item" @click="navigate('/h5/support-records')">
        <div class="h5-profile-menu-icon h5-profile-menu-icon--green">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
            <path d="M22 4L12 14.01l-3-3" />
          </svg>
        </div>
        <span class="h5-profile-menu-label">支持记录</span>
        <svg class="h5-profile-menu-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 18l6-6-6-6" />
        </svg>
      </div>
      <div class="h5-profile-menu-item" @click="navigate('/h5/benefits')">
        <div class="h5-profile-menu-icon h5-profile-menu-icon--orange">
          <svg viewBox="0 0 24 24" fill="currentColor" stroke="none">
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
          </svg>
        </div>
        <span class="h5-profile-menu-label">我的权益</span>
        <span class="h5-profile-menu-badge h5-profile-menu-badge--orange">3项可用</span>
        <svg class="h5-profile-menu-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M9 18l6-6-6-6" />
        </svg>
      </div>
    </div>

    <!-- ==================== Menu Group 3 ==================== -->
    <div class="h5-profile-menu-group">
      <div class="h5-profile-menu-item h5-profile-menu-item--danger" @click="handleLogout">
        <div class="h5-profile-menu-icon h5-profile-menu-icon--red">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
            <polyline points="16 17 21 12 16 7" />
            <line x1="21" y1="12" x2="9" y2="12" />
          </svg>
        </div>
        <span class="h5-profile-menu-label h5-profile-menu-label--red">退出登录</span>
      </div>
    </div>

    <!-- ==================== Compliance Footer ==================== -->
    <div class="h5-profile-footer">
      <a href="/agreement" target="_blank">《用户协议》</a>
      <span class="h5-profile-footer-dot">·</span>
      <a href="/privacy" target="_blank">《隐私政策》</a>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { authApi } from '@/api'
import { useAuthStore } from '@/stores/auth'
import type { UserInfo } from '@/types'

/* ------------------------------------------------------------------ */
/*  Injected helpers from H5Layout                                     */
/* ------------------------------------------------------------------ */

const openModal = inject<(name: string) => void>('openModal', () => {})
const showToast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))

/* ------------------------------------------------------------------ */
/*  Router & Auth                                                      */
/* ------------------------------------------------------------------ */

const router = useRouter()
const auth = useAuthStore()

function goBack() {
  router.back()
}

function navigate(path: string) {
  router.push(path)
}

function openSettings() {
  showToast('设置功能开发中')
}

/* ------------------------------------------------------------------ */
/*  User Data                                                          */
/* ------------------------------------------------------------------ */

const mockUser: UserInfo = {
  id: 1,
  nickname: '叶水金',
  phone: '138****8888',
  real_name_verified: true,
  avatar_url: null,
  real_name: null,
  id_card_no_masked: null,
  status: 1,
  roles: [],
  created_at: null,
}

const user = ref<UserInfo>(mockUser)

const avatarLetter = computed(() => {
  const name = user.value.nickname || '游'
  return name.charAt(0)
})

/* ------------------------------------------------------------------ */
/*  Stats                                                              */
/* ------------------------------------------------------------------ */

const stats = ref([
  { label: '我的创意', value: 12 },
  { label: '收藏', value: 28 },
  { label: '支持记录', value: 5 },
  { label: '权益', value: 3 },
])

/* ------------------------------------------------------------------ */
/*  Actions                                                            */
/* ------------------------------------------------------------------ */

function handleVerify() {
  openModal('verify')
}

function handleLogout() {
  auth.logout()
  showToast('已退出登录')
}

/* ------------------------------------------------------------------ */
/*  Fetch user data on mount                                           */
/* ------------------------------------------------------------------ */

onMounted(async () => {
  try {
    const data = await authApi.me()
    if (data) {
      user.value = data
    }
  } catch {
    // Fall back to mock user
    user.value = mockUser
  }
})
</script>

<style scoped>
/* ================================================================ */
/*  Profile Page                                                    */
/* ================================================================ */

.h5-profile {
  position: fixed;
  inset: 0;
  z-index: 80;
  background: #0e0b1e;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 32px;
}
.h5-profile::-webkit-scrollbar { display: none; }

/* ---- Top Bar ---- */
.h5-profile-topbar {
  position: sticky;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 48px 16px 12px;
  background: transparent;
}

.h5-profile-topbar-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  display: grid;
  place-items: center;
  cursor: pointer;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

.h5-profile-topbar-btn svg {
  width: 18px;
  height: 18px;
}

.h5-profile-topbar-title {
  color: #fff;
  font-size: 17px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

/* ---- Header Card ---- */
.h5-profile-header {
  margin: 0 16px;
  padding: 28px 20px 20px;
  border-radius: 20px;
  background: linear-gradient(135deg, #6c3fe0 0%, #8b5cf6 40%, #a78bfa 100%);
  position: relative;
  overflow: hidden;
}

.h5-profile-header::before {
  content: '';
  position: absolute;
  top: -40px;
  right: -40px;
  width: 140px;
  height: 140px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
}

.h5-profile-header::after {
  content: '';
  position: absolute;
  bottom: -30px;
  left: -20px;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.06);
}

/* Avatar */
.h5-profile-avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.95);
  color: #6c3fe0;
  font-size: 28px;
  font-weight: 700;
  display: grid;
  place-items: center;
  margin-bottom: 14px;
  position: relative;
  z-index: 1;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

/* Info */
.h5-profile-info {
  position: relative;
  z-index: 1;
}

.h5-profile-name-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.h5-profile-name {
  color: #fff;
  font-size: 22px;
  font-weight: 700;
}

.h5-profile-id {
  color: rgba(255, 255, 255, 0.65);
  font-size: 12px;
  font-weight: 400;
}

.h5-profile-badges {
  display: flex;
  gap: 8px;
}

.h5-profile-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 10px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 500;
}

.h5-profile-badge--verified {
  background: rgba(16, 185, 129, 0.25);
  color: #6ee7b7;
  border: 1px solid rgba(16, 185, 129, 0.35);
}

.h5-profile-badge--unverified {
  background: rgba(251, 191, 36, 0.2);
  color: #fcd34d;
  border: 1px solid rgba(251, 191, 36, 0.3);
  cursor: pointer;
}

/* Stats Row */
.h5-profile-stats {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.15);
  position: relative;
  z-index: 1;
}

.h5-profile-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  flex: 1;
}

.h5-profile-stat-value {
  color: #fff;
  font-size: 20px;
  font-weight: 700;
}

.h5-profile-stat-label {
  color: rgba(255, 255, 255, 0.7);
  font-size: 11px;
}

/* ---- Menu Groups ---- */
.h5-profile-menu-group {
  margin: 16px 16px 0;
  background: #1a1730;
  border-radius: 16px;
  overflow: hidden;
}

.h5-profile-menu-item {
  display: flex;
  align-items: center;
  padding: 16px 18px;
  cursor: pointer;
  transition: background 0.15s;
  position: relative;
}

.h5-profile-menu-item:active {
  background: rgba(255, 255, 255, 0.04);
}

.h5-profile-menu-item + .h5-profile-menu-item {
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}

/* Menu Icon */
.h5-profile-menu-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  margin-right: 14px;
  flex-shrink: 0;
}

.h5-profile-menu-icon svg {
  width: 20px;
  height: 20px;
}

.h5-profile-menu-icon--cyan {
  background: rgba(6, 182, 212, 0.18);
  color: #22d3ee;
}

.h5-profile-menu-icon--purple {
  background: rgba(139, 92, 246, 0.18);
  color: #a78bfa;
}

.h5-profile-menu-icon--blue {
  background: rgba(59, 130, 246, 0.18);
  color: #60a5fa;
}

.h5-profile-menu-icon--pink {
  background: rgba(236, 72, 153, 0.18);
  color: #f472b6;
}

.h5-profile-menu-icon--green {
  background: rgba(16, 185, 129, 0.18);
  color: #34d399;
}

.h5-profile-menu-icon--orange {
  background: rgba(245, 158, 11, 0.18);
  color: #fbbf24;
}

.h5-profile-menu-icon--red {
  background: rgba(239, 68, 68, 0.18);
  color: #f87171;
}

/* Menu Label */
.h5-profile-menu-label {
  color: #e2e0ea;
  font-size: 15px;
  font-weight: 500;
  flex: 1;
}

.h5-profile-menu-label--red {
  color: #f87171;
}

/* Menu Badge */
.h5-profile-menu-badge {
  padding: 2px 8px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 500;
  margin-right: 6px;
}

.h5-profile-menu-badge--cyan {
  background: rgba(6, 182, 212, 0.2);
  color: #22d3ee;
}

.h5-profile-menu-badge--orange {
  background: rgba(245, 158, 11, 0.2);
  color: #fbbf24;
}

/* Menu Arrow */
.h5-profile-menu-arrow {
  width: 16px;
  height: 16px;
  color: rgba(255, 255, 255, 0.25);
  flex-shrink: 0;
}

/* ---- Footer ---- */
.h5-profile-footer {
  text-align: center;
  margin-top: 32px;
  padding: 16px;
}

.h5-profile-footer a {
  color: rgba(255, 255, 255, 0.3);
  font-size: 12px;
  text-decoration: none;
}

.h5-profile-footer a:active {
  color: rgba(255, 255, 255, 0.5);
}

.h5-profile-footer-dot {
  color: rgba(255, 255, 255, 0.2);
  margin: 0 6px;
  font-size: 12px;
}
</style>
