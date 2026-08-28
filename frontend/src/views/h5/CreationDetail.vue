<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch, inject, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { creationApi } from '@/api'
import type { Creation } from '@/types'

const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))
const router = useRouter()
const route = useRoute()
const creationId = computed(() => Number((route.params as any).id) || 1)

const creation = ref<Creation | null>(null)
const author = ref<{ nickname: string; avatar_url: string | null } | null>(null)
const loading = ref(true)

const STATUS_LABEL: Record<string, string> = { idea: '征集中', validating: '验证中', scenic_review: '景区评估', design: '方案设计', develop: '筹备中', beta: '内测中', operating: '运营中', review: '复盘中', active: '进行中', rejected: '已拒绝' }
function formatDate(s: string | null) { if (!s) return ''; try { const d = new Date(s); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}` } catch { return s || '' } }
const comments = ref<{ id: number; user_id: number; content: string; parent_id: number | null; created_at: string | null; author?: { nickname: string } }[]>([])
const commentsLoading = ref(false)
const commentText = ref('')
const sending = ref(false)
const supportLoading = ref(false)
const isSupported = ref(false)
let pollTimer: ReturnType<typeof setInterval> | null = null
const commentListEl = ref<HTMLElement | null>(null)

function goBack() { router.back() }

async function fetchDetail() {
  loading.value = true
  try {
    const data: any = await creationApi.detail(creationId.value)
    creation.value = data
    author.value = data.author || (data.user_id ? { nickname: data.author_name || `用户${data.user_id}`, avatar_url: null } : null)
    isSupported.value = !!data.is_supported
  } catch (e: any) {
    toast(e?.message || '加载失败')
    creation.value = null
  } finally { loading.value = false }
}

async function fetchComments(silent = false) {
  if (!silent) commentsLoading.value = true
  try {
    const data: any = await creationApi.comments(creationId.value)
    comments.value = Array.isArray(data) ? data : []
  } catch {
    // keep existing
  } finally { commentsLoading.value = false }
}

function startPolling() {
  stopPolling()
  pollTimer = setInterval(() => fetchComments(true), 5000)
  document.addEventListener('visibilitychange', onVisibilityChange)
}

function stopPolling() {
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null }
  document.removeEventListener('visibilitychange', onVisibilityChange)
}

function onVisibilityChange() {
  if (document.hidden) { if (pollTimer) { clearInterval(pollTimer); pollTimer = null } }
  else startPolling()
}

async function toggleSupport() {
  if (supportLoading.value) return
  supportLoading.value = true
  const prev = isSupported.value
  isSupported.value = !prev
  if (creation.value) creation.value.support_count += isSupported.value ? 1 : -1
  try {
    const res: any = await creationApi.support(creationId.value, 1)
    if (res && typeof res.supported === 'boolean') isSupported.value = res.supported
  } catch {
    isSupported.value = prev
    if (creation.value) creation.value.support_count += prev ? 1 : -1
    toast('操作失败，请重试')
  } finally { supportLoading.value = false }
}

function onShare() {
  const url = `${window.location.origin}/h5/creation/${creationId.value}`
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url).then(() => toast('链接已复制 📋'), () => toast('复制失败'))
  } else {
    const input = document.createElement('input')
    input.value = url; document.body.appendChild(input); input.select()
    try { document.execCommand('copy'); toast('链接已复制 📋') } catch { toast('复制失败') }
    document.body.removeChild(input)
  }
}

async function sendComment() {
  const text = commentText.value.trim()
  if (!text) { toast('请输入评论内容'); return }
  if (sending.value) return
  sending.value = true
  try {
    await creationApi.addComment(creationId.value, text)
    toast('评论发布成功 ✨')
    commentText.value = ''
    await fetchComments(true)
    await nextTick()
    commentListEl.value?.scrollTo({ top: commentListEl.value.scrollHeight, behavior: 'smooth' })
  } catch (e: any) {
    toast(e?.message || '评论失败，请重试')
  } finally { sending.value = false }
}

function loadAll() {
  fetchDetail()
  fetchComments()
}

onMounted(() => {
  loadAll()
  startPolling()
})

watch(creationId, () => {
  loadAll()
})

onUnmounted(stopPolling)
</script>

<template>
  <div class="h5-page h5-page--active">
    <div class="h5-pd-topbar">
      <button class="h5-pd-back" @click="goBack" aria-label="返回">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6" /></svg>
      </button>
      <span class="h5-pd-topbar-title">想法详情</span>
      <div class="h5-pd-topbar-spacer" />
    </div>

    <div v-if="loading" class="h5-pd-loading"><div class="h5-pd-loading-spinner" /><span>加载中…</span></div>

    <template v-else-if="creation">
      <div class="h5-cd-post">
        <div class="h5-cd-hd">
          <div class="h5-cd-avatar">{{ (author?.nickname || '游').charAt(0) }}</div>
          <div class="h5-cd-meta">
            <div class="h5-cd-author">{{ author?.nickname || `用户${creation.user_id}` }}</div>
            <div class="h5-cd-time">{{ creation.created_at || '' }}</div>
          </div>
          <span v-if="creation.exp_type" class="h5-cd-tag">{{ creation.exp_type }}</span>
        </div>
        <h1 class="h5-cd-title">{{ creation.title }}</h1>
        <div class="h5-cd-body">{{ creation.content }}</div>

        <!-- Stats -->
        <div class="h5-cd-stats">
          <div class="h5-cd-stat"><span class="h5-cd-stat-num">{{ creation.support_count }}</span><span class="h5-cd-stat-label">支持</span></div>
          <div class="h5-cd-stat-divider" />
          <div class="h5-cd-stat"><span class="h5-cd-stat-num">{{ (creation as any).intention_count ?? 0 }}</span><span class="h5-cd-stat-label">意向</span></div>
          <div class="h5-cd-stat-divider" />
          <div class="h5-cd-stat"><span class="h5-cd-stat-num">{{ (creation as any).view_count ?? 0 }}</span><span class="h5-cd-stat-label">浏览</span></div>
          <div class="h5-cd-stat-divider" />
          <div class="h5-cd-stat"><span class="h5-cd-stat-num">{{ comments.length }}</span><span class="h5-cd-stat-label">评论</span></div>
        </div>

        <!-- Info Card -->
        <div class="h5-cd-info">
          <div class="h5-cd-info-row"><span class="h5-cd-info-label">状态</span><span class="h5-cd-info-value h5-cd-info-value--badge">{{ STATUS_LABEL[creation.status] || creation.status }}</span></div>
          <div class="h5-cd-info-row"><span class="h5-cd-info-label">类型</span><span class="h5-cd-info-value">{{ creation.exp_type || '—' }}</span></div>
          <div class="h5-cd-info-row"><span class="h5-cd-info-label">同伴</span><span class="h5-cd-info-value">{{ creation.with_whom || '—' }}</span></div>
          <div class="h5-cd-info-row"><span class="h5-cd-info-label">预算</span><span class="h5-cd-info-value">{{ creation.price_min != null ? `¥${creation.price_min} - ¥${creation.price_max}` : '—' }}</span></div>
          <div class="h5-cd-info-row"><span class="h5-cd-info-label">时长</span><span class="h5-cd-info-value">{{ creation.duration_min ? `${creation.duration_min}分钟` : '—' }}</span></div>
          <div class="h5-cd-info-row"><span class="h5-cd-info-label">期望时间</span><span class="h5-cd-info-value">{{ creation.expect_date || '—' }}</span></div>
          <div class="h5-cd-info-row"><span class="h5-cd-info-label">发布时间</span><span class="h5-cd-info-value">{{ formatDate(creation.created_at) }}</span></div>
          <div v-if="(creation as any).reject_reason" class="h5-cd-info-row"><span class="h5-cd-info-label">驳回原因</span><span class="h5-cd-info-value h5-cd-info-value--danger">{{ (creation as any).reject_reason }}</span></div>
        </div>

        <!-- Willingness -->
        <div class="h5-cd-willing">
          <span class="h5-cd-willing-chip" :class="{ on: (creation as any).internal_test_willing }">内测意愿 {{ (creation as any).internal_test_willing ? '✓' : '—' }}</span>
          <span class="h5-cd-willing-chip" :class="{ on: (creation as any).refundable_deposit_willing }">意向金 {{ (creation as any).refundable_deposit_willing ? '✓' : '—' }}</span>
          <span class="h5-cd-willing-chip" :class="{ on: (creation as any).be_representative_willing }">共创代表 {{ (creation as any).be_representative_willing ? '✓' : '—' }}</span>
        </div>

        <div class="h5-cd-actions">
          <button class="h5-cd-act" :class="{ active: isSupported }" :disabled="supportLoading" @click="toggleSupport">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3H14z"/><path d="M7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/></svg>
            <span>{{ isSupported ? '已支持' : '支持' }} · {{ creation.support_count }}</span>
          </button>
          <button class="h5-cd-act" @click="onShare">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>
            <span>分享</span>
          </button>
        </div>
      </div>

      <div class="h5-pd-divider" />

      <div class="h5-pd-comments">
        <div class="h5-pd-comments-header"><span class="h5-pd-comments-title">评论 {{ comments.length }}条</span></div>
        <div v-if="commentsLoading && !comments.length" class="h5-pd-comments-loading"><div class="h5-pd-loading-spinner" /><span>加载评论…</span></div>
        <div v-else-if="comments.length > 0" ref="commentListEl" class="h5-pd-comment-list">
          <div v-for="(c, idx) in comments" :key="c.id" class="h5-pd-comment">
            <div :class="`h5-pd-avatar h5-pd-a${(idx % 4) + 1}`">{{ (c.author?.nickname || '?').charAt(0) }}</div>
            <div class="h5-pd-comment-content">
              <div class="h5-pd-comment-name">{{ c.author?.nickname || `用户${c.user_id}` }}</div>
              <div class="h5-pd-comment-text">{{ c.content }}</div>
              <div class="h5-pd-comment-foot"><span class="h5-pd-comment-time">{{ c.created_at || '' }}</span></div>
            </div>
          </div>
        </div>
        <div v-else class="h5-pd-comments-empty"><div class="h5-pd-comments-empty-icon">💬</div><div>暂无评论，快来抢沙发吧</div></div>
      </div>
      <div class="h5-pd-bottom-spacer" />
    </template>

    <div v-else class="h5-pd-loading"><span>想法不存在</span></div>

    <div class="h5-pd-input-bar">
      <input v-model="commentText" class="h5-pd-input" type="text" placeholder="写评论…" maxlength="500" @keyup.enter="sendComment" />
      <button class="h5-pd-send-btn" :class="{ 'h5-pd-send-btn--active': commentText.trim().length > 0 }" :disabled="sending || !commentText.trim()" @click="sendComment">{{ sending ? '发送中' : '发送' }}</button>
    </div>
  </div>
</template>

<style scoped>
.h5-page--active { position: fixed; inset: 0; z-index: 80; background: var(--h5-bg, #F6F4FC); overflow-y: auto; -webkit-overflow-scrolling: touch; padding-bottom: 72px; transform: none !important; }
.h5-pd-topbar { position: sticky; top: 0; z-index: 100; display: flex; align-items: center; height: 48px; padding: 0 12px; background: rgba(255,255,255,0.92); backdrop-filter: blur(12px); border-bottom: 1px solid rgba(0,0,0,0.05); }
.h5-pd-back { width: 36px; height: 36px; border: 0; background: transparent; border-radius: 10px; display: grid; place-items: center; cursor: pointer; color: #333; }
.h5-pd-back svg { width: 22px; height: 22px; }
.h5-pd-topbar-title { flex: 1; text-align: center; font-size: 16px; font-weight: 600; color: #1a1a2e; margin-right: 36px; }
.h5-pd-topbar-spacer { width: 36px; flex-shrink: 0; }
.h5-pd-loading { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 80px 0; color: #999; font-size: 14px; }
.h5-pd-loading-spinner { width: 28px; height: 28px; border: 3px solid #e8e8f0; border-top-color: #667eea; border-radius: 50%; animation: h5-pd-spin 0.8s linear infinite; }
@keyframes h5-pd-spin { to { transform: rotate(360deg); } }
.h5-cd-post { padding: 20px 16px 16px; }
.h5-cd-hd { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.h5-cd-avatar { width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; font-weight: 700; color: #fff; background: linear-gradient(135deg, #667eea, #764ba2); }
.h5-cd-meta { flex: 1; min-width: 0; }
.h5-cd-author { font-size: 15px; font-weight: 600; color: #1a1a2e; }
.h5-cd-time { font-size: 12px; color: #999; margin-top: 2px; }
.h5-cd-tag { padding: 3px 10px; background: linear-gradient(135deg, #ede9fe, #e0e7ff); color: #667eea; border-radius: 12px; font-size: 11px; font-weight: 500; }
.h5-cd-title { margin: 0 0 10px; font-size: 19px; font-weight: 700; color: #1a1a2e; line-height: 1.4; }
.h5-cd-body { font-size: 15px; color: #444; line-height: 1.8; white-space: pre-wrap; word-break: break-word; margin-bottom: 10px; }
.h5-cd-stats { display: flex; align-items: center; justify-content: center; background: #fff; border: 1px solid #f0f1f5; border-radius: 14px; padding: 14px 0; margin-bottom: 12px; }
.h5-cd-stat { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 2px; }
.h5-cd-stat-num { font-size: 18px; font-weight: 800; color: #1a1a2e; }
.h5-cd-stat-label { font-size: 11px; color: #999; }
.h5-cd-stat-divider { width: 1px; height: 28px; background: #eee; }
.h5-cd-info { background: #fff; border: 1px solid #f0f1f5; border-radius: 14px; padding: 4px 14px; margin-bottom: 12px; }
.h5-cd-info-row { display: flex; align-items: center; justify-content: space-between; padding: 11px 0; border-bottom: 1px solid #f5f5f8; font-size: 13px; }
.h5-cd-info-row:last-child { border-bottom: 0; }
.h5-cd-info-label { color: #999; flex-shrink: 0; }
.h5-cd-info-value { color: #333; font-weight: 500; max-width: 62%; text-align: right; word-break: break-all; }
.h5-cd-info-value--badge { background: #f4f0ff; color: #667eea; padding: 2px 10px; border-radius: 10px; font-size: 11px; font-weight: 700; }
.h5-cd-info-value--danger { color: #ef4444; }
.h5-cd-willing { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.h5-cd-willing-chip { padding: 6px 12px; border-radius: 20px; font-size: 11px; font-weight: 600; background: #f3f4f6; color: #9ca3af; border: 1px solid #e5e7eb; }
.h5-cd-willing-chip.on { background: #ede9fe; color: #667eea; border-color: #ddd6fe; }
.h5-cd-actions { display: flex; gap: 8px; padding-top: 10px; border-top: 1px solid #f0f1f5; }
.h5-cd-act { display: flex; align-items: center; gap: 6px; padding: 8px 14px; background: transparent; border: 0; border-radius: 20px; font-size: 13px; color: #888; cursor: pointer; }
.h5-cd-act svg { width: 18px; height: 18px; }
.h5-cd-act.active { color: #f5576c; }
.h5-cd-act.active svg { fill: #f5576c; stroke: #f5576c; }
.h5-pd-divider { height: 8px; background: rgba(0,0,0,0.02); }
.h5-pd-comments { padding: 0 16px; }
.h5-pd-comments-header { display: flex; align-items: center; padding: 16px 0 12px; }
.h5-pd-comments-title { font-size: 16px; font-weight: 700; color: #1a1a2e; }
.h5-pd-comments-loading { display: flex; align-items: center; gap: 8px; padding: 32px 0; font-size: 13px; color: #999; justify-content: center; }
.h5-pd-comment-list { display: flex; flex-direction: column; }
.h5-pd-comment { display: flex; gap: 10px; padding: 14px 0; border-bottom: 1px solid #f5f5f8; }
.h5-pd-avatar { width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center; font-size: 14px; font-weight: 700; color: #fff; flex-shrink: 0; }
.h5-pd-a1 { background: linear-gradient(135deg, #667eea, #764ba2); }
.h5-pd-a2 { background: linear-gradient(135deg, #f093fb, #f5576c); }
.h5-pd-a3 { background: linear-gradient(135deg, #43e97b, #38d9a9); }
.h5-pd-a4 { background: linear-gradient(135deg, #fa709a, #fee140); }
.h5-pd-comment-content { flex: 1; min-width: 0; }
.h5-pd-comment-name { font-size: 13px; font-weight: 600; color: #555; }
.h5-pd-comment-text { margin-top: 4px; font-size: 14px; color: #333; line-height: 1.7; word-break: break-word; }
.h5-pd-comment-foot { margin-top: 6px; font-size: 11px; color: #bbb; }
.h5-pd-comments-empty { display: flex; flex-direction: column; align-items: center; gap: 8px; padding: 40px 0; color: #bbb; font-size: 14px; }
.h5-pd-comments-empty-icon { font-size: 40px; }
.h5-pd-bottom-spacer { height: 72px; }
.h5-pd-input-bar { position: fixed; bottom: 0; left: 0; right: 0; z-index: 200; display: flex; align-items: center; gap: 8px; padding: 10px 12px max(10px, env(safe-area-inset-bottom)); background: rgba(255,255,255,0.95); backdrop-filter: blur(12px); border-top: 1px solid rgba(0,0,0,0.06); }
.h5-pd-input { flex: 1; height: 38px; padding: 0 14px; border: 1.5px solid #e8e8f0; border-radius: 20px; background: #f8f9fe; font-size: 14px; outline: none; }
.h5-pd-input:focus { border-color: #667eea; background: #fff; }
.h5-pd-send-btn { flex-shrink: 0; padding: 8px 18px; background: #ccc; color: #fff; border: 0; border-radius: 20px; font-size: 14px; font-weight: 600; cursor: not-allowed; }
.h5-pd-send-btn--active { background: linear-gradient(135deg, #667eea, #764ba2); cursor: pointer; box-shadow: 0 2px 8px rgba(102,126,234,0.3); }
</style>
