<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { scenicApi, projectApi } from '@/api'

const router = useRouter()
const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))

/* ---------- Filter chips ---------- */
interface Chip { key: string; label: string }
const chips: Chip[] = [
  { key: 'all', label: '全部' },
  { key: 'scenic', label: '景区' },
  { key: 'play', label: '玩法' },
  { key: 'project', label: '共创项目' },
  { key: 'food', label: '美食' },
  { key: 'hotel', label: '住宿' },
]
const activeChip = ref('all')

/* ---------- Card data ---------- */
interface DiscoverCard {
  id: number
  name: string
  tag: string
  rating: string
  price: string
  type: string
  gradient: string
  image_url?: string | null
}

const mockCards: DiscoverCard[] = [
  { id: 1, name: '石林风景区', tag: '5A景区', rating: '★ 4.8', price: '¥130起', type: 'scenic', gradient: 'linear-gradient(135deg, #7C3AED, #3B82F6)' },
  { id: 2, name: '白族扎染体验', tag: '特色玩法', rating: '周城村', price: '¥88', type: 'play', gradient: 'linear-gradient(135deg, #FCE7F3, #FEF3C7)' },
  { id: 3, name: '东巴文体验工坊', tag: '共创中', rating: '128人支持', price: '内测中', type: 'project', gradient: 'linear-gradient(135deg, #DBEAFE, #DDD6FE)' },
  { id: 4, name: '虎跳峡徒步', tag: '户外', rating: '★ 4.9', price: '¥268', type: 'play', gradient: 'linear-gradient(135deg, #D1FAE5, #FCE7F3)' },
]

const cards = ref<DiscoverCard[]>(mockCards)
const loading = ref(false)

/* ---------- Fetch data ---------- */
async function fetchCards() {
  loading.value = true
  try {
    const [scenicRes, projectRes] = await Promise.allSettled([
      scenicApi.list({ page_size: 20 }),
      projectApi.list({ page_size: 20 }),
    ])

    const merged: DiscoverCard[] = []

    if (scenicRes.status === 'fulfilled' && scenicRes.value?.items) {
      for (const s of scenicRes.value.items) {
        merged.push({
          id: s.id,
          name: s.name ?? '景区',
          tag: '5A景区',
          rating: '★ 4.8',
          price: s.ticket_info || '免费',
          type: 'scenic',
          gradient: 'linear-gradient(135deg, #7C3AED, #3B82F6)',
          image_url: s.cover_url,
        })
      }
    }

    if (projectRes.status === 'fulfilled' && projectRes.value?.items) {
      for (const p of projectRes.value.items) {
        merged.push({
          id: p.id,
          name: p.title ?? '共创项目',
          tag: p.status === 'beta' ? '内测中' : p.status === 'operating' ? '已上线' : '共创中',
          rating: `${p.target_users || '不限'}`,
          price: p.price ? `¥${p.price}` : '免费',
          type: 'project',
          gradient: 'linear-gradient(135deg, #DBEAFE, #DDD6FE)',
        })
      }
    }

    if (merged.length > 0) {
      cards.value = merged
    }
  } catch {
    // keep mock data on failure
  } finally {
    loading.value = false
  }
}

onMounted(fetchCards)

/* ---------- Filtered list ---------- */
const filteredCards = computed(() => {
  if (activeChip.value === 'all') return cards.value
  return cards.value.filter((c) => c.type === activeChip.value)
})

/* ---------- Navigation ---------- */
function onCardClick(card: DiscoverCard) {
  if (card.type === 'scenic') {
    router.push(`/h5/scenic/${card.id}`)
  } else if (card.type === 'project') {
    router.push(`/h5/project/${card.id}`)
  } else {
    router.push(`/h5/scenic/${card.id}`)
  }
}

function goBack() {
  router.back()
}
</script>

<template>
  <div class="h5-page active h5-discover-page">
    <!-- Page top -->
    <div class="h5-page-top">
      <button class="back" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="15 18 9 12 15 6" />
        </svg>
      </button>
      <span class="pt-title">发现</span>
    </div>

    <!-- Scrollable body -->
    <div class="h5-page-body h5-discover-body">
      <!-- Filter chips -->
      <div class="h5-filter-row">
        <button
          v-for="chip in chips"
          :key="chip.key"
          class="f-chip"
          :class="{ active: activeChip === chip.key }"
          @click="activeChip = chip.key"
        >
          {{ chip.label }}
        </button>
      </div>

      <!-- Loading skeleton -->
      <div v-if="loading && filteredCards.length === 0" class="h5-disc-grid">
        <div v-for="n in 4" :key="n" class="h5-disc-card h5-disc-skeleton">
          <div class="dc-img" style="opacity:.4"></div>
          <div class="dc-body">
            <div style="height:14px;width:70%;background:var(--h5-surface-2);border-radius:6px;margin-bottom:6px"></div>
            <div style="height:11px;width:50%;background:var(--h5-surface-2);border-radius:6px"></div>
          </div>
        </div>
      </div>

      <!-- Card grid -->
      <div v-else class="h5-disc-grid">
        <div
          v-for="card in filteredCards"
          :key="card.id"
          class="h5-disc-card"
          @click="onCardClick(card)"
        >
          <!-- Image area with gradient & tag -->
          <div class="dc-img" :style="{ background: card.gradient }">
            <img v-if="card.image_url" :src="card.image_url" :alt="card.name" class="dc-img-real" />
            <span class="dc-tag">{{ card.tag }}</span>
            <!-- placeholder icon -->
            <svg v-if="!card.image_url" class="dc-icon" viewBox="0 0 24 24" fill="none" stroke="rgba(255,255,255,.6)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="3" width="18" height="18" rx="3" />
              <circle cx="8.5" cy="8.5" r="1.5" />
              <path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21" />
            </svg>
          </div>
          <!-- Body -->
          <div class="dc-body">
            <div class="dc-name">{{ card.name }}</div>
            <div class="dc-meta">
              <span>{{ card.rating }}</span>
              <span class="dc-price">{{ card.price }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty state -->
      <div v-if="!loading && filteredCards.length === 0" class="h5-disc-empty">
        <svg viewBox="0 0 24 24" fill="none" stroke="var(--h5-dim)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="width:48px;height:48px;margin-bottom:12px">
          <circle cx="11" cy="11" r="8" />
          <path d="m21 21-4.35-4.35" />
        </svg>
        <div class="empty-text">暂无相关内容</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.h5-discover-page {
  transform: translateX(0);
}

.h5-discover-body {
  padding-top: calc(env(safe-area-inset-top) + 64px);
}

/* Image area positioning */
.h5-disc-card .dc-img {
  position: relative;
  display: grid;
  place-items: center;
}

.h5-disc-card .dc-img-real {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.h5-disc-card .dc-icon {
  width: 36px;
  height: 36px;
  opacity: .5;
}

/* Price color accent */
.dc-price {
  color: var(--h5-pink);
  font-weight: 700;
}

/* Empty state */
.h5-disc-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 48px 0;
}
.empty-text {
  font-size: 14px;
  color: var(--h5-dim);
  font-weight: 600;
}
</style>
