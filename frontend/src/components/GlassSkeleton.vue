<script setup lang="ts">
/**
 * GlassSkeleton - 玻璃拟态骨架屏组件
 * 用于加载状态展示，提升用户体验
 */
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  loading?: boolean
  rows?: number
  avatar?: boolean
  avatarSize?: 'small' | 'medium' | 'large'
  title?: boolean
  titleWidth?: string
  paragraph?: boolean
  animated?: boolean
}>(), {
  loading: true,
  rows: 3,
  avatar: false,
  avatarSize: 'medium',
  title: true,
  titleWidth: '40%',
  paragraph: true,
  animated: true,
})

// 计算头像尺寸
const avatarSizeMap = {
  small: '32px',
  medium: '40px',
  large: '56px',
}

const avatarSizeValue = computed(() => avatarSizeMap[props.avatarSize])
</script>

<template>
  <div
    v-if="loading"
    class="glass-skeleton"
    :class="{ 'glass-skeleton--animated': animated }"
  >
    <!-- 头像和内容区域 -->
    <div v-if="avatar || title || paragraph" class="glass-skeleton__content">
      <!-- 头像 -->
      <div
        v-if="avatar"
        class="glass-skeleton__avatar"
        :style="{ width: avatarSizeValue, height: avatarSizeValue }"
      ></div>

      <div class="glass-skeleton__text">
        <!-- 标题 -->
        <div
          v-if="title"
          class="glass-skeleton__title"
          :style="{ width: titleWidth }"
        ></div>

        <!-- 段落 -->
        <div v-if="paragraph" class="glass-skeleton__paragraph">
          <div
            v-for="i in rows"
            :key="i"
            class="glass-skeleton__row"
            :style="{ width: i === rows ? '60%' : '100%' }"
          ></div>
        </div>
      </div>
    </div>

    <!-- 默认插槽 -->
    <slot v-else />
  </div>

  <slot v-else />
</template>

<style scoped>
.glass-skeleton {
  width: 100%;
  padding: var(--space-4);
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.08);
}

.glass-skeleton__content {
  display: flex;
  gap: var(--space-4);
}

.glass-skeleton__avatar {
  border-radius: 50%;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  flex-shrink: 0;
}

.glass-skeleton__text {
  flex: 1;
  min-width: 0;
}

.glass-skeleton__title {
  height: 16px;
  margin-bottom: var(--space-3);
  border-radius: var(--radius-sm);
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
}

.glass-skeleton__paragraph {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.glass-skeleton__row {
  height: 14px;
  border-radius: var(--radius-sm);
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
}

/* 动画效果 */
.glass-skeleton--animated .glass-skeleton__avatar,
.glass-skeleton--animated .glass-skeleton__title,
.glass-skeleton--animated .glass-skeleton__row {
  animation: skeleton-loading 1.5s ease-in-out infinite;
}

@keyframes skeleton-loading {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .glass-skeleton {
    padding: var(--space-3);
  }

  .glass-skeleton__content {
    gap: var(--space-3);
  }
}
</style>
