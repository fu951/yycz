<template>
  <div class="h5-flow">
    <!-- ==================== Search Bar ==================== -->
    <div class="h5-contact-search">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="11" cy="11" r="7" />
        <path d="M21 21l-4.35-4.35" />
      </svg>
      <input
        v-model="searchQuery"
        type="text"
        placeholder="搜索手机号 / 昵称"
      />
    </div>

    <!-- ==================== Friend Recommendations ==================== -->
    <div class="h5-friend-rec">
      <div class="fr-title">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
          <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
        </svg>
        为你推荐
      </div>
      <div class="fr-list">
        <div
          v-for="(user, idx) in recommendUsers"
          :key="user.id"
          class="h5-fr-card"
        >
          <div :class="['h5-avatar', `a${(idx % 4) + 1}`]">
            {{ getInitial(user.nickname) }}
          </div>
          <div class="fr-name">{{ user.nickname }}</div>
          <button class="fr-add" @click.stop="addFriend(user.id)">
            <svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" fill="none"/></svg>
          </button>
        </div>
      </div>
    </div>

    <!-- ==================== Friend Request ==================== -->
    <div
      v-if="friendRequest"
      class="h5-req-card"
    >
      <div :class="['h5-avatar', 'a2']">
        {{ getInitial(friendRequest.user.nickname) }}
      </div>
      <div class="req-info">
        <div class="req-name">{{ friendRequest.user.nickname || '游客' }}</div>
        <div class="req-msg">请求加你为好友</div>
      </div>
      <div class="req-actions">
        <button class="h5-btn-accept" @click="acceptRequest">接受</button>
        <button class="h5-btn-reject" @click="rejectRequest">拒绝</button>
      </div>
    </div>

    <!-- ==================== Friends List ==================== -->
    <div class="h5-section-title">
      <span>我的好友</span>
      <span style="font-size:12px;color:var(--h5-dim);font-weight:500;">{{ friends.length }} 位</span>
    </div>

    <div class="h5-cl-list">
      <div
        v-for="(friend, idx) in friends"
        :key="friend.user?.id ?? idx"
        class="h5-cl-item"
        @click="openChat(friend.user?.id ?? idx)"
      >
        <div :class="['h5-avatar', `a${(idx % 4) + 1}`]">
          {{ getInitial(friend.user.nickname) }}
        </div>
        <div class="cl-info">
          <div class="cl-name">{{ friend.user.nickname || '游客' }}</div>
          <div class="cl-msg">{{ friend.last_message || '暂无消息' }}</div>
        </div>
        <div class="cl-right">
          <div class="cl-time">{{ friend.last_time || '' }}</div>
          <span v-if="friend.unread > 0" class="badge">{{ friend.unread }}</span>
        </div>
      </div>
    </div>

    <!-- ==================== Empty State ==================== -->
    <div v-if="friends.length === 0 && loaded" class="h5-empty-state">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="48" height="48" style="color:var(--h5-dim);margin-bottom:12px;">
        <circle cx="10" cy="9" r="3.5" />
        <path d="M2 19c0-3.5 3-6 8-6s8 2.5 8 6" />
        <path d="M16 7h4M18 5v4" />
      </svg>
      <div style="font-size:14px;color:var(--h5-dim);">暂无好友</div>
      <div style="font-size:12px;color:var(--h5-dim);margin-top:4px;">去上方推荐区域添加好友吧</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { socialApi } from '@/api'
import type { SocialUser, FriendItem, FriendRequestItem } from '@/types'

const router = useRouter()
const toast = inject<(msg: string) => void>('toast')

/* ------------------------------------------------------------------ */
/*  State                                                              */
/* ------------------------------------------------------------------ */

const searchQuery = ref('')
const loaded = ref(false)
const recommendUsers = ref<(SocialUser & { phone_masked?: string })[]>([])
const friendRequest = ref<FriendRequestItem | null>(null)
const friends = ref<FriendItem[]>([])

/* ------------------------------------------------------------------ */
/*  Mock Data                                                          */
/* ------------------------------------------------------------------ */

const mockRecommendUsers: (SocialUser & { phone_masked: string })[] = [
  { id: 10, phone: '138****1234', phone_masked: '138****1234', nickname: '风行客', avatar_url: null, friendship: 'none' },
  { id: 11, phone: '139****5678', phone_masked: '139****5678', nickname: '丽江小鹿', avatar_url: null, friendship: 'none' },
  { id: 12, phone: '158****9012', phone_masked: '158****9012', nickname: '苍山雪', avatar_url: null, friendship: 'none' },
  { id: 13, phone: '186****3456', phone_masked: '186****3456', nickname: '洱海月', avatar_url: null, friendship: 'none' },
]

const mockFriendRequest: FriendRequestItem = {
  id: 101,
  user: { id: 20, nickname: '云游四方', avatar_url: null },
  created_at: '2025-01-15T10:30:00Z',
}

const mockFriends: FriendItem[] = [
  { user: { id: 1, nickname: '林小野', avatar_url: null }, last_message: '好的！那周六早上见～', last_time: '14:02', unread: 2 },
  { user: { id: 2, nickname: '苏晚晴', avatar_url: null }, last_message: '[图片] 这是我做的扎染成品', last_time: '12:30', unread: 0 },
  { user: { id: 3, nickname: '阿泽', avatar_url: null }, last_message: '那个民宿超推荐的！', last_time: '昨天', unread: 0 },
  { user: { id: 4, nickname: '鹿鸣', avatar_url: null }, last_message: '下次一起去徒步吧 🏔️', last_time: '昨天', unread: 1 },
  { user: { id: 5, nickname: '小王子', avatar_url: null }, last_message: '收到，已预订', last_time: '周三', unread: 0 },
  { user: { id: 6, nickname: '橘子海', avatar_url: null }, last_message: '[语音]', last_time: '周二', unread: 0 },
  { user: { id: 7, nickname: '南风知我意', avatar_url: null }, last_message: '这个攻略太详细了 👍', last_time: '周一', unread: 0 },
  { user: { id: 8, nickname: '星际旅人', avatar_url: null }, last_message: '祝旅途愉快！', last_time: '12/28', unread: 0 },
]

/* ------------------------------------------------------------------ */
/*  Helpers                                                            */
/* ------------------------------------------------------------------ */

function getInitial(name: string | null): string {
  return name ? name.charAt(0) : '游'
}

/* ------------------------------------------------------------------ */
/*  Data Loading                                                       */
/* ------------------------------------------------------------------ */

onMounted(async () => {
  // Load recommendations
  try {
    const res: any = await socialApi.recommend(6)
    recommendUsers.value = Array.isArray(res?.items) ? res.items : []
    if (recommendUsers.value.length === 0) recommendUsers.value = mockRecommendUsers
  } catch {
    recommendUsers.value = mockRecommendUsers
  }

  // Load friend requests
  try {
    const res: any = await socialApi.friendRequests()
    const incoming = Array.isArray(res?.incoming) ? res.incoming : []
    friendRequest.value = incoming.length > 0 ? incoming[0] : null
  } catch {
    // 未登录或网络异常时不展示假数据，避免误导
    friendRequest.value = null
  }

  // Load friends list
  try {
    const res: any = await socialApi.friends()
    friends.value = Array.isArray(res?.items) ? res.items : []
  } catch {
    friends.value = []
  }

  loaded.value = true
})

/* ------------------------------------------------------------------ */
/*  Actions                                                            */
/* ------------------------------------------------------------------ */

async function addFriend(userId: number) {
  try {
    await socialApi.sendFriendRequest(userId)
    toast?.('好友请求已发送')
    // Update friendship state in local list
    const user = recommendUsers.value.find(u => u.id === userId)
    if (user) user.friendship = 'pending_out'
  } catch {
    toast?.('发送失败，请稍后重试')
  }
}

async function acceptRequest() {
  if (!friendRequest.value) return
  try {
    await socialApi.acceptFriend(friendRequest.value.id)
    toast?.('已接受好友请求')
    friendRequest.value = null
    // Reload friends list
    try {
      const res = await socialApi.friends()
      friends.value = res.items
    } catch {
      // keep current list
    }
  } catch {
    toast?.('操作失败，请稍后重试')
  }
}

async function rejectRequest() {
  if (!friendRequest.value) return
  try {
    await socialApi.rejectFriend(friendRequest.value.id)
    toast?.('已拒绝')
    friendRequest.value = null
  } catch {
    toast?.('操作失败，请稍后重试')
  }
}

function openChat(userId: number) {
  router.push(`/h5/chat/${userId}`)
}
</script>

<style scoped>
/* All H5 styles are in h5.css (imported globally) */
/* Scoped overrides go here */

.h5-contact-search input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 13.5px;
  color: var(--h5-ink);
}
.h5-contact-search input::placeholder {
  color: var(--h5-dim);
}

.h5-empty-state {
  text-align: center;
  padding: 48px 16px;
}
</style>
