<script setup lang="ts">
/**
 * H5 聊天对话页
 * 通过路由参数 peerId 与好友进行对话
 */
import { ref, computed, onMounted, nextTick, watch, inject } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { socialApi } from '@/api'
import { useAuthStore } from '@/stores/auth'
import type { ChatMessage } from '@/types'

const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))
const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const peerId = computed(() => Number(route.params.peerId))
const peerName = ref((route.query.name as string) || '好友')
const messages = ref<ChatMessage[]>([])
const inputText = ref('')
const loading = ref(false)
const listRef = ref<HTMLDivElement | null>(null)

const mockMessages: ChatMessage[] = [
  { id: 1, from_user_id: 2, content: '嗨！周六一起去翠湖看红嘴鸥吗？', is_read: true, created_at: '14:00' },
  { id: 2, from_user_id: 1, content: '好啊！几点集合？', is_read: true, created_at: '14:01' },
  { id: 3, from_user_id: 2, content: '早上8点在南门见吧，那时候光线最好，适合拍照', is_read: true, created_at: '14:02' },
  { id: 4, from_user_id: 1, content: '没问题！我带面包去喂海鸥', is_read: true, created_at: '14:02' },
  { id: 5, from_user_id: 2, content: '好的！那周六早上见～', is_read: true, created_at: '14:03' },
]

/** 判断是否为"我"的消息 */
function isMyMessage(msg: ChatMessage): boolean {
  return msg.from_user_id === authStore.user?.id
}

/** 头像样式 class，按 index 轮替 a1-a4 */
function avatarClass(index: number): string {
  const cycle = index % 4
  return `h5-chat-avatar--a${cycle + 1}`
}

/** 滚动到底部 */
function scrollToBottom() {
  nextTick(() => {
    if (listRef.value) {
      listRef.value.scrollTop = listRef.value.scrollHeight
    }
  })
}

/** 加载聊天记录 */
async function loadMessages() {
  loading.value = true
  try {
    const res = await socialApi.messages(peerId.value)
    if (res && res.peer) {
      peerName.value = res.peer.nickname || peerName.value
    }
    messages.value = (res && res.messages) || []
  } catch {
    messages.value = [...mockMessages]
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

/** 发送消息 */
async function sendMessage() {
  const text = inputText.value.trim()
  if (!text) return

  // 乐观插入本地列表
  const optimistic: ChatMessage = {
    id: Date.now(),
    from_user_id: authStore.user?.id || 1,
    content: text,
    image_url: null,
    is_read: false,
    created_at: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
  }
  messages.value.push(optimistic)
  inputText.value = ''
  scrollToBottom()

  try {
    const sent = await socialApi.sendMessage(peerId.value, { content: text })
    // 替换为服务端返回的真实消息
    if (sent) {
      const idx = messages.value.findIndex(m => m.id === optimistic.id)
      if (idx !== -1) {
        messages.value[idx] = sent
      }
    }
  } catch {
    // 保留乐观插入的消息即可
  }
}

/** 返回上一页 */
function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/h5/contacts')
  }
}

onMounted(() => {
  loadMessages()
})
</script>

<template>
  <div class="h5-page h5-chat-page">
    <!-- 顶部导航栏 -->
    <div class="h5-chat-topbar">
      <button class="h5-chat-topbar__back" @click="goBack" aria-label="返回">
        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M15 18l-6-6 6-6" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
      <h1 class="h5-chat-topbar__name">{{ peerName }}</h1>
      <button class="h5-chat-topbar__more" aria-label="更多操作">
        <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor">
          <circle cx="5" cy="12" r="2" />
          <circle cx="12" cy="12" r="2" />
          <circle cx="19" cy="12" r="2" />
        </svg>
      </button>
    </div>

    <!-- 消息列表 -->
    <div class="h5-chat-body" ref="listRef">
      <div v-if="loading" class="h5-chat-loading">加载中…</div>

      <template v-for="(msg, idx) in messages" :key="msg.id">
        <!-- 对方消息（左侧） -->
        <div v-if="!isMyMessage(msg)" class="h5-chat-row h5-chat-row--left">
          <div class="h5-chat-avatar" :class="avatarClass(idx)">
            <span>友</span>
          </div>
          <div class="h5-chat-bubble h5-chat-bubble--friend">
            <p class="h5-chat-bubble__text">{{ msg.content }}</p>
          </div>
        </div>

        <!-- 我的消息（右侧） -->
        <div v-else class="h5-chat-row h5-chat-row--right">
          <div class="h5-chat-bubble h5-chat-bubble--mine">
            <p class="h5-chat-bubble__text">{{ msg.content }}</p>
          </div>
          <div class="h5-chat-avatar" :class="avatarClass(idx)">
            <span>我</span>
          </div>
        </div>

        <!-- 时间戳 -->
        <div class="h5-chat-time">
          <span>{{ msg.created_at }}</span>
        </div>
      </template>
    </div>

    <!-- 底部输入栏 -->
    <div class="h5-chat-inputbar">
      <button class="h5-chat-inputbar__btn" aria-label="表情">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8">
          <circle cx="12" cy="12" r="10" />
          <path d="M8 14s1.5 2 4 2 4-2 4-2" stroke-linecap="round" />
          <circle cx="9" cy="10" r="1" fill="currentColor" stroke="none" />
          <circle cx="15" cy="10" r="1" fill="currentColor" stroke="none" />
        </svg>
      </button>

      <input
        v-model="inputText"
        class="h5-chat-inputbar__field"
        type="text"
        placeholder="输入消息…"
        @keyup.enter="sendMessage"
      />

      <button class="h5-chat-inputbar__btn" aria-label="发送图片">
        <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8">
          <rect x="3" y="3" width="18" height="18" rx="3" />
          <circle cx="8.5" cy="8.5" r="1.5" fill="currentColor" stroke="none" />
          <path d="M21 15l-5-5L5 21" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>

      <button
        class="h5-chat-inputbar__send"
        :class="{ 'h5-chat-inputbar__send--active': inputText.trim().length > 0 }"
        :disabled="!inputText.trim()"
        @click="sendMessage"
        aria-label="发送"
      >
        发送
      </button>
    </div>
  </div>
</template>

<style scoped>
/* ========== 页面容器 ========== */
.h5-chat-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  height: 100dvh;
  background: #f5f5f8;
  overflow: hidden;
}

/* ========== 顶部导航栏 ========== */
.h5-chat-topbar {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #fff;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
  flex-shrink: 0;
  z-index: 10;
}

.h5-chat-topbar__back {
  background: none;
  border: none;
  padding: 4px;
  color: #333;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background 0.2s;
}

.h5-chat-topbar__back:active {
  background: rgba(0, 0, 0, 0.05);
}

.h5-chat-topbar__name {
  flex: 1;
  text-align: center;
  font-size: 17px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.h5-chat-topbar__more {
  background: none;
  border: none;
  padding: 4px;
  color: #666;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background 0.2s;
}

.h5-chat-topbar__more:active {
  background: rgba(0, 0, 0, 0.05);
}

/* ========== 消息列表 ========== */
.h5-chat-body {
  flex: 1;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.h5-chat-loading {
  text-align: center;
  color: #999;
  font-size: 13px;
  padding: 32px 0;
}

.h5-chat-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  max-width: 85%;
}

.h5-chat-row--left {
  align-self: flex-start;
}

.h5-chat-row--right {
  align-self: flex-end;
  flex-direction: row-reverse;
}

/* ========== 头像 ========== */
.h5-chat-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
}

.h5-chat-avatar--a1 {
  background: linear-gradient(135deg, #7c3aed, #a78bfa);
}

.h5-chat-avatar--a2 {
  background: linear-gradient(135deg, #2563eb, #60a5fa);
}

.h5-chat-avatar--a3 {
  background: linear-gradient(135deg, #059669, #34d399);
}

.h5-chat-avatar--a4 {
  background: linear-gradient(135deg, #d946ef, #f0abfc);
}

/* ========== 气泡 ========== */
.h5-chat-bubble {
  padding: 10px 14px;
  border-radius: 16px;
  max-width: 100%;
  word-break: break-word;
  line-height: 1.5;
}

.h5-chat-bubble__text {
  margin: 0;
  font-size: 15px;
  line-height: 1.6;
}

.h5-chat-bubble--friend {
  background: #fff;
  color: #1a1a2e;
  border-top-left-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}

.h5-chat-bubble--mine {
  background: linear-gradient(135deg, #7c3aed, #a78bfa);
  color: #fff;
  border-top-right-radius: 4px;
}

/* ========== 时间戳 ========== */
.h5-chat-time {
  text-align: center;
  padding: 4px 0 8px;
}

.h5-chat-time span {
  font-size: 11px;
  color: #aaa;
}

/* ========== 底部输入栏 ========== */
.h5-chat-inputbar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: #fff;
  border-top: 1px solid rgba(0, 0, 0, 0.06);
  flex-shrink: 0;
  padding-bottom: max(10px, env(safe-area-inset-bottom));
}

.h5-chat-inputbar__btn {
  background: none;
  border: none;
  color: #888;
  padding: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  flex-shrink: 0;
  transition: color 0.2s;
}

.h5-chat-inputbar__btn:active {
  color: #7c3aed;
}

.h5-chat-inputbar__field {
  flex: 1;
  height: 36px;
  border: 1px solid #e5e5ea;
  border-radius: 18px;
  padding: 0 14px;
  font-size: 15px;
  color: #1a1a2e;
  background: #f5f5f8;
  outline: none;
  transition: border-color 0.2s;
}

.h5-chat-inputbar__field::placeholder {
  color: #bbb;
}

.h5-chat-inputbar__field:focus {
  border-color: #7c3aed;
  background: #fff;
}

.h5-chat-inputbar__send {
  background: linear-gradient(135deg, #7c3aed, #a78bfa);
  color: #fff;
  border: none;
  border-radius: 18px;
  padding: 0 16px;
  height: 36px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  flex-shrink: 0;
  opacity: 0.5;
  transition: opacity 0.2s, transform 0.15s;
}

.h5-chat-inputbar__send--active {
  opacity: 1;
}

.h5-chat-inputbar__send:active:not(:disabled) {
  transform: scale(0.95);
}

.h5-chat-inputbar__send:disabled {
  cursor: not-allowed;
}
</style>
