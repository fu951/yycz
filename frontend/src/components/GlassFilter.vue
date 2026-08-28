<script setup lang="ts">
/**
 * GlassFilter - 玻璃拟态筛选组件
 * 支持多条件筛选、筛选项分组
 */
import { computed, ref } from 'vue'

export interface FilterOption {
  label: string
  value: any
  icon?: string
  count?: number
  disabled?: boolean
}

export interface FilterGroup {
  label: string
  options: FilterOption[]
  multiple?: boolean
  collapsible?: boolean
}

const props = withDefaults(defineProps<{
  groups: FilterGroup[]
  modelValue?: Record<string, any>
  showReset?: boolean
  layout?: 'horizontal' | 'vertical' | 'grid'
  maxTags?: number
}>(), {
  modelValue: () => ({}),
  showReset: true,
  layout: 'vertical',
  maxTags: 5,
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: Record<string, any>): void
  (e: 'change', filters: Record<string, any>): void
  (e: 'reset'): void
}>()

// 筛选值
const filterValues = ref<Record<string, any>>({ ...props.modelValue })

// 展开状态
const expandedGroups = ref<Record<string, boolean>>({})

// 初始化展开状态
props.groups.forEach(group => {
  expandedGroups.value[group.label] = true
})

// 切换分组展开状态
function toggleGroup(label: string) {
  expandedGroups.value[label] = !expandedGroups.value[label]
}

// 选择筛选项
function selectOption(groupLabel: string, option: FilterOption, multiple: boolean = false) {
  if (option.disabled) return
  
  if (multiple) {
    // 多选模式
    if (!Array.isArray(filterValues.value[groupLabel])) {
      filterValues.value[groupLabel] = []
    }
    
    const index = filterValues.value[groupLabel].indexOf(option.value)
    if (index > -1) {
      filterValues.value[groupLabel].splice(index, 1)
    } else {
      filterValues.value[groupLabel].push(option.value)
    }
  } else {
    // 单选模式
    if (filterValues.value[groupLabel] === option.value) {
      filterValues.value[groupLabel] = undefined
    } else {
      filterValues.value[groupLabel] = option.value
    }
  }
  
  emitUpdate()
}

// 检查选项是否选中
function isSelected(groupLabel: string, optionValue: any): boolean {
  const value = filterValues.value[groupLabel]
  
  if (Array.isArray(value)) {
    return value.includes(optionValue)
  }
  
  return value === optionValue
}

// 重置筛选
function handleReset() {
  filterValues.value = {}
  emitUpdate()
  emit('reset')
}

// 发送更新
function emitUpdate() {
  emit('update:modelValue', { ...filterValues.value })
  emit('change', { ...filterValues.value })
}

// 获取已选中的筛选项
const selectedTags = computed(() => {
  const tags: { group: string; option: FilterOption }[] = []
  
  props.groups.forEach(group => {
    const value = filterValues.value[group.label]
    
    if (value === undefined) return
    
    if (Array.isArray(value)) {
      value.forEach(v => {
        const option = group.options.find(o => o.value === v)
        if (option) {
          tags.push({ group: group.label, option })
        }
      })
    } else {
      const option = group.options.find(o => o.value === value)
      if (option) {
        tags.push({ group: group.label, option })
      }
    }
  })
  
  return tags
})

// 是否有选中的筛选项
const hasSelected = computed(() => selectedTags.value.length > 0)

// 移除单个筛选项
function removeTag(group: string, optionValue: any) {
  const value = filterValues.value[group]
  
  if (Array.isArray(value)) {
    const index = value.indexOf(optionValue)
    if (index > -1) {
      value.splice(index, 1)
    }
  } else {
    filterValues.value[group] = undefined
  }
  
  emitUpdate()
}
</script>

<template>
  <div class="glass-filter" :class="`glass-filter--${layout}`">
    <!-- 筛选标签 -->
    <div v-if="hasSelected" class="glass-filter__tags">
      <span class="glass-filter__tags-label">已选：</span>
      <div class="glass-filter__tags-list">
        <span
          v-for="tag in selectedTags.slice(0, maxTags)"
          :key="`${tag.group}-${tag.option.value}`"
          class="glass-filter__tag"
        >
          {{ tag.option.label }}
          <button class="glass-filter__tag-remove" @click="removeTag(tag.group, tag.option.value)">
            <svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M18 6L6 18M6 6l12 12" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </span>
        <span v-if="selectedTags.length > maxTags" class="glass-filter__tag glass-filter__tag--more">
          +{{ selectedTags.length - maxTags }}
        </span>
      </div>
      
      <button v-if="showReset" class="glass-filter__reset" @click="handleReset">
        重置
      </button>
    </div>

    <!-- 筛选分组 -->
    <div class="glass-filter__groups">
      <div
        v-for="group in groups"
        :key="group.label"
        class="glass-filter__group"
      >
        <div
          class="glass-filter__group-header"
          @click="group.collapsible && toggleGroup(group.label)"
        >
          <span class="glass-filter__group-label">{{ group.label }}</span>
          <svg
            v-if="group.collapsible"
            class="glass-filter__group-icon"
            :class="{ 'glass-filter__group-icon--collapsed': !expandedGroups[group.label] }"
            viewBox="0 0 24 24"
            width="16"
            height="16"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
          >
            <path d="M6 9l6 6 6-6" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        
        <Transition name="glass-filter-expand">
          <div v-if="expandedGroups[group.label]" class="glass-filter__options">
            <button
              v-for="option in group.options"
              :key="option.value"
              class="glass-filter__option"
              :class="{
                'glass-filter__option--selected': isSelected(group.label, option.value),
                'glass-filter__option--disabled': option.disabled,
              }"
              :disabled="option.disabled"
              @click="selectOption(group.label, option, group.multiple)"
            >
              <span v-if="option.icon" class="glass-filter__option-icon">{{ option.icon }}</span>
              <span class="glass-filter__option-label">{{ option.label }}</span>
              <span v-if="option.count !== undefined" class="glass-filter__option-count">{{ option.count }}</span>
            </button>
          </div>
        </Transition>
      </div>
    </div>
  </div>
</template>

<style scoped>
.glass-filter {
  width: 100%;
}

/* 筛选标签 */
.glass-filter__tags {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-4);
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  margin-bottom: var(--space-3);
  flex-wrap: wrap;
}

.glass-filter__tags-label {
  font-size: var(--text-xs);
  color: var(--color-text-secondary);
  white-space: nowrap;
}

.glass-filter__tags-list {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
  flex: 1;
}

.glass-filter__tag {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-1) var(--space-2);
  background: rgba(16, 137, 211, 0.1);
  color: var(--color-primary);
  border-radius: var(--radius-pill);
  font-size: var(--text-xs);
}

.glass-filter__tag--more {
  background: rgba(120, 120, 130, 0.1);
  color: var(--color-text-secondary);
}

.glass-filter__tag-remove {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 14px;
  height: 14px;
  border: none;
  background: transparent;
  color: inherit;
  cursor: pointer;
  border-radius: 50%;
  transition: background 0.2s ease;
}

.glass-filter__tag-remove:hover {
  background: rgba(16, 137, 211, 0.2);
}

.glass-filter__reset {
  border: none;
  background: none;
  font-size: var(--text-xs);
  color: var(--color-text-secondary);
  cursor: pointer;
  white-space: nowrap;
}

.glass-filter__reset:hover {
  color: var(--color-primary);
}

/* 筛选分组 */
.glass-filter__groups {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.glass-filter__group {
  background: linear-gradient(0deg, rgba(255, 255, 255, 0.95) 0%, rgba(244, 247, 251, 0.88) 100%);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.glass-filter__group-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3) var(--space-4);
  background: rgba(255, 255, 255, 0.5);
  border-bottom: 1px solid var(--color-border);
  cursor: pointer;
}

.glass-filter__group-label {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--color-text);
}

.glass-filter__group-icon {
  color: var(--color-text-secondary);
  transition: transform 0.2s ease;
}

.glass-filter__group-icon--collapsed {
  transform: rotate(-90deg);
}

.glass-filter__options {
  padding: var(--space-3);
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.glass-filter__option {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: rgba(255, 255, 255, 0.8);
  color: var(--color-text);
  font-size: var(--text-sm);
  cursor: pointer;
  transition: all 0.2s ease;
}

.glass-filter__option:hover:not(.glass-filter__option--disabled) {
  border-color: var(--color-primary);
  color: var(--color-primary);
}

.glass-filter__option--selected {
  background: var(--color-primary);
  color: white;
  border-color: var(--color-primary);
}

.glass-filter__option--disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.glass-filter__option-icon {
  font-size: 14px;
}

.glass-filter__option-count {
  font-size: var(--text-xs);
  color: var(--color-text-secondary);
}

.glass-filter__option--selected .glass-filter__option-count {
  color: rgba(255, 255, 255, 0.8);
}

/* 动画 */
.glass-filter-expand-enter-active,
.glass-filter-expand-leave-active {
  transition: all 0.2s ease;
  overflow: hidden;
}

.glass-filter-expand-enter-from,
.glass-filter-expand-leave-to {
  opacity: 0;
  max-height: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .glass-filter--horizontal .glass-filter__groups {
    flex-direction: column;
  }
  
  .glass-filter--grid .glass-filter__options {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
  }
}

/* 深色模式 */
[data-theme="dark"] .glass-filter__tags,
[data-theme="dark"] .glass-filter__group {
  background: linear-gradient(0deg, rgba(32, 32, 36, 0.95) 0%, rgba(40, 40, 44, 0.88) 100%);
  border-color: rgba(255, 255, 255, 0.14);
}

[data-theme="dark"] .glass-filter__group-header {
  background: rgba(40, 40, 44, 0.5);
}

[data-theme="dark"] .glass-filter__option {
  background: rgba(40, 40, 44, 0.8);
  border-color: rgba(255, 255, 255, 0.12);
}

[data-theme="dark"] .glass-filter__option:hover:not(.glass-filter__option--disabled) {
  background: rgba(16, 137, 211, 0.1);
}

[data-theme="dark"] .glass-filter__option--selected {
  background: var(--color-primary);
}

[data-theme="dark"] .glass-filter__tag {
  background: rgba(16, 137, 211, 0.2);
}
</style>
