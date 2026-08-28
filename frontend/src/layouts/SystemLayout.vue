<script setup lang="ts">
/** 系统管理后台（桌面式）：桌面背景 + 功能图标，点击图标进入功能页（PC端背景） */
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import AdminWorkbench from '@/views/AdminWorkbench.vue'
import DeskIcon from '@/components/DeskIcon.vue'
import { useAuthStore } from '@/stores/auth'
import desktopBg from '@/assets/bg/desktop.png'

const router = useRouter()
const auth = useAuthStore()
const view = ref<'desktop' | 'app'>('desktop')
const activeTab = ref('dashboard')

const MENU: { key: string; label: string; desc: string; paths: string[] }[] = [
  { key: 'dashboard', label: '数据看板', desc: '平台经营总览', paths: ['M4 20V10M10 20V4M16 20v-7M21 20H3'] },
  { key: 'audits', label: '内容审核', desc: '认证/创意/方案/评价', paths: ['M12 3l7 3v5c0 5-3.5 8-7 10-3.5-2-7-5-7-10V6l7-3z', 'M9 12l2 2 4-4'] },
  { key: 'users', label: '用户管理', desc: '用户与主体分类', paths: ['M16 21v-2a4 4 0 00-4-4H6a4 4 0 00-4 4v2', 'M9 7a4 4 0 100-8 4 4 0 000 8z', 'M22 21v-2a4 4 0 00-3-3.87', 'M16 3.13a4 4 0 010 7.75'] },
  { key: 'orders', label: '交易管理', desc: '订单/退款/售后', paths: ['M2 5h20v14H2z', 'M2 10h20'] },
  { key: 'projects', label: '项目管理', desc: '立项/准入/阶段', paths: ['M22 19a2 2 0 01-2 2H4a2 2 0 01-2-2V5a2 2 0 012-2h5l2 3h9a2 2 0 012 2z'] },
  { key: 'settlements', label: '财务结算', desc: '结算单/分账', paths: ['M12 2v20', 'M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6'] },
  { key: 'contracts', label: '合同与授权', desc: '签署/履约/存证', paths: ['M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z', 'M14 2v6h6', 'M16 13H8', 'M16 17H8', 'M10 9H8'] },
  { key: 'evidence', label: '存证与日志', desc: '关键操作存证', paths: ['M7 11V7a5 5 0 0110 0v4', 'M3 11h18v11H3z'] },
  { key: 'notify', label: '系统通知', desc: '站内消息下发', paths: ['M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9', 'M13.73 21a2 2 0 01-3.46 0'] },
  { key: 'content', label: '内容管理', desc: '首页Banner/图片配置', paths: ['M8 3H5a2 2 0 00-2 2v3', 'M21 8V5a2 2 0 00-2-2h-3', 'M3 16v3a2 2 0 002 2h3', 'M16 21h3a2 2 0 002-2v-3', 'M8 12h8', 'M12 8v8'] },
  { key: 'community-posts', label: '社区管理', desc: '帖子/内容管理', paths: ['M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z'] },
  { key: 'social', label: '社交管理', desc: '好友/私信关系', paths: ['M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2', 'M9 11a4 4 0 100-8 4 4 0 000 8z', 'M23 21v-2a4 4 0 00-3-3.87', 'M16 3.13a4 4 0 010 7.75'] },
  { key: 'admin-creations', label: '想法管理', desc: '共创想法管理', paths: ['M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5'] },
  { key: 'settings', label: '系统设置', desc: '角色/平台信息', paths: ['M12 9a3 3 0 100 6 3 3 0 000-6z', 'M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z'] },
]

const currentTitle = computed(() => MENU.find((m) => m.key === activeTab.value)?.label ?? '系统后台')

function openApp(key: string) {
  activeTab.value = key
  view.value = 'app'
}

function backDesktop() {
  view.value = 'desktop'
}

function doLogout() {
  auth.logout()
  router.push({ name: 'pc-login' })
}

onMounted(async () => {
  if (auth.isLoggedIn) {
    try { await auth.fetchMe() } catch { /* 忽略 */ }
  }
})
</script>

<template>
  <!-- 桌面 -->
  <div v-if="view === 'desktop'" class="sys-desktop" :style="{ backgroundImage: `url(${desktopBg})` }">
    <div class="sys-desktop__icons">
      <button
        v-for="m in MENU"
        :key="m.key"
        class="sys-icon"
        @click="openApp(m.key)"
        @dblclick="openApp(m.key)"
      >
        <span class="sys-icon__img"><DeskIcon :paths="m.paths" :size="28" /></span>
        <span class="sys-icon__label">{{ m.label }}</span>
        <span class="sys-icon__desc">{{ m.desc }}</span>
      </button>
    </div>

    <!-- 桌面底部任务栏 -->
    <footer class="sys-taskbar">
      <span class="sys-taskbar__brand">游愿 · 系统管理后台</span>
      <span class="sys-taskbar__spacer"></span>
      <template v-if="auth.isLoggedIn">
        <span class="sys-taskbar__user">{{ auth.user?.nickname }}（{{ auth.user?.phone }}）</span>
        <button class="sys-taskbar__logout" @click="doLogout">退出登录</button>
      </template>
    </footer>
  </div>

  <!-- 功能页 -->
  <div v-else class="sys-app">
    <header class="sys-app__top">
      <button class="glass-btn sys-app__desk" @click="backDesktop">🏠 返回桌面</button>
      <h1 class="sys-app__title">{{ currentTitle }}</h1>
      <span class="sys-app__crumb">系统后台 / {{ currentTitle }}</span>
    </header>
    <main class="sys-app__content">
      <AdminWorkbench :active-tab="activeTab" @tab-change="activeTab = $event" />
    </main>
  </div>
</template>

<style scoped>
.sys-desktop {
  min-height: 100vh;
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  display: flex;
  flex-direction: column;
  position: relative;
}
/* 桌面毛玻璃遮罩（轻度模糊，保留背景氛围） */
.sys-desktop::before {
  content: '';
  position: fixed;
  inset: 0;
  z-index: 0;
  background: rgba(255, 255, 255, 0.16);
  backdrop-filter: blur(4px) saturate(1.1);
  -webkit-backdrop-filter: blur(4px) saturate(1.1);
}

/* 桌面图标区 */
.sys-desktop__icons {
  position: relative;
  z-index: 1;
  flex: 1;
  padding: 48px 40px;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 24px;
  align-content: start;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}
.sys-icon {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 16px 8px;
  border: none;
  background: transparent;
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--dur-fast) var(--ease-fluent);
}
.sys-icon:hover { transform: translateY(-3px); }
.sys-icon:active { transform: scale(0.94); }
.sys-icon__img {
  width: 64px;
  height: 64px;
  display: grid;
  place-content: center;
  border-radius: 20px;
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.75), rgba(255, 255, 255, 0.35));
  border: 1px solid rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: #1f6f9e;
  box-shadow: 0 8px 20px -8px rgba(0, 30, 60, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.7);
  transition: all var(--dur-fast) var(--ease-fluent);
}
.sys-icon:hover .sys-icon__img {
  background: linear-gradient(135deg, rgb(16, 137, 211) 0%, rgb(18, 177, 209) 100%);
  color: #fff;
  transform: scale(1.06);
  box-shadow: rgba(133, 189, 215, 0.7) 0 12px 22px -8px;
}
.sys-icon__label {
  font-size: var(--text-sm);
  font-weight: 700;
  color: #fff;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.75);
}
.sys-icon__desc {
  font-size: var(--text-xs);
  color: rgba(255, 255, 255, 0.85);
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.7);
  white-space: nowrap;
}

/* 桌面任务栏 */
.sys-taskbar {
  position: relative;
  z-index: 1;
  height: 52px;
  display: flex;
  align-items: center;
  gap: var(--space-4);
  padding: 0 var(--space-6);
  background: rgba(20, 30, 45, 0.72);
  backdrop-filter: blur(18px) saturate(1.4);
  -webkit-backdrop-filter: blur(18px) saturate(1.4);
  border-top: 1px solid rgba(255, 255, 255, 0.18);
  color: #fff;
}
.sys-taskbar__brand { font-weight: 700; font-size: var(--text-sm); }
.sys-taskbar__spacer { flex: 1; }
.sys-taskbar__user { font-size: var(--text-sm); opacity: 0.9; }
.sys-taskbar__logout {
  padding: 7px 16px;
  border-radius: var(--radius-pill);
  border: 1px solid rgba(255, 255, 255, 0.35);
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  font-size: var(--text-sm);
  cursor: pointer;
}
.sys-taskbar__logout:hover { background: rgba(255, 255, 255, 0.25); }

/* 功能页：扁平浅灰底 */
.sys-app {
  min-height: 100vh;
  background: #f5f5f5;
  position: relative;
}
.sys-app__top { position: relative; z-index: 2; }
.sys-app__content { position: relative; z-index: 1; padding: var(--space-6); }
.sys-app__top {
  position: sticky;
  top: 0;
  height: 64px;
  display: flex;
  align-items: center;
  gap: var(--space-4);
  padding: 0 var(--space-6);
  background: #ffffff;
  border-bottom: 1px solid #e1dfdd;
}
.sys-app__desk { padding: 8px 16px; font-size: var(--text-sm); }
.sys-app__title { font-size: var(--text-lg); font-weight: 700; }
.sys-app__crumb { margin-left: auto; font-size: var(--text-xs); color: var(--color-text-disabled); }
</style>
