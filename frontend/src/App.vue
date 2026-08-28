<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
// 子路由的 meta.h5 需通过 matched 判断，否则 /h5/creation/:id 等子页面会被判为非 H5 而白屏
const isH5 = computed(() => route.matched.some((r) => (r.meta as any).h5))
</script>

<template>
  <!-- 游客端 H5 -->
  <div v-if="isH5" class="h5-shell">
    <router-view />
  </div>
  <!-- PC 管理端 -->
  <div v-else>
    <div class="app-backdrop" aria-hidden="true"></div>
    <div class="app-console">
      <router-view />
    </div>
  </div>
</template>

<style scoped>
.app-console {
  min-height: 100vh;
}
.h5-shell {
  min-height: 100vh;
  min-height: 100dvh;
}
</style>
