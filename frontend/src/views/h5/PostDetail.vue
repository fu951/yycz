<script setup lang="ts">
/**
 * 帖子详情页 + 评论 (H5)
 * ──────────────────────────
 * 顶部导航 → 帖子内容 → 评论列表 → 底部评论输入栏
 */
import { ref, onMounted, inject, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { communityApi } from '@/api'
import type { CommunityPost, CommunityComment } from '@/types'
import { postImage } from '@/utils/images'

/* ---------- inject ---------- */
const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))
const router = useRouter()
const route = useRoute()

/* ---------- route param ---------- */
const postId = Number(route.params.id) || 1

/* ---------- mock data (fallback) ---------- */
const mockPost: CommunityPost = {
  id: 1,
  user_id: 1,
  author: { id: 1, nickname: '林小野', avatar_url: null },
  title: '翠湖公园的红嘴鸥又回来了！最佳观赏时间攻略',
  content:
    '每年冬天红嘴鸥都会从西伯利亚飞来翠湖，今年来得特别早。早上九点到十一点是最佳投喂时间，带上面包片去海鸥桥，随手一拍就是大片。\n\n建议路线：从南门进入，沿着湖边步道走到海鸥桥，这段路有最佳投喂点。记得带点面包和鸥粮，红嘴鸥会直接飞到你手上来接食，超级治愈！',
  category: '游记攻略',
  image_url: postImage(1),
  like_count: 328,
  comment_count: 56,
  is_pinned: true,
  is_liked: true,
  is_mine: false,
  created_at: '2小时前 · 昆明',
}

const mockComments: CommunityComment[] = [
  {
    id: 1, post_id: 1, user_id: 2, author: { id: 2, nickname: '美食探险家', avatar_url: null },
    parent_id: null, content: '去年也去了！红嘴鸥真的好可爱，面包举起来它们就飞过来了～', like_count: 12, is_mine: false, created_at: '1小时前',
  },
  {
    id: 2, post_id: 1, user_id: 3, author: { id: 3, nickname: '摄影阿飞', avatar_url: null },
    parent_id: null, content: '请问用什么镜头拍比较好？想带微单去试试。', like_count: 5, is_mine: false, created_at: '45分钟前',
  },
  {
    id: 3, post_id: 1, user_id: 1, author: { id: 1, nickname: '林小野', avatar_url: null },
    parent_id: 2, content: '建议70-200mm长焦，拍特写特别出片。手机的话2倍变焦也够用。', like_count: 8, is_mine: false, created_at: '30分钟前',
  },
  {
    id: 4, post_id: 1, user_id: 4, author: { id: 4, nickname: '亲子旅行家', avatar_url: null },
    parent_id: null, content: '带小朋友去安全吗？会不会被啄到？', like_count: 3, is_mine: false, created_at: '20分钟前',
  },
  {
    id: 5, post_id: 1, user_id: 5, author: { id: 5, nickname: '昆明本地人', avatar_url: null },
    parent_id: null, content: '本地人补充：翠湖北路那家小锅米线吃完再去喂海鸥，一整天安排得明明白白！', like_count: 22, is_mine: false, created_at: '10分钟前',
  },
]

/* ---------- state ---------- */
const post = ref<CommunityPost>(mockPost)
const comments = ref<CommunityComment[]>([])
const loading = ref(true)
const commentText = ref('')
const sending = ref(false)
const commentsLoading = ref(false)
const commentListEl = ref<HTMLElement | null>(null)

/* ---------- avatar helpers ---------- */
function avatarClass(idx: number) {
  return `h5-pd-avatar h5-pd-a${(idx % 4) + 1}`
}
function avatarInitial(name: string) {
  return name?.charAt(0) || '?'
}
function authorAvatar(comment: CommunityComment, globalIdx: number) {
  return comment.author?.nickname?.charAt(0) || avatarInitial('')
}

/* ---------- data fetch ---------- */
async function fetchPost() {
  loading.value = true
  try {
    const data = await communityApi.detail(postId)
    post.value = data
  } catch {
    post.value = { ...mockPost, id: postId }
  } finally {
    loading.value = false
  }
}

async function fetchComments() {
  commentsLoading.value = true
  try {
    const data = await communityApi.comments(postId)
    comments.value = data
  } catch {
    comments.value = [...mockComments]
  } finally {
    commentsLoading.value = false
  }
}

/* ---------- actions ---------- */
function goBack() {
  router.back()
}

async function onLike() {
  const p = post.value
  const prevLiked = p.is_liked
  const prevCount = p.like_count
  p.is_liked = !p.is_liked
  p.like_count += p.is_liked ? 1 : -1

  try {
    const res = await communityApi.toggleLike(p.id)
    p.is_liked = res.liked
    p.like_count = res.like_count
  } catch {
    p.is_liked = prevLiked
    p.like_count = prevCount
    toast('操作失败，请重试')
  }
}

function onShare() {
  const url = `${window.location.origin}/h5/post/${post.value.id}`
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url).then(
      () => toast('链接已复制到剪贴板 📋'),
      () => toast('复制失败，请手动复制'),
    )
  } else {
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

async function sendComment() {
  const text = commentText.value.trim()
  if (!text) {
    toast('请输入评论内容')
    return
  }
  if (sending.value) return
  sending.value = true

  try {
    const res: any = await communityApi.addComment(postId, text)
    toast('评论发布成功 ✨')
    commentText.value = ''
    // 使用服务端返回的评论数，避免并发漂移
    if (res?.comment_count != null) {
      post.value.comment_count = res.comment_count
    } else {
      post.value.comment_count++
    }
    // 刷新评论列表
    await fetchComments()
    // 滚动到底部
    await nextTick()
    commentListEl.value?.scrollTo({ top: commentListEl.value.scrollHeight, behavior: 'smooth' })
  } catch {
    toast('评论发布失败，请重试')
  } finally {
    sending.value = false
  }
}

/* ---------- lifecycle ---------- */
onMounted(() => {
  fetchPost()
  fetchComments()
})
</script>

<template>
  <div class="h5-page h5-page--active">
    <!-- ========== Top Bar ========== -->
    <div class="h5-pd-topbar">
      <button class="h5-pd-back" @click="goBack" aria-label="返回">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <path d="M15 18l-6-6 6-6" />
        </svg>
      </button>
      <span class="h5-pd-topbar-title">帖子详情</span>
      <div class="h5-pd-topbar-spacer" />
    </div>

    <!-- ========== Loading ========== -->
    <div v-if="loading" class="h5-pd-loading">
      <div class="h5-pd-loading-spinner" />
      <span>加载中…</span>
    </div>

    <template v-else>
      <!-- ========== Post Content ========== -->
      <div class="h5-pd-post">
        <!-- Author Header -->
        <div class="h5-pd-post-hd">
          <div class="h5-pd-avatar h5-pd-a1">{{ avatarInitial(post.author.nickname) }}</div>
          <div class="h5-pd-post-meta">
            <div class="h5-pd-post-author">{{ post.author.nickname }}</div>
            <div class="h5-pd-post-time">{{ post.created_at }}</div>
          </div>
          <span v-if="post.category" class="h5-pd-topic-tag">{{ post.category }}</span>
        </div>

        <!-- Title -->
        <h1 class="h5-pd-post-title">{{ post.title }}</h1>

        <!-- Body Text -->
        <div class="h5-pd-post-body">{{ post.content }}</div>

        <!-- Image Placeholder -->
        <div v-if="post.image_url" class="h5-pd-post-img-wrap">
          <img :src="post.image_url" class="h5-pd-post-img" alt="" />
        </div>
        <div v-else class="h5-pd-post-img-placeholder">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
            <circle cx="8.5" cy="8.5" r="1.5" />
            <polyline points="21 15 16 10 5 21" />
          </svg>
          <span>📸 图片区域</span>
        </div>

        <!-- Action Bar -->
        <div class="h5-pd-post-actions">
          <button class="h5-pd-action" :class="{ 'h5-pd-action--active': post.is_liked }" @click="onLike">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78z"/>
            </svg>
            <span>{{ post.like_count }}</span>
          </button>
          <button class="h5-pd-action">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
            </svg>
            <span>{{ post.comment_count }}</span>
          </button>
          <button class="h5-pd-action" @click="onShare">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>
              <line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/>
            </svg>
            <span>分享</span>
          </button>
        </div>
      </div>

      <!-- ========== Divider ========== -->
      <div class="h5-pd-divider" />

      <!-- ========== Comments Section ========== -->
      <div class="h5-pd-comments">
        <div class="h5-pd-comments-header">
          <span class="h5-pd-comments-title">评论 {{ comments.length }}条</span>
        </div>

        <!-- Comments Loading -->
        <div v-if="commentsLoading" class="h5-pd-comments-loading">
          <div class="h5-pd-loading-spinner" />
          <span>加载评论…</span>
        </div>

        <!-- Comment List -->
        <div v-else-if="comments.length > 0" ref="commentListEl" class="h5-pd-comment-list">
          <div
            v-for="(comment, idx) in comments"
            :key="comment.id"
            class="h5-pd-comment"
          >
            <div :class="avatarClass(idx)">{{ avatarInitial(comment.author.nickname) }}</div>
            <div class="h5-pd-comment-content">
              <div class="h5-pd-comment-name">{{ comment.author.nickname }}</div>
              <div class="h5-pd-comment-text">{{ comment.content }}</div>
              <div class="h5-pd-comment-foot">
                <span class="h5-pd-comment-time">{{ comment.created_at }}</span>
                <button class="h5-pd-comment-like">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78L12 21.23l8.84-8.84a5.5 5.5 0 0 0 0-7.78z"/>
                  </svg>
                  <span v-if="comment.like_count">{{ comment.like_count }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Empty Comments -->
        <div v-else class="h5-pd-comments-empty">
          <div class="h5-pd-comments-empty-icon">💬</div>
          <div>暂无评论，快来抢沙发吧</div>
        </div>
      </div>

      <!-- Bottom Spacer for fixed input bar -->
      <div class="h5-pd-bottom-spacer" />
    </template>

    <!-- ========== Comment Input Bar ========== -->
    <div class="h5-pd-input-bar">
      <input
        v-model="commentText"
        class="h5-pd-input"
        type="text"
        placeholder="写评论…"
        maxlength="500"
        @keyup.enter="sendComment"
      />
      <button
        class="h5-pd-send-btn"
        :class="{ 'h5-pd-send-btn--active': commentText.trim().length > 0 }"
        :disabled="sending || !commentText.trim()"
        @click="sendComment"
      >
        {{ sending ? '发送中' : '发送' }}
      </button>
    </div>
  </div>
</template>

<style scoped>
/* ================================================================
   Post Detail – H5 Scoped Styles
   All classes prefixed with h5-pd- (post-detail)
   ================================================================ */

/* ---------- Page Container ---------- */
.h5-page {
  position: fixed;
  inset: 0;
  z-index: 80;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  background: var(--h5-bg, #F6F4FC);
}
.h5-page::-webkit-scrollbar { display: none; }
.h5-page--active { display: block; transform: none !important; }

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
  width: 28px;
  height: 28px;
  border: 3px solid #e8e8f0;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: h5-pd-spin 0.8s linear infinite;
}

@keyframes h5-pd-spin {
  to { transform: rotate(360deg); }
}

/* ---------- Post Content ---------- */
.h5-pd-post {
  margin: 0;
  padding: 20px 16px 16px;
}

.h5-pd-post-hd {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}

/* Avatar */
.h5-pd-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  font-size: 16px;
  font-weight: 700;
  color: #fff;
  flex-shrink: 0;
}
.h5-pd-a1 { background: linear-gradient(135deg, #667eea, #764ba2); }
.h5-pd-a2 { background: linear-gradient(135deg, #f093fb, #f5576c); }
.h5-pd-a3 { background: linear-gradient(135deg, #43e97b, #38d9a9); }
.h5-pd-a4 { background: linear-gradient(135deg, #fa709a, #fee140); }

.h5-pd-post-meta {
  flex: 1;
  min-width: 0;
}

.h5-pd-post-author {
  font-size: 15px;
  font-weight: 600;
  color: #1a1a2e;
  line-height: 1.3;
}

.h5-pd-post-time {
  font-size: 12px;
  color: #999;
  margin-top: 2px;
}

.h5-pd-topic-tag {
  flex-shrink: 0;
  padding: 3px 10px;
  background: linear-gradient(135deg, #ede9fe, #e0e7ff);
  color: #667eea;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
}

/* Title */
.h5-pd-post-title {
  margin: 0 0 12px;
  font-size: 20px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.4;
}

/* Body */
.h5-pd-post-body {
  font-size: 15px;
  color: #444;
  line-height: 1.8;
  white-space: pre-wrap;
  word-break: break-word;
  margin-bottom: 14px;
}

/* Image */
.h5-pd-post-img-wrap {
  margin-bottom: 14px;
  border-radius: 12px;
  overflow: hidden;
}
.h5-pd-post-img-wrap .h5-pd-post-img {
  width: 100%;
  height: auto;
  max-height: 240px;
  object-fit: cover;
}

.h5-pd-post-img-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 32px 0;
  margin-bottom: 14px;
  background: linear-gradient(135deg, #f0f2ff, #ede9fe);
  border-radius: 12px;
  color: #b0b0cc;
  font-size: 13px;
}
.h5-pd-post-img-placeholder svg {
  width: 36px;
  height: 36px;
  opacity: 0.5;
}

/* Action Bar */
.h5-pd-post-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  padding-top: 8px;
  border-top: 1px solid #f0f1f5;
}

.h5-pd-action {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 8px 14px;
  background: transparent;
  border: none;
  border-radius: 20px;
  font-size: 13px;
  color: #888;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
}
.h5-pd-action svg {
  width: 18px;
  height: 18px;
}
.h5-pd-action:active {
  background: rgba(0, 0, 0, 0.04);
}
.h5-pd-action--active {
  color: #f5576c;
}
.h5-pd-action--active svg {
  fill: #f5576c;
}

/* ---------- Divider ---------- */
.h5-pd-divider {
  height: 8px;
  background: rgba(0, 0, 0, 0.02);
}

/* ---------- Comments Section ---------- */
.h5-pd-comments {
  padding: 0 16px;
}

.h5-pd-comments-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 0 12px;
}

.h5-pd-comments-title {
  font-size: 16px;
  font-weight: 700;
  color: #1a1a2e;
}

.h5-pd-comments-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 32px 0;
  font-size: 13px;
  color: #999;
}

/* Comment List */
.h5-pd-comment-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.h5-pd-comment {
  display: flex;
  gap: 10px;
  padding: 14px 0;
  border-bottom: 1px solid #f5f5f8;
}
.h5-pd-comment:last-child {
  border-bottom: none;
}

.h5-pd-comment .h5-pd-avatar {
  width: 34px;
  height: 34px;
  font-size: 14px;
  margin-top: 2px;
}

.h5-pd-comment-content {
  flex: 1;
  min-width: 0;
}

.h5-pd-comment-name {
  font-size: 13px;
  font-weight: 600;
  color: #555;
  line-height: 1.3;
}

.h5-pd-comment-text {
  margin-top: 4px;
  font-size: 14px;
  color: #333;
  line-height: 1.7;
  word-break: break-word;
}

.h5-pd-comment-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 6px;
}

.h5-pd-comment-time {
  font-size: 11px;
  color: #bbb;
}

.h5-pd-comment-like {
  display: flex;
  align-items: center;
  gap: 3px;
  background: none;
  border: none;
  padding: 2px 6px;
  border-radius: 10px;
  font-size: 11px;
  color: #bbb;
  cursor: pointer;
  transition: color 0.2s;
}
.h5-pd-comment-like svg {
  width: 14px;
  height: 14px;
}
.h5-pd-comment-like:active {
  color: #f5576c;
}

/* Empty Comments */
.h5-pd-comments-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 40px 0;
  font-size: 14px;
  color: #bbb;
}
.h5-pd-comments-empty-icon {
  font-size: 40px;
}

/* ---------- Bottom Spacer ---------- */
.h5-pd-bottom-spacer {
  height: 72px;
}

/* ---------- Comment Input Bar ---------- */
.h5-pd-input-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 200;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  padding-bottom: max(10px, env(safe-area-inset-bottom));
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(12px);
  border-top: 1px solid rgba(0, 0, 0, 0.06);
}

.h5-pd-input {
  flex: 1;
  height: 38px;
  padding: 0 14px;
  border: 1.5px solid #e8e8f0;
  border-radius: 20px;
  background: #f8f9fe;
  font-size: 14px;
  color: #333;
  outline: none;
  transition: border-color 0.2s;
}
.h5-pd-input::placeholder {
  color: #bbb;
}
.h5-pd-input:focus {
  border-color: #667eea;
  background: #fff;
}

.h5-pd-send-btn {
  flex-shrink: 0;
  padding: 8px 18px;
  background: #ccc;
  color: #fff;
  border: none;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
  cursor: not-allowed;
  transition: background 0.2s, transform 0.2s;
}
.h5-pd-send-btn--active {
  background: linear-gradient(135deg, #667eea, #764ba2);
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}
.h5-pd-send-btn--active:active {
  transform: scale(0.96);
}
.h5-pd-send-btn:disabled {
  cursor: not-allowed;
}
</style>
