<template>
  <div class="h5-app-center">
    <!-- Search bar -->
    <div class="h5-search-bar">
      <svg class="h5-search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="11" cy="11" r="7" />
        <path d="M21 21l-4.35-4.35" />
      </svg>
      <input
        v-model="searchQuery"
        type="text"
        class="h5-search-input"
        placeholder="搜索功能、景区、玩法"
      />
    </div>

    <!-- App grid -->
    <div class="h5-app-grid">
      <div
        v-for="app in apps"
        :key="app.id"
        class="h5-app-item"
        @click="handleAppClick(app)"
      >
        <div class="h5-app-icon">
          <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="12" stroke-linecap="round" stroke-linejoin="round">
            <g v-html="app.svgPath"></g>
          </svg>
        </div>
        <span class="h5-app-label">{{ app.label }}</span>
      </div>
    </div>

    <!-- Recent section -->
    <div class="h5-recent-section">
      <h3 class="h5-recent-title">最近使用</h3>
      <div class="h5-recent-list">
        <div
          v-for="item in recentItems"
          :key="item.id"
          class="h5-recent-card"
          @click="handleRecentClick(item)"
        >
          <div class="h5-recent-card-cover" :style="{ backgroundColor: item.bgColor }">
            <svg class="h5-recent-card-icon" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
              <g v-html="item.svgPath"></g>
            </svg>
          </div>
          <div class="h5-recent-card-info">
            <span class="h5-recent-card-name">{{ item.name }}</span>
            <span class="h5-recent-card-type">{{ item.type }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, inject } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const openModal = inject<(name: string) => void>('openModal')
const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))

const searchQuery = ref('')

interface AppItem {
  id: string
  label: string
  svgPath: string
  route?: string
  action?: string
}

interface RecentItem {
  id: string
  name: string
  type: string
  route: string
  bgColor: string
  svgPath: string
}

const apps = ref<AppItem[]>([
  {
    id: 'discover',
    label: '发现',
    svgPath: '<circle cx="128" cy="128" r="96"/><path d="M96 96l32-16 16 32-32 16z"/><path d="M160 160l-32 16-16-32 32-16z"/>',
    route: '/h5/discover'
  },
  {
    id: 'cocreate',
    label: '共创广场',
    svgPath: '<path d="M128 32l28 60 64 8-48 44 14 64-58-32-58 32 14-64-48-44 64-8z"/>',
    route: '/h5/cocreate'
  },
  {
    id: 'trips',
    label: '我的行程',
    svgPath: '<rect x="40" y="56" width="176" height="144" rx="12"/><path d="M40 96h176M88 32v24M168 32v24"/>',
    route: '/h5/trips'
  },
  {
    id: 'messages',
    label: '消息中心',
    svgPath: '<path d="M56 64h144a8 8 0 0 1 8 8v88a8 8 0 0 1-8 8H96l-40 32V72a8 8 0 0 1 8-8z"/>',
    route: '/h5/messages'
  },
  {
    id: 'favorites',
    label: '我的收藏',
    svgPath: '<path d="M208 88c0 48-80 96-80 96S48 136 48 88a40 40 0 0 1 80-8 40 40 0 0 1 80 8z"/>',
    route: '/h5/favorites'
  },
  {
    id: 'benefits',
    label: '我的权益',
    svgPath: '<path d="M128 32l28 60 64 8-48 44 14 64-58-32-58 32 14-64-48-44 64-8z"/>',
    route: '/h5/benefits'
  },
  {
    id: 'verify',
    label: '实名认证',
    svgPath: '<path d="M128 32l80 32v56c0 48-32 80-80 104-48-24-80-56-80-104V64z"/><path d="M96 128l24 24 48-48"/>',
    action: 'verify'
  },
  {
    id: 'profile',
    label: '我的',
    svgPath: '<circle cx="128" cy="96" r="40"/><path d="M56 208c0-36 32-64 72-64s72 28 72 64"/>',
    route: '/h5/profile'
  }
])

const recentItems = ref<RecentItem[]>([
  {
    id: 'project-1',
    name: '纳西东巴文体验工坊',
    type: '文化体验项目',
    route: '/h5/project/1',
    bgColor: '#4A90D9',
    svgPath: '<path d="M4 6h16M4 12h16M4 18h10"/>'
  },
  {
    id: 'scenic-1',
    name: '石林风景区',
    type: '景区',
    route: '/h5/scenic/1',
    bgColor: '#5CB85C',
    svgPath: '<path d="M3 20l5-12 4 8 4-16 5 20"/>'
  }
])

function handleAppClick(app: AppItem) {
  if (app.action === 'verify') {
    openModal?.('verify')
  } else if (app.route) {
    router.push(app.route)
  }
}

function handleRecentClick(item: RecentItem) {
  router.push(item.route)
}
</script>

<style scoped>
.h5-app-center {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;
  padding: 110px 16px calc(64px + env(safe-area-inset-bottom, 0px) + 16px);
  background-color: var(--h5-bg, #F6F4FC);
}
.h5-app-center::-webkit-scrollbar { display: none; }

/* Search bar */
.h5-search-bar {
  display: flex;
  align-items: center;
  background-color: #ffffff;
  border-radius: 24px;
  padding: 12px 16px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.h5-search-icon {
  width: 20px;
  height: 20px;
  color: #999999;
  flex-shrink: 0;
  margin-right: 12px;
}

.h5-search-input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 14px;
  color: #333333;
  background: transparent;
}

.h5-search-input::placeholder {
  color: #cccccc;
}

/* App grid */
.h5-app-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px 8px;
  background-color: #ffffff;
  border-radius: 12px;
  padding: 20px 12px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.h5-app-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.h5-app-item:active {
  transform: scale(0.95);
}

.h5-app-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: box-shadow 0.2s ease;
}

.h5-app-icon svg {
  width: 28px;
  height: 28px;
  color: #ffffff;
}

.h5-app-item:nth-child(1) .h5-app-icon { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.h5-app-item:nth-child(2) .h5-app-icon { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
.h5-app-item:nth-child(3) .h5-app-icon { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
.h5-app-item:nth-child(4) .h5-app-icon { background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }
.h5-app-item:nth-child(5) .h5-app-icon { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }
.h5-app-item:nth-child(6) .h5-app-icon { background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%); }
.h5-app-item:nth-child(7) .h5-app-icon { background: linear-gradient(135deg, #fccb90 0%, #d57eeb 100%); }
.h5-app-item:nth-child(8) .h5-app-icon { background: linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%); }

.h5-app-label {
  font-size: 12px;
  color: #333333;
  text-align: center;
  line-height: 1.2;
}

/* Recent section */
.h5-recent-section {
  background-color: #ffffff;
  border-radius: 12px;
  padding: 20px 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.h5-recent-title {
  font-size: 16px;
  font-weight: 600;
  color: #333333;
  margin: 0 0 16px 0;
}

.h5-recent-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.h5-recent-card {
  display: flex;
  align-items: center;
  padding: 12px;
  background-color: #f8f9fa;
  border-radius: 12px;
  cursor: pointer;
  transition: background-color 0.2s ease, transform 0.2s ease;
}

.h5-recent-card:active {
  transform: scale(0.98);
  background-color: #f0f1f2;
}

.h5-recent-card-cover {
  width: 56px;
  height: 56px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.h5-recent-card-icon {
  width: 28px;
  height: 28px;
}

.h5-recent-card-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-left: 12px;
  flex: 1;
  min-width: 0;
}

.h5-recent-card-name {
  font-size: 14px;
  font-weight: 500;
  color: #333333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.h5-recent-card-type {
  font-size: 12px;
  color: #999999;
}
</style>
