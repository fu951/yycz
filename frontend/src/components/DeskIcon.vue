<script setup lang="ts">
/** 桌面线性图标（Feather/Lucide 风格，stroke 线性） */
withDefaults(defineProps<{
  paths: string[]
  size?: number
}>(), { size: 26 })
</script>

<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-linejoin="round"
  >
    <path v-for="(p, i) in paths" :key="i" :d="p" />
  </svg>
</template>
