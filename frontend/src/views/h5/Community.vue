<script setup lang="ts">
/**
 * 社区动态 Feed (H5 Tab 1)
 * ──────────────────────────
 * Banner → 排序 → 话题 chips → 帖子列表（无限滚动）
 */
import { ref, onMounted, onUnmounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { communityApi } from '@/api'
import type { CommunityPost } from '@/types'
import { postImage } from '@/utils/images'

/* ---------- inject ---------- */
const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))
const router = useRouter()

/* ---------- mock data (fallback) ---------- */
const mockPosts: CommunityPost[] = [
  {
    id: 1,
    user_id: 1,
    author: { id: 1, nickname: '林小野', avatar_url: null },
    title: '翠湖公园的红嘴鸥又回来了！最佳观赏时间攻略',
    content: '每年冬天红嘴鸥都会从西伯利亚飞来翠湖，今年来得特别早。早上九点到十一点是最佳投喂时间，带上面包片去海鸥桥，随手一拍就是大片。',
    category: '游记攻略',
    image_url: postImage(1),
    like_count: 328,
    comment_count: 56,
    is_pinned: true,
    is_liked: true,
    is_mine: false,
    created_at: '2小时前 · 昆明',
  },
  {
    id: 2,
    user_id: 2,
    author: { id: 2, nickname: '美食探险家', avatar_url: null },
    title: '昆明老街隐藏的过桥米线老店，排队2小时值不值？',
    content: '在南屏街转角处发现一家30年老店，汤底是用鸡油封的，端上来滚烫冒烟，把鹌鹑蛋和里脊肉一片片放下去，那个鲜香……只能说排队也认了！',
    category: '美食探店',
    image_url: postImage(2),
    like_count: 215,
    comment_count: 43,
    is_pinned: false,
    is_liked: false,
    is_mine: false,
    created_at: '5小时前 · 昆明',
  },
  {
    id: 3,
    user_id: 3,
    author: { id: 3, nickname: '摄影阿飞', avatar_url: null },
    title: '用手机拍出云南梯田的绝美光影，这3个技巧太实用了',
    content: '元阳梯田最佳拍摄时间是日出前后半小时，打开HDR，用0.6x超广角低角度取景，水面反光会把天空颜色完美映出来，朋友圈直接炸了。',
    category: '摄影分享',
    image_url: postImage(3),
    like_count: 189,
    comment_count: 31,
    is_pinned: false,
    is_liked: false,
    is_mine: false,
    created_at: '昨天 · 红河',
  },
  {
    id: 4,
    user_id: 4,
    author: { id: 4, nickname: '亲子旅行家', avatar_url: null },
    title: '带娃去大理洱海骑行，这5个亲子打卡点太治愈了',
    content: '沿着洱海生态廊道骑行，从才村到喜洲段最适合亲子游，沿途有湿地公园、稻田和咖啡馆，租一辆亲子自行车，慢慢骑慢慢看。',
    category: '亲子游',
    image_url: postImage(4),
    like_count: 142,
    comment_count: 28,
    is_pinned: false,
    is_liked: false,
    is_mine: false,
    created_at: '2天前 · 大理',
  },
  {
    id: 5,
    user_id: 5,
    author: { id: 5, nickname: '非遗手艺人', avatar_url: null },
    title: '在建水古城体验紫陶制作，千年技艺触手可及',
    content: '建水紫陶是中国四大名陶之一，在碗窑村的工作坊亲手拉坯、刻坯、填泥，看着一团泥巴变成茶壶，那种成就感无法言表。',
    category: '非遗体验',
    image_url: postImage(5),
    like_count: 98,
    comment_count: 15,
    is_pinned: false,
    is_liked: false,
    is_mine: false,
    created_at: '3天前 · 红河',
  },
  {
    id: 6,
    user_id: 6,
    author: { id: 6, nickname: '徒步大王', avatar_url: null },
    title: '虎跳峡高路徒步两日攻略，新手也能走完！',
    content: '虎跳峡高路被评为中国十大经典徒步路线之一，从桥头出发到中虎跳，两天一夜，住宿中途客栈，沿途金沙江就在脚下，震撼到词穷。',
    category: '户外徒步',
    image_url: postImage(6),
    like_count: 267,
    comment_count: 41,
    is_pinned: false,
    is_liked: false,
    is_mine: false,
    created_at: '4天前 · 丽江',
  },
]

/* ---------- banner carousel ---------- */
interface BannerItem { tag: string; title: string; sub: string; gradient: string }
const banners = ref<BannerItem[]>([
  { tag: '官方活动', title: '云南非遗剪艺共创季', sub: '上传你的剪纸作品，赢取非遗大师亲授名额', gradient: 'linear-gradient(135deg, #7C3AED 0%, #A78BFA 50%, #EC4899 100%)' },
  { tag: '热门推荐', title: '洱海骑行节 · 追风之旅', sub: '跟着海风环洱海，看最美日落与海鸥', gradient: 'linear-gradient(135deg, #06B6D4 0%, #3B82F6 50%, #7C3AED 100%)' },
  { tag: '限时体验', title: '古城非遗夜游开放', sub: '夜游大理古城，沉浸式扎染与东巴纸工坊', gradient: 'linear-gradient(135deg, #F59E0B 0%, #EC4899 50%, #8B5CF6 100%)' },
])
const currentBanner = ref(0)
let bannerTimer: ReturnType<typeof setInterval> | null = null
let touchStartX = 0
function goToBanner(i: number) { currentBanner.value = i }
function nextBanner() { currentBanner.value = (currentBanner.value + 1) % banners.value.length }
function startBannerTimer() {
  stopBannerTimer()
  if (banners.value.length <= 1) return
  bannerTimer = setInterval(nextBanner, 3000)
}
function stopBannerTimer() { if (bannerTimer) { clearInterval(bannerTimer); bannerTimer = null } }
function onBannerTouchStart(e: TouchEvent) { touchStartX = e.touches[0].clientX; stopBannerTimer() }
function onBannerTouchEnd(e: TouchEvent) {
  const dx = e.changedTouches[0].clientX - touchStartX
  if (Math.abs(dx) > 40) {
    if (dx < 0) nextBanner()
    else currentBanner.value = (currentBanner.value - 1 + banners.value.length) % banners.value.length
  }
  startBannerTimer()
}

/* ---------- state ---------- */
const sort = ref<'hot' | 'new'>('hot')
const topics = ['全部', '旅行攻略', '美食探店', '摄影分享', '亲子游', '非遗体验', '户外徒步'] as const
type Topic = (typeof topics)[number]
const activeTopic = ref<Topic>('全部')
const posts = ref<CommunityPost[]>([])
const loading = ref(false)
const loadingMore = ref(false)
const page = ref(1)
const pageSize = 10
const hasMore = ref(true)
const scrollEl = ref<HTMLElement | null>(null)

/* ---------- category map ---------- */
const categoryMap: Record<Topic, string | undefined> = {
  '全部': undefined,
  '旅行攻略': '游记攻略',
  '美食探店': '美食探店',
  '摄影分享': '摄影分享',
  '亲子游': '亲子游',
  '非遗体验': '非遗体验',
  '户外徒步': '户外徒步',
}

/* ---------- data fetch ---------- */
async function fetchPosts(reset = false) {
  if (reset) {
    page.value = 1
    hasMore.value = true
    posts.value = []
  }
  if (loading.value || loadingMore.value) return
  const isFirst = page.value === 1
  isFirst ? (loading.value = true) : (loadingMore.value = true)

  try {
    const res = await communityApi.list({
      category: categoryMap[activeTopic.value],
      sort: sort.value,
      page: page.value,
      page_size: pageSize,
    })
    if (reset || page.value === 1) {
      posts.value = res.items
    } else {
      posts.value = [...posts.value, ...res.items]
    }
    hasMore.value = res.items.length >= pageSize
    page.value++
  } catch {
    // fallback to mock data on first page only
    if (page.value === 1) {
      let filtered = [...mockPosts]
      if (categoryMap[activeTopic.value]) {
        filtered = filtered.filter((p) => p.category === categoryMap[activeTopic.value])
      }
      posts.value = filtered
    }
    hasMore.value = false
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

/* ---------- infinite scroll ---------- */
function onScroll() {
  const el = scrollEl.value
  if (!el || loading.value || loadingMore.value || !hasMore.value) return
  // 当滚动到距离底部 100px 以内时加载更多
  if (el.scrollTop + el.clientHeight >= el.scrollHeight - 100) {
    fetchPosts()
  }
}

/* ---------- handlers ---------- */
function onSortChange(s: 'hot' | 'new') {
  sort.value = s
  fetchPosts(true)
}

function onTopicChange(t: Topic) {
  activeTopic.value = t
  fetchPosts(true)
}

async function onLike(post: CommunityPost) {
  // optimistic update
  const prevLiked = post.is_liked
  const prevCount = post.like_count
  post.is_liked = !post.is_liked
  post.like_count += post.is_liked ? 1 : -1

  try {
    const res = await communityApi.toggleLike(post.id)
    post.is_liked = res.liked
    post.like_count = res.like_count
  } catch {
    // revert on failure
    post.is_liked = prevLiked
    post.like_count = prevCount
    toast('操作失败，请重试')
  }
}

function onShare(post: CommunityPost) {
  const url = `${window.location.origin}/h5/post/${post.id}`
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url).then(
      () => toast('链接已复制到剪贴板 📋'),
      () => toast('复制失败，请手动复制'),
    )
  } else {
    // fallback
    const input = document.createElement('input')
    input.value = url
    document.body.appendChild(input)
    input.select()
    try {
      document.execCommand('copy')
      toast('链接已复制到剪贴板 📋')
    } catch {
      toast('复制失败')
    }
    document.body.removeChild(input)
  }
}

function onComment(post: CommunityPost) {
  // 导航到帖子详情页（评论在详情页中）
  router.push(`/h5/post/${post.id}`)
}

function onPostTap(post: CommunityPost) {
  router.push(`/h5/post/${post.id}`)
}

/* ---------- avatar color cycling ---------- */
function avatarClass(idx: number) {
  return `h5-avatar a${(idx % 4) + 1}`
}
function avatarInitial(name: string) {
  return name?.charAt(0) || '?'
}

/* ---------- lifecycle ---------- */
onMounted(() => {
  fetchPosts(true)
  // 找到滚动容器（.h5-community 自身）
  scrollEl.value = document.querySelector('.h5-community')
  scrollEl.value?.addEventListener('scroll', onScroll, { passive: true })
  startBannerTimer()
})

onUnmounted(() => {
  scrollEl.value?.removeEventListener('scroll', onScroll)
  stopBannerTimer()
})
</script>

<template>
  <div class="h5-community">
    <!-- Banner Carousel -->
    <div
      class="h5-banner-carousel"
      @touchstart.passive="onBannerTouchStart"
      @touchend="onBannerTouchEnd"
      @mouseenter="stopBannerTimer"
      @mouseleave="startBannerTimer"
    >
      <div class="bn-track" :style="{ transform: `translateX(-${currentBanner * 100}%)` }">
        <div
          v-for="(b, i) in banners"
          :key="i"
          class="h5-banner"
          :style="{ background: b.gradient }"
        >
          <div class="bn-content">
            <span class="bn-tag">{{ b.tag }}</span>
            <div class="bn-title">{{ b.title }}</div>
            <div class="bn-sub">{{ b.sub }}</div>
          </div>
        </div>
      </div>
      <div class="dots">
        <span
          v-for="(_, i) in banners"
          :key="i"
          :class="{ active: i === currentBanner }"
          @click="goToBanner(i)"
        ></span>
      </div>
    </div>

    <!-- Sort Bar -->
    <div class="h5-sort-bar">
      <div class="seg">
        <button :class="{ active: sort === 'hot' }" @click="onSortChange('hot')">热门</button>
        <button :class="{ active: sort === 'new' }" @click="onSortChange('new')">最新</button>
      </div>
    </div>

    <!-- Topic Chips -->
    <div class="h5-topics">
      <span
        v-for="t in topics"
        :key="t"
        class="chip"
        :class="{ active: activeTopic === t }"
        @click="onTopicChange(t)"
      >{{ t }}</span>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="h5-loading-text">
      <div class="h5-loading-spinner"></div>
      <span>加载中…</span>
    </div>

    <!-- Post List -->
    <div
      v-for="(post, idx) in posts"
      :key="post.id"
      class="h5-post"
      @click="onPostTap(post)"
    >
      <!-- Header -->
      <div class="post-hd">
        <div :class="avatarClass(idx)">{{ avatarInitial(post.author.nickname) }}</div>
        <div class="meta">
          <div class="name">{{ post.author.nickname }}</div>
          <div class="time">{{ post.created_at }}</div>
        </div>
        <span v-if="post.category" class="topic-tag">{{ post.category }}</span>
      </div>

      <!-- Title -->
      <div class="post-title">{{ post.title }}</div>

      <!-- Body -->
      <div class="post-body">{{ post.content }}</div>

      <!-- Image -->
      <div v-if="post.image_url" class="post-img-wrap">
        <img :src="post.image_url" class="post-img" alt="" />
      </div>
      <div v-else class="post-img">📸 图片</div>

      <!-- Actions -->
      <div class="post-actions" @click.stop>
        <button class="act" :class="{ liked: post.is_liked }" @click="onLike(post)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78z"/>
          </svg>
          {{ post.like_count }}
        </button>
        <button class="act" @click="onComment(post)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          {{ post.comment_count }}
        </button>
        <button class="act" @click="onShare(post)">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>
            <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>
          </svg>
          分享
        </button>
      </div>
    </div>

    <!-- Load More Indicator -->
    <div v-if="loadingMore" class="h5-loading-more">
      <div class="h5-loading-spinner"></div>
      <span>加载更多…</span>
    </div>

    <!-- No More -->
    <div v-if="!loading && !loadingMore && posts.length > 0 && !hasMore" class="h5-no-more">
      — 没有更多了 —
    </div>

    <!-- Empty state -->
    <div v-if="!loading && posts.length === 0" class="h5-empty-text">
      <div class="h5-empty-icon">✍️</div>
      <div>暂无帖子，快来发布第一条吧</div>
    </div>
  </div>
</template>

<style scoped>
/* Banner carousel */
.h5-banner-carousel {
  position: relative;
  overflow: hidden;
  border-radius: var(--h5-r);
  margin-bottom: 14px;
}
.h5-banner-carousel .bn-track {
  display: flex;
  transition: transform 0.4s cubic-bezier(0.32, 0.72, 0, 1);
  will-change: transform;
}
.h5-banner-carousel .h5-banner {
  flex: 0 0 100%;
  min-width: 100%;
  margin-bottom: 0;
  height: 130px;
  border-radius: 0;
}
.h5-banner-carousel .dots {
  position: absolute;
  bottom: 10px;
  right: 14px;
  display: flex;
  gap: 5px;
  z-index: 1;
}
.h5-banner-carousel .dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.55);
  transition: all 0.3s;
  cursor: pointer;
}
.h5-banner-carousel .dots span.active {
  background: #fff;
  width: 16px;
  border-radius: 3px;
}

/* --- All scoped styles use h5-* classes from h5.css --- */

.h5-community {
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
.h5-community::-webkit-scrollbar { display: none; }

/* Loading text */
.h5-loading-text {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 32px 0;
  font-size: 13px;
  color: var(--h5-dim);
}

/* Loading spinner */
.h5-loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid var(--h5-line);
  border-top-color: var(--h5-key);
  border-radius: 50%;
  animation: h5-spin 0.7s linear infinite;
}

@keyframes h5-spin {
  to { transform: rotate(360deg); }
}

/* Load More */
.h5-loading-more {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 20px 0;
  font-size: 13px;
  color: var(--h5-dim);
}

/* No More */
.h5-no-more {
  text-align: center;
  padding: 16px 0 8px;
  font-size: 12px;
  color: var(--h5-dim);
}

/* Empty */
.h5-empty-text {
  text-align: center;
  padding: 48px 0;
  font-size: 14px;
  color: var(--h5-dim);
  line-height: 1.8;
}

.h5-empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

/* Post image with actual URL */
.post-img-wrap {
  margin-bottom: 10px;
  border-radius: var(--h5-r-sm);
  overflow: hidden;
}

.post-img-wrap .post-img {
  width: 100%;
  height: auto;
  max-height: 200px;
  object-fit: cover;
}
</style>
