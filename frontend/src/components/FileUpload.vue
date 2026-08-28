<script setup lang="ts">
/** 通用文件上传：本地上传（自动回填 URL）+ 可选 URL 手动输入，图片自动预览 */
import { ref } from 'vue'

import { http } from '@/api/http'

const props = withDefaults(defineProps<{
  modelValue?: string | null
  accept?: string
  label?: string
  placeholder?: string
}>(), {
  modelValue: '',
  accept: 'image/*',
  label: '上传图片/文件',
  placeholder: '或粘贴图片 URL（https://…）',
})

const emit = defineEmits<{ (e: 'update:modelValue', v: string): void }>()

const uploading = ref(false)
const error = ref('')
const inputRef = ref<HTMLInputElement | null>(null)

const isImage = (url: string) => /\.(jpg|jpeg|png|gif|webp)(\?|$)/i.test(url) || /^data:image\//.test(url)

async function pickFile(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (!file) return
  uploading.value = true
  error.value = ''
  const fd = new FormData()
  fd.append('file', file)
  try {
    // 不加手动 Content-Type：浏览器自动携带 multipart boundary，否则后端可能解析失败
    const r = await http.post('/upload', fd)
    const url = (r as any).data?.url ?? (r as any).url
    if (!url) throw new Error('上传失败')
    emit('update:modelValue', url)
  } catch (e: any) {
    error.value = e.message || '上传失败'
  } finally {
    uploading.value = false
    if (inputRef.value) inputRef.value.value = ''
  }
}
</script>

<template>
  <div class="file-upload">
    <div class="file-upload__preview" v-if="modelValue">
      <img v-if="isImage(modelValue)" :src="modelValue" class="file-upload__img" alt="预览" />
      <span v-else class="file-upload__file">📄 {{ modelValue.split('/').pop() }}</span>
      <button type="button" class="file-upload__clear" title="移除" @click="emit('update:modelValue', '')">×</button>
    </div>

    <div class="file-upload__row">
      <input ref="inputRef" type="file" :accept="accept" class="file-upload__native" @change="pickFile" />
      <button type="button" class="glass-btn file-upload__btn" :disabled="uploading" @click="inputRef?.click()">
        {{ uploading ? '上传中…' : '⬆ ' + label }}
      </button>
      <input
        v-if="!modelValue"
        :value="modelValue"
        class="glass-input file-upload__url"
        :placeholder="placeholder"
        @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      />
      <input v-else :value="modelValue" class="glass-input file-upload__url file-upload__url--has" readonly />
    </div>
    <p v-if="error" class="file-upload__error">{{ error }}</p>
  </div>
</template>

<style scoped>
.file-upload { display: flex; flex-direction: column; gap: var(--space-2); }
.file-upload__preview {
  position: relative;
  border-radius: var(--radius-md);
  overflow: hidden;
  border: 1px solid var(--color-border-soft);
  background: rgba(255, 255, 255, 0.7);
}
.file-upload__img { display: block; width: 100%; max-height: 160px; object-fit: cover; }
.file-upload__file { display: block; padding: var(--space-4); font-size: var(--text-sm); }
.file-upload__clear {
  position: absolute; top: 6px; right: 6px;
  width: 24px; height: 24px; border-radius: 50%;
  border: none; background: rgba(0, 0, 0, 0.55); color: #fff;
  cursor: pointer; font-size: 14px; line-height: 1;
}
.file-upload__row { display: flex; gap: var(--space-2); align-items: center; }
.file-upload__native { display: none; }
.file-upload__btn { flex-shrink: 0; padding: 8px 14px; font-size: var(--text-sm); }
.file-upload__url { flex: 1; padding: 8px 14px; font-size: var(--text-sm); }
.file-upload__url--has { opacity: 0.85; }
.file-upload__error { color: var(--color-danger); font-size: var(--text-xs); }
</style>
