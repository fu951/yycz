<script setup lang="ts">
/** PC 管理端入口：登录 + 按角色进入工作台（独立于移动端，参考样例登录卡风格） */
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { authApi } from '@/api'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()

const phone = ref('')
const code = ref('123456')
const logging = ref(false)
const error = ref('')

const ROLE_META: Record<string, { label: string; icon: string; path: string; desc: string }> = {
  scenic: { label: '景区端', icon: '▦', path: '/console/scenic', desc: '资源管理 · 需求认领 · 方案审核 · 场次排期 · 经营数据' },
  creator: { label: '创作者端', icon: '✎', path: '/console/creator', desc: '机会大厅 · 方案投稿 · 我的项目 · 收入结算' },
  operator: { label: '运营方端', icon: '◫', path: '/console/operator', desc: '项目承接 · 现场运营 · 凭证核销 · 收入结算' },
  platform: { label: '系统后台', icon: '▣', path: '/system', desc: '审核中心 · 用户管理 · 交易 · 项目 · 财务结算 · 合同 · 存证' },
}

const entries = computed(() =>
  auth.roles.filter((r) => ROLE_META[r]).map((r) => ROLE_META[r]),
)

async function login() {
  error.value = ''
  if (!phone.value.trim()) return (error.value = '请输入手机号')
  logging.value = true
  try {
    await auth.login(phone.value.trim(), code.value.trim())
  } catch (e: any) {
    error.value = e.message
  } finally {
    logging.value = false
  }
}

function enter(path: string) {
  router.push(path)
}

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
  <div class="console">
    <!-- 品牌区 -->
    <div class="console__brand">
      <div class="brand-card glass-strong">
        <div class="brand-card__logo">游愿</div>
        <h1 class="brand-card__title">智慧文旅管理端</h1>
        <p class="brand-card__desc">一个平台 · 多个角色 · 不同工作台</p>
        <ul class="brand-card__list">
          <li>景区开放资源，认领游客真实需求</li>
          <li>创作者提交方案，运营方承接落地</li>
          <li>平台统一审核、准入、结算与存证</li>
        </ul>
      </div>
    </div>

    <!-- 右侧：登录 / 工作台入口 -->
    <div class="console__panel">
      <!-- 未登录：登录卡 -->
      <div v-if="!auth.isLoggedIn" class="login-card glass-strong">
        <h2 class="login-card__heading">管理端登录</h2>
        <p class="login-card__sub">使用已授权的管理账号登录</p>
        <form class="login-card__form" @submit.prevent="login">
          <input v-model="phone" class="glass-input" placeholder="手机号" />
          <input v-model="code" class="glass-input" placeholder="验证码（开发固定 123456）" />
          <button class="glass-btn glass-btn--primary login-card__btn" :disabled="logging" type="submit">
            {{ logging ? '登录中…' : '登 录' }}
          </button>
          <p v-if="error" class="login-card__error">{{ error }}</p>
        </form>
      </div>

      <!-- 已登录：角色工作台入口 -->
      <div v-else class="console__entries">
        <div class="console__welcome">
          <div class="console__welcome-name">{{ auth.user?.nickname }}</div>
          <div class="console__welcome-phone text-secondary">{{ auth.user?.phone }}</div>
          <button class="glass-btn glass-btn--sm console__logout" @click="doLogout()">退出登录</button>
        </div>
        <p class="console__entries-title">选择工作台</p>
        <div class="entry-grid">
          <div
            v-for="e in entries"
            :key="e.label"
            class="entry-card glass-card glass-card--hover"
            @click="enter(e.path)"
          >
            <div class="entry-card__icon">{{ e.icon }}</div>
            <div class="entry-card__body">
              <div class="entry-card__label">{{ e.label }}</div>
              <div class="entry-card__desc">{{ e.desc }}</div>
            </div>
            <div class="entry-card__arrow">›</div>
          </div>
        </div>
        <p v-if="!entries.length" class="console__none text-secondary">
          当前账号暂无管理角色，请联系平台管理员授权
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.console {
  max-width: var(--console-max-width);
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  gap: var(--space-10);
  align-items: center;
  min-height: calc(100vh - 64px);
}

/* 品牌区 */
.brand-card { padding: var(--space-10); display: flex; flex-direction: column; gap: var(--space-4); }
.brand-card__logo {
  font-size: 40px;
  font-weight: 800;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.brand-card__title { font-size: var(--text-2xl); font-weight: 700; }
.brand-card__desc { font-size: var(--text-md); color: var(--color-text-secondary); }
.brand-card__list { list-style: none; display: flex; flex-direction: column; gap: var(--space-3); margin-top: var(--space-2); }
.brand-card__list li {
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.7);
  font-size: var(--text-sm);
  color: var(--color-text-secondary);
  box-shadow: var(--shadow-input);
}

/* 登录卡（参考样例风格） */
.login-card { padding: var(--space-8) var(--space-8); display: flex; flex-direction: column; gap: var(--space-4); }
.login-card__heading { text-align: center; font-weight: 800; font-size: var(--text-2xl); color: var(--color-primary); }
.login-card__sub { text-align: center; font-size: var(--text-sm); color: var(--color-text-secondary); }
.login-card__form { display: flex; flex-direction: column; gap: var(--space-3); margin-top: var(--space-4); }
.login-card__btn { margin-top: var(--space-2); padding-block: 16px; border-radius: var(--radius-lg); }
.login-card__error { color: var(--color-danger); font-size: var(--text-sm); text-align: center; }

/* 工作台入口 */
.console__entries { display: flex; flex-direction: column; gap: var(--space-5); }
.console__welcome {
  display: flex; align-items: center; gap: var(--space-3);
  padding: var(--space-4) var(--space-5);
  border-radius: var(--radius-xl);
  background: rgba(255, 255, 255, 0.8);
  box-shadow: var(--shadow-fluent);
}
.console__welcome-name { font-size: var(--text-lg); font-weight: 700; flex: 1; }
.console__logout { padding: 8px 16px; font-size: var(--text-sm); }
.console__entries-title { font-size: var(--text-md); font-weight: var(--font-weight-semibold); color: var(--color-text-secondary); }
.entry-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: var(--space-4); }
.entry-card {
  display: flex; align-items: center; gap: var(--space-3);
  padding: var(--space-5); cursor: pointer;
}
.entry-card__icon {
  width: 52px; height: 52px; flex-shrink: 0;
  display: grid; place-content: center;
  font-size: 24px; color: #fff;
  border-radius: var(--radius-lg);
  background: linear-gradient(45deg, rgb(16, 137, 211) 0%, rgb(18, 177, 209) 100%);
  box-shadow: rgba(133, 189, 215, 0.878) 0px 12px 14px -8px;
}
.entry-card__body { flex: 1; }
.entry-card__label { font-size: var(--text-md); font-weight: 700; margin-bottom: 4px; }
.entry-card__desc { font-size: var(--text-xs); color: var(--color-text-secondary); line-height: 1.6; }
.entry-card__arrow { color: var(--color-text-disabled); font-size: 20px; }
.console__none { text-align: center; padding: var(--space-8); }

.glass-btn--sm { padding: 8px 16px; font-size: var(--text-sm); }

@media (max-width: 860px) {
  .console { grid-template-columns: 1fr; padding: var(--space-6); }
  .entry-grid { grid-template-columns: 1fr; }
}
</style>
