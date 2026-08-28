<script setup lang="ts">
/** 403：账号无权访问该端页面 */
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
</script>

<template>
  <div class="forbidden">
    <div class="forbidden__card glass-strong">
      <div class="forbidden__icon">⛔</div>
      <h1 class="forbidden__title">无权访问</h1>
      <p class="forbidden__desc">
        当前账号（{{ auth.user?.phone || '未登录' }}）没有访问该页面的权限。<br />
        各端页面相互隔离：游客端 / 景区端 / 创作者端 / 运营方端 / 系统后台仅限对应角色进入。
      </p>
      <RouterLink to="/" class="glass-btn glass-btn--primary forbidden__btn">返回游客端首页</RouterLink>
    </div>
  </div>
</template>

<style scoped>
.forbidden {
  min-height: 100vh;
  display: grid;
  place-content: center;
  padding: var(--space-6);
}
.forbidden__card {
  max-width: 460px;
  padding: var(--space-10);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-4);
  text-align: center;
}
.forbidden__icon { font-size: 56px; }
.forbidden__title { font-size: var(--text-2xl); font-weight: 800; color: var(--color-danger); }
.forbidden__desc { font-size: var(--text-sm); color: var(--color-text-secondary); line-height: 1.8; }
.forbidden__btn { text-decoration: none; margin-top: var(--space-2); }
</style>
