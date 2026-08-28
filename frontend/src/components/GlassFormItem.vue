<script setup lang="ts">
/**
 * GlassFormItem - 玻璃拟态表单项组件
 * 配合GlassForm使用，支持验证和布局
 */
import { computed, inject } from 'vue'

const props = withDefaults(defineProps<{
  name: string
  label?: string
  rules?: any[]
  labelWidth?: string
  labelPosition?: 'left' | 'right' | 'top'
  required?: boolean
  error?: string
}>(), {
  labelWidth: '120px',
  labelPosition: 'right',
  required: false,
})

const form = inject('form', {
  values: {},
  errors: {},
  touched: {},
  disabled: false,
  setFieldValue: () => {},
  getFieldValue: () => {},
  validateField: () => {},
})

// 计算错误信息
const errorMessage = computed(() => {
  return props.error || form.errors.value[props.name] || ''
})

// 计算是否必填
const isRequired = computed(() => {
  if (props.required) return true
  return props.rules?.some(rule => rule.required) || false
})

// 计算是否已 touched
const isTouched = computed(() => {
  return form.touched.value[props.name] || false
})

// 计算是否禁用
const isDisabled = computed(() => {
  return form.disabled.value
})
</script>

<template>
  <div
    class="glass-form-item"
    :class="{
      'glass-form-item--error': errorMessage,
      'glass-form-item--disabled': isDisabled,
      [`glass-form-item--${labelPosition}`]: true,
    }"
  >
    <label
      v-if="label"
      class="glass-form-item__label"
      :style="{ width: labelPosition !== 'top' ? labelWidth : undefined }"
    >
      <span v-if="isRequired" class="glass-form-item__required">*</span>
      {{ label }}
    </label>
    <div class="glass-form-item__control">
      <slot />
      <div v-if="errorMessage" class="glass-form-item__error">
        {{ errorMessage }}
      </div>
    </div>
  </div>
</template>

<style scoped>
.glass-form-item {
  display: flex;
  margin-bottom: var(--space-4);
  gap: var(--space-3);
}

.glass-form-item--top {
  flex-direction: column;
}

.glass-form-item--left .glass-form-item__label {
  text-align: left;
}

.glass-form-item--right .glass-form-item__label {
  text-align: right;
}

.glass-form-item__label {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  font-size: var(--text-sm);
  color: var(--color-text);
  font-weight: 500;
  white-space: nowrap;
  min-height: 36px;
}

.glass-form-item--top .glass-form-item__label {
  justify-content: flex-start;
  margin-bottom: var(--space-2);
}

.glass-form-item__required {
  color: var(--color-danger);
  margin-right: var(--space-1);
}

.glass-form-item__control {
  flex: 1;
  min-width: 0;
}

.glass-form-item__error {
  margin-top: var(--space-1);
  font-size: var(--text-xs);
  color: var(--color-danger);
  line-height: 1.4;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .glass-form-item {
    flex-direction: column;
    gap: var(--space-2);
  }

  .glass-form-item__label {
    text-align: left;
    justify-content: flex-start;
  }
}
</style>
