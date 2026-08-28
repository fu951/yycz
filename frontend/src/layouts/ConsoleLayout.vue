<script setup lang="ts">
/** 用户工作台（桌面式）：桌面背景 + 角色功能图标，点击进入工作台（PC端背景） */
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import DeskIcon from '@/components/DeskIcon.vue'
import desktopBg from '@/assets/bg/desktop.png'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const ICONS: Record<string, { label: string; paths: string[]; path: string; desc: string }> = {
  scenic: { label: '景区端', paths: ['M8 3l4 8 5-5 5 15H2L8 3z'], path: '/console/scenic', desc: '资源 · 需求 · 方案 · 场次' },
  creator: { label: '创作者端', paths: ['M12 19l7-7 3 3-7 7-3-3z', 'M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z', 'M11 11a2 2 0 100-4 2 2 0 000 4z'], path: '/console/creator', desc: '机会 · 投稿 · 结算' },
  operator: { label: '运营方端', paths: ['M2 6h20v12H2z', 'M10 9l5 3-5 3V9z'], path: '/console/operator', desc: '承接 · 核销 · 结算' },
}

const icons = computed(() => {
  const list: { label: string; paths: string[]; path: string; desc: string }[] = []
  for (const r of auth.roles) {
    if (ICONS[r]) list.push(ICONS[r])
  }
  return list
})

const currentTitle = computed(() => {
  const m = Object.values(ICONS).find((x) => x.path === route.path)
  return m?.label ?? '用户工作台'
})

const isDesktop = computed(() => route.path === '/console')

function doLogout() {
  auth.logout()
  router.push({ name: 'pc-login' })
}

onMounted(async () => {
  if (auth.isLoggedIn) {
    try { await auth.fetchMe() } catch { auth.logout(); router.push({ name: 'pc-login' }) }
  }
})
</script>

<template>
  <!-- 桌面（工作台选择） -->
  <div v-if="isDesktop" class="con-desktop" :style="{ backgroundImage: `url(${desktopBg})` }">
    <div class="con-desktop__icons">
      <button v-for="m in icons" :key="m.path" class="con-icon" @click="router.push(m.path)" @dblclick="router.push(m.path)">
        <span class="con-icon__img"><DeskIcon :paths="m.paths" :size="28" /></span>
        <span class="con-icon__label">{{ m.label }}</span>
        <span class="con-icon__desc">{{ m.desc }}</span>
      </button>
    </div>
    <p v-if="!icons.length" class="con-desktop__none">当前账号暂无工作台权限</p>

    <footer class="con-taskbar">
      <span class="con-taskbar__brand">游愿 · 用户工作台</span>
      <span class="con-taskbar__spacer"></span>
      <template v-if="auth.isLoggedIn">
        <span class="con-taskbar__user">{{ auth.user?.nickname }}（{{ auth.user?.phone }}）</span>
        <button class="con-taskbar__logout" @click="doLogout">退出登录</button>
      </template>
    </footer>
  </div>

  <!-- 工作台页面 -->
  <div v-else class="con-app">
    <header class="con-app__top">
      <button class="glass-btn con-app__desk" @click="router.push('/console')">🏠 返回桌面</button>
      <h1 class="con-app__title">{{ currentTitle }}</h1>
      <span class="con-app__crumb">用户工作台 / {{ currentTitle }}</span>
    </header>
    <main class="con-app__content">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.con-desktop {
  min-height: 100vh;
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  display: flex;
  flex-direction: column;
  position: relative;
}
/* 桌面毛玻璃遮罩（轻度） */
.con-desktop::before {
  content: '';
  position: fixed;
  inset: 0;
  z-index: 0;
  background: rgba(255, 255, 255, 0.16);
  backdrop-filter: blur(4px) saturate(1.1);
  -webkit-backdrop-filter: blur(4px) saturate(1.1);
}
.con-desktop__icons {
  position: relative;
  z-index: 1;
  flex: 1;
  padding: 48px 40px;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 24px;
  align-content: start;
  max-width: 900px;
  margin: 0 auto;
  width: 100%;
}
.con-icon {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 18px 10px;
  border: none;
  background: transparent;
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--dur-fast) var(--ease-fluent);
}
.con-icon:hover { transform: translateY(-3px); }
.con-icon:active { transform: scale(0.94); }
.con-icon__img {
  width: 68px;
  height: 68px;
  display: grid;
  place-content: center;
  border-radius: 22px;
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.75), rgba(255, 255, 255, 0.35));
  border: 1px solid rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: #1f6f9e;
  box-shadow: 0 8px 20px -8px rgba(0, 30, 60, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.7);
  transition: all var(--dur-fast) var(--ease-fluent);
}
.con-icon:hover .con-icon__img {
  background: linear-gradient(135deg, rgb(16, 137, 211) 0%, rgb(18, 177, 209) 100%);
  color: #fff;
  transform: scale(1.06);
  box-shadow: rgba(133, 189, 215, 0.7) 0 12px 22px -8px;
}
.con-icon__label { font-size: var(--text-sm); font-weight: 700; color: #fff; text-shadow: 0 1px 4px rgba(0, 0, 0, 0.75); }
.con-icon__desc { font-size: var(--text-xs); color: rgba(255, 255, 255, 0.85); text-shadow: 0 1px 3px rgba(0, 0, 0, 0.7); }
.con-desktop__none {
  position: relative; z-index: 1;
  text-align: center; color: #fff; font-size: var(--text-md); text-shadow: 0 1px 4px rgba(0,0,0,.7);
}

.con-taskbar {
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
.con-taskbar__brand { font-weight: 700; font-size: var(--text-sm); }
.con-taskbar__spacer { flex: 1; }
.con-taskbar__user { font-size: var(--text-sm); opacity: 0.9; }
.con-taskbar__logout {
  padding: 7px 16px; border-radius: var(--radius-pill);
  border: 1px solid rgba(255, 255, 255, 0.35);
  background: rgba(255, 255, 255, 0.12); color: #fff;
  font-size: var(--text-sm); cursor: pointer;
}
.con-taskbar__logout:hover { background: rgba(255, 255, 255, 0.25); }

.con-app { min-height: 100vh; background: #f5f5f5; position: relative; }
.con-app__top {
  position: sticky; top: 0; z-index: 2;
  height: 64px; display: flex; align-items: center; gap: var(--space-4);
  padding: 0 var(--space-6);
  background: #ffffff;
  border-bottom: 1px solid #e1dfdd;
}
.con-app__desk { padding: 8px 16px; font-size: var(--text-sm); }
.con-app__title { font-size: var(--text-lg); font-weight: 700; }
.con-app__crumb { margin-left: auto; font-size: var(--text-xs); color: var(--color-text-disabled); }
.con-app__content { position: relative; z-index: 1; padding: var(--space-6); }
</style>
