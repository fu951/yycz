<script setup lang="ts">
/**
 * GlassForm - 玻璃拟态表单组件
 * 支持验证、联动、动态字段
 */
import { computed, provide, ref, watch } from 'vue'

export interface FormRule {
  required?: boolean
  message?: string
  min?: number
  max?: number
  pattern?: RegExp
  validator?: (value: any) => boolean | string
}

export interface FormField {
  name: string
  label?: string
  rules?: FormRule[]
  dependencies?: string[]
}

const props = withDefaults(defineProps<{
  modelValue?: Record<string, any>
  fields?: FormField[]
  labelWidth?: string
  labelPosition?: 'left' | 'right' | 'top'
  disabled?: boolean
  loading?: boolean
}>(), {
  modelValue: () => ({}),
  fields: () => [],
  labelWidth: '120px',
  labelPosition: 'right',
  disabled: false,
  loading: false,
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: Record<string, any>): void
  (e: 'validate', valid: boolean): void
  (e: 'submit'): void
}>()

// 表单状态
const formValues = ref<Record<string, any>>({ ...props.modelValue })
const errors = ref<Record<string, string>>({})
const touched = ref<Record<string, boolean>>({})

// 监听外部值变化
watch(() => props.modelValue, (val) => {
  formValues.value = { ...val }
}, { deep: true })

// 监听内部值变化
watch(formValues, (val) => {
  emit('update:modelValue', { ...val })
}, { deep: true })

// 验证单个字段
function validateField(fieldName: string): boolean {
  const field = props.fields.find(f => f.name === fieldName)
  if (!field || !field.rules) {
    delete errors.value[fieldName]
    return true
  }

  const value = formValues.value[fieldName]
  let error = ''

  for (const rule of field.rules) {
    if (rule.required && (value === undefined || value === null || value === '')) {
      error = rule.message || `${field.label || fieldName}不能为空`
      break
    }

    if (rule.min !== undefined && typeof value === 'string' && value.length < rule.min) {
      error = rule.message || `${field.label || fieldName}长度不能小于${rule.min}`
      break
    }

    if (rule.max !== undefined && typeof value === 'string' && value.length > rule.max) {
      error = rule.message || `${field.label || fieldName}长度不能大于${rule.max}`
      break
    }

    if (rule.pattern && typeof value === 'string' && !rule.pattern.test(value)) {
      error = rule.message || `${field.label || fieldName}格式不正确`
      break
    }

    if (rule.validator) {
      const result = rule.validator(value)
      if (result !== true) {
        error = typeof result === 'string' ? result : rule.message || `${field.label || fieldName}验证失败`
        break
      }
    }
  }

  if (error) {
    errors.value[fieldName] = error
  } else {
    delete errors.value[fieldName]
  }

  return !error
}

// 验证所有字段
function validate(): boolean {
  let valid = true

  for (const field of props.fields) {
    if (!validateField(field.name)) {
      valid = false
    }
  }

  emit('validate', valid)
  return valid
}

// 设置字段值
function setFieldValue(name: string, value: any) {
  formValues.value[name] = value
  touched.value[name] = true
}

// 获取字段值
function getFieldValue(name: string) {
  return formValues.value[name]
}

// 重置表单
function resetFields() {
  formValues.value = {}
  errors.value = {}
  touched.value = {}
}

// 重置验证
function resetValidate() {
  errors.value = {}
}

// 提交表单
function handleSubmit() {
  if (validate()) {
    emit('submit')
  }
}

// 暴露方法
defineExpose({
  validate,
  resetFields,
  resetValidate,
  setFieldValue,
  getFieldValue,
})

// 提供给子组件
provide('form', {
  values: formValues,
  errors,
  touched,
  disabled: computed(() => props.disabled),
  setFieldValue,
  getFieldValue,
  validateField,
})
</script>

<template>
  <form
    class="glass-form"
    :class="{ 'glass-form--loading': loading }"
    @submit.prevent="handleSubmit"
  >
    <slot />
  </form>
</template>

<style scoped>
.glass-form {
  width: 100%;
  position: relative;
}

.glass-form--loading {
  opacity: 0.7;
  pointer-events: none;
}
</style>
