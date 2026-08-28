<template>
  <div class="h5-app">
    <!-- ==================== Scrollable Content (router-view) ==================== -->
    <router-view />

    <!-- ==================== FAB (post button – community only) ==================== -->
    <button
      v-show="activeTab === 'community'"
      class="h5-fab"
      @click="openModal('post')"
    >
      <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="20">
        <path d="M128 56v144M56 128h144" />
      </svg>
    </button>

    <!-- ==================== Bottom Tab Bar ==================== -->
    <nav class="h5-tabbar">
      <!-- 社区 Community -->
      <button :class="{ active: activeTab === 'community' }" @click="openTab('community')">
        <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="18">
          <path d="M56 72h144v88H96l-40 32V72z" />
        </svg>
        <span>社区</span>
      </button>
      <!-- 游愿 Apps -->
      <button :class="{ active: activeTab === 'apps' }" @click="openTab('apps')">
        <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="18">
          <rect x="48" y="48" width="64" height="64" rx="12" />
          <rect x="144" y="48" width="64" height="64" rx="12" />
          <rect x="48" y="144" width="64" height="64" rx="12" />
          <rect x="144" y="144" width="64" height="64" rx="12" />
        </svg>
        <span>游愿</span>
      </button>
      <!-- 联系人 Contacts -->
      <button :class="{ active: activeTab === 'contacts' }" @click="openTab('contacts')">
        <svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-width="18">
          <circle cx="104" cy="96" r="32" />
          <path d="M32 208c0-32 32-56 72-56s72 24 72 56" />
          <path d="M168 80h48M192 56v48" />
        </svg>
        <span>联系人</span>
      </button>
    </nav>

    <!-- ==================== Toast ==================== -->
    <div class="h5-toast" :class="{ active: toastVisible }">{{ toastMsg }}</div>

    <!-- ==================== Login Overlay ==================== -->
    <div class="h5-login-page" :class="{ active: showLogin }">
      <!-- Close / Browse button -->
      <button
        style="position:absolute;top:14px;right:16px;z-index:4;min-width:32px;height:32px;padding:0 10px;border-radius:999px;background:rgba(255,255,255,.2);border:0;color:#fff;font-size:13px;font-weight:600;cursor:pointer;display:grid;place-items:center"
        @click="showLogin = false"
      >{{ authStore.isLoggedIn ? '×' : '先逛逛' }}</button>

      <!-- Hero -->
      <div class="h5-login-hero">
        <div class="lh-logo">
          <img v-if="logoSrc" :src="logoSrc" alt="游愿" />
          <template v-else>游</template>
        </div>
        <div class="lh-title">游愿</div>
        <div class="lh-sub">智慧文旅共识平台 · 让每次旅行成真</div>
      </div>

      <!-- Body -->
      <div class="h5-login-body">
        <div class="h5-login-field">
          <label>手机号</label>
          <div class="lf-input">
            <span style="color:var(--h5-dim);font-size:14px;margin-right:8px">+86</span>
            <input v-model="loginPhone" type="tel" placeholder="请输入手机号" maxlength="11" />
          </div>
        </div>

        <div class="h5-login-field">
          <label>验证码</label>
          <div class="lf-input">
            <input v-model="loginCode" type="text" placeholder="请输入验证码" maxlength="6" />
            <span class="lf-code" @click="sendCode">{{ codeBtnText }}</span>
          </div>
          <div style="font-size:11px;color:var(--h5-dim);margin-top:6px">开发环境固定验证码：123456</div>
        </div>

        <button class="h5-login-btn" @click="doLogin">登 录</button>

        <div class="h5-login-agree">
          登录即同意
          <a href="/agreement" target="_blank">《用户协议》</a>
          和
          <a href="/privacy" target="_blank">《隐私政策》</a>
        </div>
      </div>
    </div>

    <!-- ==================== Scrim + Modals ==================== -->
    <div class="h5-scrim" :class="{ active: showModal }" @click="closeModal()"></div>

    <!-- Post Creation Modal -->
    <div class="h5-modal" :class="{ active: activeModal === 'post' }" @click.self="closeModal()">
      <div class="h5-modal-card">
        <div class="grab"></div>
        <div class="m-title">发布动态</div>
        <div class="m-field">
          <label>标题</label>
          <input v-model="postTitle" placeholder="一句话描述你的心情" />
        </div>
        <div class="m-field">
          <label>内容</label>
          <textarea v-model="postBody" placeholder="分享你的旅行故事…"></textarea>
        </div>
        <div class="m-field">
          <label>话题标签</label>
          <input v-model="postTopic" placeholder="#旅行 #探店 #摄影" />
        </div>
        <button class="m-submit" @click="submitPost">发布</button>
      </div>
    </div>

    <!-- Real-Name Verification Modal -->
    <div class="h5-modal" :class="{ active: activeModal === 'verify' }" @click.self="closeModal()">
      <div class="h5-modal-card">
        <div class="grab"></div>
        <div class="m-title">实名认证</div>
        <div v-if="verifyLoading" style="text-align:center;padding:20px;color:var(--h5-dim)">加载中…</div>
        <template v-else-if="verifyStatus?.verified">
          <div style="background:rgba(16,185,129,.12);border:1px solid rgba(16,185,129,.35);border-radius:12px;padding:16px;margin:0 0 12px">
            <div style="color:#10b981;font-weight:700;margin-bottom:8px;display:flex;align-items:center;gap:6px">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9 12l2 2 4-4"/><circle cx="12" cy="12" r="10"/></svg>
              已实名认证
            </div>
            <div style="font-size:14px;line-height:1.9;color:var(--h5-text)">
              <div>真实姓名：<b>{{ verifyStatus.real_name }}</b></div>
              <div>身份证号：{{ verifyStatus.id_card_no_masked }}</div>
            </div>
          </div>
          <button class="m-submit" style="background:#e5e7eb;color:#6b7280" @click="closeModal">知道了</button>
        </template>
        <template v-else>
          <div class="m-field">
            <label>真实姓名</label>
            <input v-model="verifyName" placeholder="请输入真实姓名" />
          </div>
          <div class="m-field">
            <label>身份证号</label>
            <input v-model="verifyId" placeholder="请输入身份证号码" />
          </div>
          <button class="m-submit" @click="submitVerify">提交认证</button>
        </template>
      </div>
    </div>

    <!-- "I Want to Play" Modal -->
    <div class="h5-modal" :class="{ active: activeModal === 'wantplay' }" @click.self="closeModal()">
      <div class="h5-modal-card">
        <div class="grab"></div>
        <div class="m-title">我想玩</div>
      <div class="m-field">
        <label>想体验的项目</label>
        <input v-model="wantPlayItem" placeholder="例：洱海骑行、古城旅拍" />
      </div>
      <div class="m-field">
        <label>期望时间</label>
        <input v-model="wantPlayTime" type="date" />
      </div>
      <div class="m-field">
        <label>人数</label>
        <input v-model="wantPlayCount" type="number" placeholder="出行人数" min="1" />
      </div>
      <div class="m-field">
        <label>备注</label>
        <textarea v-model="wantPlayNote" placeholder="其他需求或想法…"></textarea>
      </div>
      <button class="m-submit" @click="submitWantPlay">提交心愿</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, provide, nextTick, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

// 监听 401 事件：http 拦截器触发 h5-require-login 时弹出登录遮罩
function onRequireLogin() { showLogin.value = true }
onMounted(() => window.addEventListener('h5-require-login', onRequireLogin))
onUnmounted(() => window.removeEventListener('h5-require-login', onRequireLogin))

/* ------------------------------------------------------------------ */
/*  Tab State                                                          */
/* ------------------------------------------------------------------ */

type TabName = 'community' | 'apps' | 'contacts'

const activeTab = ref<TabName>('community')

const tabMeta: Record<TabName, { route: string }> = {
  community: { route: '/h5/community' },
  apps:      { route: '/h5/apps' },
  contacts:  { route: '/h5/contacts' },
}

const router = useRouter()
const route = useRoute()

function openTab(name: TabName) {
  if (activeTab.value === name) {
    // Same tab — scroll to top
    nextTick(() => {
      const flow = document.querySelector('.h5-flow')
      flow?.scrollTo({ top: 0, behavior: 'smooth' })
    })
    return
  }
  activeTab.value = name
  // Navigate to the child route under /h5
  router.push(tabMeta[name].route).catch(() => {})
}

// Sync activeTab when route changes externally (e.g. back button)
watch(
  () => route.path,
  (p) => {
    if (p.startsWith('/h5/community')) activeTab.value = 'community'
    else if (p.startsWith('/h5/apps')) activeTab.value = 'apps'
    else if (p.startsWith('/h5/contacts')) activeTab.value = 'contacts'
  },
  { immediate: true },
)

/* ------------------------------------------------------------------ */
/*  Sub-page State                                                     */
/* ------------------------------------------------------------------ */

const currentPage = ref<string | null>(null)

function openPage(name: string) {
  currentPage.value = name
}

function closePage() {
  currentPage.value = null
}

/* ------------------------------------------------------------------ */
/*  Login                                                              */
/* ------------------------------------------------------------------ */

const showLogin = ref(!localStorage.getItem('yy_access_token'))
const loginPhone = ref('')
const loginCode = ref('')
const codeBtnText = ref('获取验证码')
let codeTimer: ReturnType<typeof setTimeout> | null = null

// 当 auth store 的 token 变化时同步 showLogin
watch(
  () => authStore.token,
  (t) => { showLogin.value = !t },
)

async function sendCode() {
  if (codeTimer) return
  if (!loginPhone.value) {
    showToast('请先输入手机号')
    return
  }
  try {
    const { authApi } = await import('@/api')
    await authApi.sendCode(loginPhone.value)
    showToast('验证码已发送')
    // 只在成功后启动倒计时
    codeBtnText.value = '60s'
    let sec = 60
    codeTimer = setInterval(() => {
      sec--
      if (sec <= 0) {
        clearInterval(codeTimer!)
        codeTimer = null
        codeBtnText.value = '获取验证码'
      } else {
        codeBtnText.value = `${sec}s`
      }
    }, 1000)
  } catch (e: any) {
    showToast(e?.message || '发送失败')
  }
}

async function doLogin() {
  if (!loginPhone.value || !loginCode.value) {
    showToast('请填写完整登录信息')
    return
  }
  try {
    const { authApi } = await import('@/api')
    let res: any = null
    try {
      // 先尝试登录
      res = await authApi.login(loginPhone.value, loginCode.value)
    } catch (loginErr: any) {
      // 如果提示"未注册"，自动注册后再登录
      if (loginErr?.message?.includes('未注册')) {
        await authApi.register({ phone: loginPhone.value, code: loginCode.value })
        res = await authApi.login(loginPhone.value, loginCode.value)
      } else {
        throw loginErr
      }
    }
    if (res?.access_token) {
      localStorage.setItem('yy_access_token', res.access_token)
      authStore.setToken(res.access_token)
      // 获取用户信息（实名状态等）
      try { await authStore.fetchMe() } catch { /* 首次登录可能无用户信息 */ }
      showToast('登录成功')
      showLogin.value = false
      loginPhone.value = ''
      loginCode.value = ''
      // 登录后子页面会在挂载时自动拉取数据，无需刷新整个页面
    } else {
      showToast('登录失败，请重试')
    }
  } catch (e: any) {
    showToast(e?.response?.data?.detail || e?.message || '登录失败')
  }
}

/* ------------------------------------------------------------------ */
/*  Toast                                                              */
/* ------------------------------------------------------------------ */

const toastVisible = ref(false)
const toastMsg = ref('')
let toastTimer: ReturnType<typeof setTimeout> | null = null

function showToast(msg: string) {
  if (toastTimer) clearTimeout(toastTimer)
  toastMsg.value = msg
  toastVisible.value = true
  toastTimer = setTimeout(() => {
    toastVisible.value = false
    toastTimer = null
  }, 1600)
}

/* ------------------------------------------------------------------ */
/*  Modals                                                             */
/* ------------------------------------------------------------------ */

const showModal = ref(false)
const activeModal = ref<'post' | 'verify' | 'wantplay' | null>(null)
const verifyStatus = ref<{ verified: boolean; real_name: string | null; id_card_no_masked: string | null } | null>(null)
const verifyLoading = ref(false)

async function openModal(name: 'post' | 'verify' | 'wantplay') {
  activeModal.value = name
  showModal.value = true
  if (name === 'verify') {
    verifyLoading.value = true
    try {
      const { userApi } = await import('@/api')
      verifyStatus.value = await userApi.realNameStatus()
      // 回填输入框（已实名时输入框虽隐藏，但保持同步）
      if (verifyStatus.value?.verified) {
        verifyName.value = verifyStatus.value.real_name || ''
        // 脱敏号仅展示，不回填输入框
      }
    } catch {
      verifyStatus.value = null
    } finally {
      verifyLoading.value = false
    }
  }
}

function closeModal() {
  showModal.value = false
  activeModal.value = null
}

// -- Post form --
const postTitle = ref('')
const postBody = ref('')
const postTopic = ref('')

async function submitPost() {
  if (!postTitle.value.trim()) {
    showToast('请输入标题')
    return
  }
  try {
    const { communityApi } = await import('@/api')
    await communityApi.create({
      title: postTitle.value,
      content: postBody.value,
      category: postTopic.value || undefined,
    })
    showToast('发布成功 ✨')
    postTitle.value = ''
    postBody.value = ''
    postTopic.value = ''
    closeModal()
  } catch (e: any) {
    showToast(e?.message || '发布失败')
  }
}

// -- Verify form --
const verifyName = ref('')
const verifyId = ref('')
const verifyPhone = ref('')

async function submitVerify() {
  const name = verifyName.value.trim()
  const idNo = verifyId.value.trim().toUpperCase()
  if (!name || !idNo) {
    showToast('请填写真实姓名和身份证号')
    return
  }
  // 前端轻量校验，失败直接提示，避免 400 盲猜
  if (name.length < 2) { showToast('真实姓名至少 2 个字符'); return }
  if (!/^[一-龥A-Za-z·.]+$/.test(name)) { showToast('真实姓名仅支持中文、字母与 · .'); return }
  if (!/^(\d{15}|\d{17}[\dX])$/.test(idNo)) { showToast('身份证号应为 15 或 18 位（末位可为 X）'); return }
  try {
    const { userApi } = await import('@/api')
    const res = await userApi.realName({ real_name: name, id_card_no: idNo })
    // 后端返回已脱敏的实名状态，直接回显
    verifyStatus.value = res as never
    try { await authStore.fetchMe() } catch { /* 忽略 */ }
    showToast('实名认证成功 ✅')
    // 保持弹窗展示已实名态，不清空让笨蛋看清结果；2s 后自动关闭
    setTimeout(() => closeModal(), 1500)
  } catch (e: any) {
    showToast(e?.message || '认证失败')
  }
}

// -- Want Play form --
const wantPlayItem = ref('')
const wantPlayTime = ref('')
const wantPlayCount = ref<number | null>(null)
const wantPlayNote = ref('')

async function submitWantPlay() {
  if (!wantPlayItem.value.trim()) {
    showToast('请输入想体验的项目')
    return
  }
  try {
    const { creationApi } = await import('@/api')
    await creationApi.create({
      title: `我想玩 · ${wantPlayItem.value}`,
      content: wantPlayNote.value || `期望时间：${wantPlayTime.value || '任意'}，期望人数：${wantPlayCount.value || '不限'}`,
      exp_type: '我想玩',
    })
    showToast('心愿已提交 🎉')
    wantPlayItem.value = ''
    wantPlayTime.value = ''
    wantPlayCount.value = null
    wantPlayNote.value = ''
    closeModal()
  } catch (e: any) {
    showToast(e?.message || '提交失败')
  }
}

/* ------------------------------------------------------------------ */
/*  Logo                                                               */
/* ------------------------------------------------------------------ */

const logoSrc = ref('')  // Set to real logo path if available

/* ------------------------------------------------------------------ */
/*  Provide to children                                                */
/* ------------------------------------------------------------------ */

provide('toast', showToast)
provide('showLogin', () => { showLogin.value = true })
provide('hideLogin', () => { showLogin.value = false })
provide('openPage', openPage)
provide('closePage', closePage)
provide('activeTab', activeTab)
provide('openTab', openTab)
provide('openModal', openModal)
provide('closeModal', closeModal)
provide('currentPage', currentPage)
</script>

<style scoped>
/* All H5 styles are in h5.css (imported globally) */
/* Scoped overrides if needed go here */
</style>
