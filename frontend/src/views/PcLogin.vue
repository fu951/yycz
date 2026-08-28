<script setup lang="ts">
/** PC 管理端独立登录页：与游客端登录分离，PC 背景图，登录后按角色进入对应后台 */
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { authApi } from '@/api'
import { useAuthStore } from '@/stores/auth'
import { roleHome } from '@/router'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const phone = ref('')
const code = ref('123456')
const loading = ref(false)
const error = ref('')

const canSubmit = computed(() => /^1\d{10}$/.test(phone.value) && code.value.length >= 4)

async function submit() {
  if (!canSubmit.value || loading.value) return
  loading.value = true
  error.value = ''
  try {
    await auth.login(phone.value.trim(), code.value.trim())
    // 后台账号按角色进入对应端；redirect 仅对具备权限的账号生效
    const redirect = route.query.redirect as string | undefined
    const target = redirect && /^\/(console|system)/.test(redirect) ? redirect : roleHome(auth.roles)
    router.push(target)
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="pc-login">
    <div class="pc-login__card">
      <div class="pc-login__brand">
        <span class="pc-login__logo">游愿</span>
        <span class="pc-login__sub">管理端 · PC 登录</span>
      </div>
      <h1 class="pc-login__title">后台管理登录</h1>
      <p class="pc-login__desc">系统管理员 / 景区管理员 / 创作者 / 运营方</p>

      <form class="pc-login__form" @submit.prevent="submit">
        <input v-model="phone" class="glass-input" type="tel" maxlength="11" placeholder="手机号" />
        <input v-model="code" class="glass-input" type="text" maxlength="6" placeholder="验证码（开发环境：123456）" />
        <div v-if="error" class="pc-login__error">{{ error }}</div>
        <button class="glass-btn glass-btn--primary pc-login__btn" :class="{ 'glass-btn--disabled': !canSubmit || loading }" type="submit">
          {{ loading ? '登录中…' : '登录后台' }}
        </button>
      </form>
      <p class="pc-login__tip">各端账号独立：系统管理员进入系统后台，景区/创作者/运营方进入对应工作台</p>
    </div>
  </div>
</template>

<style scoped>
.pc-login {
  min-height: 100vh;
  background: #f5f5f5;
  display: grid;
  place-items: center;
  position: relative;
}
.pc-login__card {
  position: relative;
  width: 100%;
  max-width: 420px;
  padding: var(--space-10) var(--space-8);
  border-radius: var(--radius-lg);
  background: #ffffff;
  border: 1px solid #e1dfdd;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.10);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  animation: cardIn var(--dur-normal) var(--ease-fluent);
}
@keyframes cardIn {
  from { opacity: 0; transform: translateY(18px); }
  to { opacity: 1; transform: translateY(0); }
}
.pc-login__brand { display: flex; align-items: baseline; gap: var(--space-3); }
.pc-login__logo {
  font-size: 26px; font-weight: 800;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.pc-login__sub { font-size: var(--text-xs); color: var(--color-text-secondary); }
.pc-login__title { font-size: var(--text-xl); font-weight: 800; color: var(--color-primary); }
.pc-login__desc { font-size: var(--text-sm); color: var(--color-text-secondary); }
.pc-login__form { display: flex; flex-direction: column; gap: var(--space-3); margin-top: var(--space-2); }
.pc-login__btn { padding-block: 14px; margin-top: var(--space-2); }
.pc-login__error { color: var(--color-danger); font-size: var(--text-sm); text-align: center; }
.pc-login__tip { font-size: var(--text-xs); color: var(--color-text-disabled); text-align: center; line-height: 1.7; }
</style>
