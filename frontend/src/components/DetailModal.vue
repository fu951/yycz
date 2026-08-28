<script setup lang="ts">
/** 通用详情弹层：标题 + 内容区（slot），点击遮罩/关闭按钮退出 */
withDefaults(defineProps<{
  title: string
  visible: boolean
  width?: string
}>(), { width: '520px' })

const emit = defineEmits<{ (e: 'close'): void }>()
</script>

<template>
  <Teleport to="body">
    <div v-if="visible" class="modal-mask" @click.self="emit('close')">
      <div class="modal" :style="{ maxWidth: width }">
        <header class="modal__head">
          <h3 class="modal__title">{{ title }}</h3>
          <button class="modal__close" @click="emit('close')">×</button>
        </header>
        <div class="modal__body">
          <slot />
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.modal-mask {
  position: fixed;
  inset: 0;
  z-index: 200;
  display: grid;
  place-items: center;
  background: rgba(0, 0, 0, 0.4);
  padding: var(--space-6);
}
.modal {
  width: 100%;
  max-height: 82vh;
  display: flex;
  flex-direction: column;
  border-radius: var(--radius-lg);
  background: #ffffff;
  border: 1px solid var(--glass-border);
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.18);
  overflow: hidden;
  animation: modalIn var(--dur-normal) var(--ease-fluent);
}
@keyframes modalIn {
  from { opacity: 0; transform: translateY(16px) scale(0.97); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
.modal__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--color-border);
  background: #faf9f8;
}
.modal__title { font-size: var(--text-md); font-weight: 700; }
.modal__close {
  width: 30px; height: 30px; border-radius: 50%;
  border: none; background: rgba(120, 120, 130, 0.12);
  color: var(--color-text-secondary); font-size: 18px; cursor: pointer;
}
.modal__close:hover { background: rgba(120, 120, 130, 0.25); }
.modal__body { padding: var(--space-5); overflow-y: auto; display: flex; flex-direction: column; gap: var(--space-3); }
</style>
