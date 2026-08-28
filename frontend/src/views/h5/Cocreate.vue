<template>
  <div class="h5-cocreate">
    <!-- Page Top Bar -->
    <div class="h5-co-topbar">
      <button class="h5-co-back" @click="router.back()">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M15 18l-6-6 6-6" />
        </svg>
      </button>
      <span class="h5-co-topbar-title">共创广场</span>
      <div class="h5-co-topbar-spacer"></div>
    </div>

    <!-- Header Gradient Banner -->
    <div class="h5-co-banner">
      <div class="h5-co-banner-bg">
        <div class="h5-co-banner-circle h5-co-banner-circle-1"></div>
        <div class="h5-co-banner-circle h5-co-banner-circle-2"></div>
        <div class="h5-co-banner-circle h5-co-banner-circle-3"></div>
      </div>
      <div class="h5-co-banner-content">
        <div class="h5-co-banner-emoji">✨</div>
        <h2 class="h5-co-banner-title">有想法，一起玩</h2>
        <p class="h5-co-banner-subtitle">说出你的旅行心愿，让景区和创作者来实现</p>
        <button class="h5-co-banner-btn" @click="openWantPlay">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:18px;height:18px">
            <path d="M12 5v14M5 12h14" />
          </svg>
          发布我想玩
        </button>
      </div>
    </div>

    <!-- Stats Row -->
    <div class="h5-co-stats">
      <div class="h5-co-stat-item">
        <span class="h5-co-stat-num">{{ creations.length }}</span>
        <span class="h5-co-stat-label">心愿</span>
      </div>
      <div class="h5-co-stat-divider"></div>
      <div class="h5-co-stat-item">
        <span class="h5-co-stat-num">{{ totalSupports }}</span>
        <span class="h5-co-stat-label">支持</span>
      </div>
      <div class="h5-co-stat-divider"></div>
      <div class="h5-co-stat-item">
        <span class="h5-co-stat-num">{{ activeCreators }}</span>
        <span class="h5-co-stat-label">参与者</span>
      </div>
    </div>

    <!-- Tab Filters -->
    <div class="h5-co-tabs">
      <button
        v-for="tab in filterTabs"
        :key="tab.key"
        :class="['h5-co-tab', { active: activeFilter === tab.key }]"
        @click="activeFilter = tab.key"
      >
        {{ tab.label }}
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="h5-co-loading">
      <div class="h5-co-loading-spinner"></div>
      <span>加载中...</span>
    </div>

    <!-- Empty State -->
    <div v-else-if="filteredList.length === 0" class="h5-co-empty">
      <div class="h5-co-empty-icon">🎈</div>
      <p class="h5-co-empty-text">暂无相关心愿</p>
      <p class="h5-co-empty-sub">成为第一个发起人吧！</p>
    </div>

    <!-- Want Cards List -->
    <div v-else class="h5-co-list">
      <div
        v-for="item in filteredList"
        :key="item.id"
        class="h5-co-card"
        @click="viewCreation(item)"
      >
        <!-- Card Header: Avatar + Author -->
        <div class="h5-co-card-header">
          <div class="h5-co-card-avatar">
            <img v-if="item.author?.avatar_url" :src="item.author.avatar_url" alt="" />
            <span v-else>{{ (item.author?.nickname || '游').charAt(0) }}</span>
          </div>
          <div class="h5-co-card-author-info">
            <span class="h5-co-card-author-name">{{ item.author?.nickname || '匿名用户' }}</span>
            <span class="h5-co-card-time">{{ item.created_at }}</span>
          </div>
        </div>

        <!-- Card Title -->
        <div class="h5-co-card-title">{{ item.title }}</div>

        <!-- Card Content -->
        <div class="h5-co-card-content">{{ item.content }}</div>

        <!-- Tags -->
        <div v-if="item.tags?.length" class="h5-co-card-tags">
          <span
            v-for="(tag, idx) in item.tags"
            :key="idx"
            class="h5-co-card-tag"
          >{{ tag }}</span>
        </div>

        <!-- Card Footer: Support + Comment -->
        <div class="h5-co-card-footer">
          <button
            :class="['h5-co-card-action', { supported: item.is_supported }]"
            @click.stop="toggleSupport(item)"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:18px;height:18px">
              <path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3H14z" />
              <path d="M7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3" />
            </svg>
            <span>{{ item.is_supported ? '已支持' : '支持' }}</span>
            <span class="h5-co-card-action-count">{{ item.support_count }}</span>
          </button>
          <button class="h5-co-card-action" @click.stop="viewCreation(item)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="width:18px;height:18px">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
            </svg>
            <span>评论</span>
            <span class="h5-co-card-action-count">{{ item.comment_count }}</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Bottom spacer for tab bar -->
    <div class="h5-co-bottom-spacer"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { creationApi } from '@/api'

const router = useRouter()
const toast = inject<(msg: string) => void>('toast', (msg: string) => { console.log(msg) })
const openModal = inject<(name: string) => void>('openModal', () => {})

/* ------------------------------------------------------------------ */
/*  Types                                                              */
/* ------------------------------------------------------------------ */

interface CreationItem {
  id: number
  author?: {
    id: number
    nickname: string
    avatar_url: string | null
  }
  title: string
  content: string
  support_count: number
  comment_count: number
  is_supported: boolean
  created_at: string
  tags: string[]
}

/* ------------------------------------------------------------------ */
/*  Mock Data                                                          */
/* ------------------------------------------------------------------ */

const mockCreations: CreationItem[] = [
  {
    id: 1,
    author: { id: 2, nickname: '苏晚晴', avatar_url: null },
    title: '我想玩 · 洱海骑行日落之旅',
    content: '希望能沿着洱海骑行，在才村码头看日落，最好有摄影师跟拍，一路记录风景和笑容～',
    support_count: 86,
    comment_count: 12,
    is_supported: true,
    created_at: '3小时前',
    tags: ['大理洱海', '户外骑行', '4-6人', '¥150内', '半天', '周末']
  },
  {
    id: 2,
    author: { id: 5, nickname: '林小鹿', avatar_url: null },
    title: '我想玩 · 丽江纳西东巴文手作体验',
    content: '想亲手用传统工艺抄写东巴文字，做一张属于自己的东巴纸画带回家，最好能听老师讲讲背后的故事。',
    support_count: 64,
    comment_count: 8,
    is_supported: false,
    created_at: '5小时前',
    tags: ['丽江古城', '文化体验', '2-4人', '¥80内', '2小时', '随时']
  },
  {
    id: 3,
    author: { id: 8, nickname: '旅行喵', avatar_url: null },
    title: '我想玩 · 西双版纳雨林徒步夜观',
    content: '雨林里白天太热了，想参加一次夜观活动，听说能看到萤火虫和各种夜行动物！要有当地向导带队。',
    support_count: 103,
    comment_count: 19,
    is_supported: true,
    created_at: '1天前',
    tags: ['西双版纳', '雨林探险', '2-8人', '¥200内', '3小时', '雨季']
  },
  {
    id: 4,
    author: { id: 12, nickname: '背包客阿杰', avatar_url: null },
    title: '我想玩 · 香格里拉藏装旅拍',
    content: '一直想穿一次藏族服饰，在普达措或松赞林寺前拍一组写真，最好是清晨光线好的时候。',
    support_count: 71,
    comment_count: 14,
    is_supported: false,
    created_at: '2天前',
    tags: ['香格里拉', '旅拍写真', '1-2人', '¥300内', '半天', '不限']
  },
  {
    id: 5,
    author: { id: 15, nickname: '吃货小分队', avatar_url: null },
    title: '我想玩 · 大理古城美食探店夜游',
    content: '带我们去古城里那些本地人才知道的小店！烧烤、饵丝、鲜花饼都要尝，最好能边吃边逛边听故事。',
    support_count: 128,
    comment_count: 22,
    is_supported: false,
    created_at: '3天前',
    tags: ['大理古城', '美食探店', '4-8人', '¥100内', '3小时', '晚上']
  }
]

/* ------------------------------------------------------------------ */
/*  State                                                              */
/* ------------------------------------------------------------------ */

const loading = ref(true)
const creations = ref<CreationItem[]>([])
const activeFilter = ref('all')

const filterTabs = [
  { key: 'all', label: '全部' },
  { key: 'supported', label: '我支持的' },
  { key: 'hot', label: '最热门' },
  { key: 'new', label: '最新' }
]

/* ------------------------------------------------------------------ */
/*  Computed                                                           */
/* ------------------------------------------------------------------ */

const filteredList = computed(() => {
  let list = creations.value
  if (activeFilter.value === 'supported') {
    list = list.filter(c => c.is_supported)
  } else if (activeFilter.value === 'hot') {
    list = [...list].sort((a, b) => b.support_count - a.support_count)
  } else if (activeFilter.value === 'new') {
    list = [...list].sort((a, b) => b.id - a.id)
  }
  return list
})

const totalSupports = computed(() =>
  creations.value.reduce((sum, c) => sum + c.support_count, 0)
)

const activeCreators = computed(() => {
  const ids = new Set(creations.value.map(c => c.author?.id).filter(Boolean))
  return ids.size
})

/* ------------------------------------------------------------------ */
/*  Methods                                                            */
/* ------------------------------------------------------------------ */

function openWantPlay() {
  openModal('wantplay')
}

function viewCreation(item: CreationItem) {
  router.push(`/h5/creation/${item.id}`)
}

async function toggleSupport(item: CreationItem) {
  // 乐观更新
  const wasSupported = item.is_supported
  item.is_supported = !wasSupported
  item.support_count += wasSupported ? -1 : 1

  try {
    await creationApi.support(item.id, 1)
    toast(wasSupported ? '已取消支持' : '感谢支持 ❤️')
  } catch {
    // 回滚乐观更新
    item.is_supported = wasSupported
    item.support_count += wasSupported ? 1 : -1
    toast('操作失败，请重试')
  }
}

/* ------------------------------------------------------------------ */
/*  Lifecycle                                                          */
/* ------------------------------------------------------------------ */

onMounted(async () => {
  try {
    const res = await creationApi.list({ page: 1, page_size: 20 })
    if (res?.items?.length) {
      // Map API response to our local shape if needed
      creations.value = res.items.map((c: any) => ({
        id: c.id,
        author: c.author || { id: c.user_id, nickname: c.author_name || '匿名用户', avatar_url: null },
        title: c.title,
        content: c.content,
        support_count: c.support_count || 0,
        comment_count: c.comment_count || 0,
        is_supported: c.is_supported || false,
        created_at: c.created_at || '刚刚',
        tags: c.tags || []
      }))
    } else {
      creations.value = mockCreations
    }
  } catch {
    // Fallback to mock data
    creations.value = mockCreations
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
/* ============================================================ */
/*  Page Container                                               */
/* ============================================================ */
.h5-cocreate {
  position: fixed;
  inset: 0;
  z-index: 80;
  background: #f4f5f7;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 80px;
}
.h5-cocreate::-webkit-scrollbar { display: none; }

/* ============================================================ */
/*  Top Bar                                                      */
/* ============================================================ */
.h5-co-topbar {
  display: flex;
  align-items: center;
  padding: 10px 12px;
  background: #fff;
  position: sticky;
  top: 0;
  z-index: 20;
  border-bottom: 1px solid #f0f0f0;
}

.h5-co-back {
  width: 36px;
  height: 36px;
  border: none;
  background: none;
  cursor: pointer;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #333;
  transition: background 0.2s;
}

.h5-co-back:active {
  background: #f0f0f0;
}

.h5-co-back svg {
  width: 22px;
  height: 22px;
}

.h5-co-topbar-title {
  flex: 1;
  text-align: center;
  font-size: 17px;
  font-weight: 600;
  color: #222;
}

.h5-co-topbar-spacer {
  width: 36px;
}

/* ============================================================ */
/*  Header Banner                                                */
/* ============================================================ */
.h5-co-banner {
  margin: 12px 14px 0;
  border-radius: 16px;
  overflow: hidden;
  position: relative;
  padding: 28px 20px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  color: #fff;
}

.h5-co-banner-bg {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
}

.h5-co-banner-circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
}

.h5-co-banner-circle-1 {
  width: 200px;
  height: 200px;
  top: -60px;
  right: -40px;
}

.h5-co-banner-circle-2 {
  width: 120px;
  height: 120px;
  bottom: -30px;
  left: -20px;
}

.h5-co-banner-circle-3 {
  width: 80px;
  height: 80px;
  top: 20px;
  left: 40%;
  background: rgba(255, 255, 255, 0.05);
}

.h5-co-banner-content {
  position: relative;
  z-index: 1;
  text-align: center;
}

.h5-co-banner-emoji {
  font-size: 36px;
  margin-bottom: 8px;
}

.h5-co-banner-title {
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 6px;
}

.h5-co-banner-subtitle {
  font-size: 13px;
  opacity: 0.85;
  margin: 0 0 18px;
  line-height: 1.5;
}

.h5-co-banner-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 28px;
  border: none;
  border-radius: 24px;
  background: #fff;
  color: #764ba2;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.15s, box-shadow 0.2s;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.h5-co-banner-btn:active {
  transform: scale(0.96);
}

/* ============================================================ */
/*  Stats Row                                                    */
/* ============================================================ */
.h5-co-stats {
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 12px 14px 0;
  padding: 14px 0;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.h5-co-stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  gap: 2px;
}

.h5-co-stat-num {
  font-size: 20px;
  font-weight: 700;
  color: #333;
}

.h5-co-stat-label {
  font-size: 12px;
  color: #999;
}

.h5-co-stat-divider {
  width: 1px;
  height: 28px;
  background: #eee;
}

/* ============================================================ */
/*  Tab Filters                                                  */
/* ============================================================ */
.h5-co-tabs {
  display: flex;
  gap: 8px;
  padding: 14px 14px 0;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.h5-co-tabs::-webkit-scrollbar {
  display: none;
}

.h5-co-tab {
  flex-shrink: 0;
  padding: 7px 18px;
  border: none;
  border-radius: 20px;
  background: #fff;
  color: #666;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.h5-co-tab:active {
  transform: scale(0.95);
}

.h5-co-tab.active {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
  box-shadow: 0 3px 12px rgba(102, 126, 234, 0.35);
}

/* ============================================================ */
/*  Loading & Empty States                                       */
/* ============================================================ */
.h5-co-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 0;
  gap: 12px;
  color: #999;
  font-size: 14px;
}

.h5-co-loading-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid #eee;
  border-top-color: #764ba2;
  border-radius: 50%;
  animation: h5-co-spin 0.8s linear infinite;
}

@keyframes h5-co-spin {
  to { transform: rotate(360deg); }
}

.h5-co-empty {
  text-align: center;
  padding: 60px 20px;
}

.h5-co-empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.h5-co-empty-text {
  font-size: 16px;
  font-weight: 500;
  color: #666;
  margin: 0 0 4px;
}

.h5-co-empty-sub {
  font-size: 13px;
  color: #aaa;
  margin: 0;
}

/* ============================================================ */
/*  Want Cards List                                              */
/* ============================================================ */
.h5-co-list {
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.h5-co-card {
  background: #fff;
  border-radius: 14px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  transition: transform 0.15s;
}

.h5-co-card:active {
  transform: scale(0.99);
}

/* Card Header */
.h5-co-card-header {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.h5-co-card-avatar {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: linear-gradient(135deg, #a18cd1, #fbc2eb);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  overflow: hidden;
}

.h5-co-card-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.h5-co-card-avatar span {
  color: #fff;
  font-size: 15px;
  font-weight: 600;
}

.h5-co-card-author-info {
  margin-left: 10px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.h5-co-card-author-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.h5-co-card-time {
  font-size: 12px;
  color: #bbb;
}

/* Card Title */
.h5-co-card-title {
  font-size: 16px;
  font-weight: 600;
  color: #222;
  margin-bottom: 6px;
  line-height: 1.4;
}

/* Card Content */
.h5-co-card-content {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
  margin-bottom: 10px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Tags */
.h5-co-card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}

.h5-co-card-tag {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 12px;
  background: #f4f0ff;
  color: #764ba2;
  font-size: 11px;
  font-weight: 500;
  white-space: nowrap;
}

/* Card Footer */
.h5-co-card-footer {
  display: flex;
  gap: 16px;
  padding-top: 10px;
  border-top: 1px solid #f5f5f5;
}

.h5-co-card-action {
  display: flex;
  align-items: center;
  gap: 5px;
  border: none;
  background: none;
  cursor: pointer;
  font-size: 13px;
  color: #999;
  padding: 4px 8px;
  border-radius: 8px;
  transition: all 0.2s;
}

.h5-co-card-action:active {
  background: #f5f5f5;
}

.h5-co-card-action.supported {
  color: #ff6b6b;
}

.h5-co-card-action.supported svg {
  fill: #ff6b6b;
  stroke: #ff6b6b;
}

.h5-co-card-action-count {
  font-weight: 600;
}

/* ============================================================ */
/*  Bottom Spacer                                                */
/* ============================================================ */
.h5-co-bottom-spacer {
  height: 20px;
}
</style>
