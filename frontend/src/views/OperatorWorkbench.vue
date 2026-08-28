<script setup lang="ts">
/** 运营方端工作台：认证、项目承接、运营项目、现场核销、结算 */
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { operatorApi, tradeApi } from '@/api'
import FileUpload from '@/components/FileUpload.vue'
import Pagination from '@/components/Pagination.vue'
import { PROJECT_STATUS_LABEL } from '@/types'

const router = useRouter()
const active = ref('opportunities')
const loading = ref(false)
const message = ref('')

const tabs = [
  { key: 'opportunities', label: '项目承接', icon: '◎' },
  { key: 'mine', label: '运营项目', icon: '◫' },
  { key: 'verify', label: '现场核销', icon: '✓' },
  { key: 'settlements', label: '结算', icon: '¥' },
  { key: 'auth', label: '认证', icon: '☑' },
]

const opportunities = ref<any[]>([])
const myProjects = ref<any[]>([])
const settlements = ref<any[]>([])
const authInfo = ref<any>(null)

const ticketNo = ref('')
const verifyMsg = ref('')
const verifyResult = ref('')

const authForm = ref({ org_name: '', scope: '', contact: '', file_url: '' })

async function loadOpportunities() {
  loading.value = true
  try {
    opportunities.value = await operatorApi.opportunities()
  } finally {
    loading.value = false
  }
}

async function loadMine() {
  loading.value = true
  try {
    myProjects.value = await operatorApi.myProjects()
  } finally {
    loading.value = false
  }
}

async function loadSettlements() {
  settlements.value = await operatorApi.mySettlements()
}

async function loadAuth() {
  authInfo.value = await operatorApi.auth()
}

function switchTab(key: string) {
  active.value = key
  message.value = ''
  if (key === 'opportunities') loadOpportunities()
  else if (key === 'mine') loadMine()
  else if (key === 'settlements') loadSettlements()
  else if (key === 'auth') loadAuth()
}

async function take(id: number) {
  message.value = ''
  try {
    await operatorApi.takeProject(id)
    message.value = '承接成功，已加入运营项目'
    await loadOpportunities()
    await loadMine()
  } catch (e: any) {
    message.value = e.message
  }
}

async function submitAuth() {
  message.value = ''
  try {
    await operatorApi.submitAuth({ org_type: 'operator', org_name: authForm.value.org_name, materials: { scope: authForm.value.scope, contact: authForm.value.contact, file_url: authForm.value.file_url } })
    message.value = '认证已提交，等待平台审核'
    await loadAuth()
  } catch (e: any) {
    message.value = e.message
  }
}

async function doVerify() {
  verifyMsg.value = ''
  verifyResult.value = ''
  if (!ticketNo.value.trim()) return
  try {
    const r = await tradeApi.verifyTicket(ticketNo.value.trim())
    verifyResult.value = `✓ 核销成功：${r.status}`
  } catch (e: any) {
    verifyMsg.value = e.message
  }
}

onMounted(loadOpportunities)

const PAGE_SIZE = 10
const pageState = reactive<Record<string, number>>({ settlements: 1 })
const pageItems = (list: any[], key: string) => {
  const p = pageState[key]
  return list.slice((p - 1) * PAGE_SIZE, p * PAGE_SIZE)
}

</script>

<template>
  <div class="ws-pc">
    <nav class="ws-bar">
      <button v-for="t in tabs" :key="t.key" class="ws-bar__item" :class="{ 'ws-bar__item--on': active === t.key }" @click="switchTab(t.key)">
        <span class="ws-bar__icon">{{ t.icon }}</span>
        <span class="ws-bar__label">{{ t.label }}</span>
      </button>
    </nav>

    <section class="ws-pc__main">
      <div v-if="message" class="toast glass-card">{{ message }}</div>

    <!-- 项目承接 -->
    <div v-if="active === 'opportunities'" class="ws-body">
      <div v-if="loading" class="glass-card empty">加载中…</div>
      <div class="glass-card ws-card">
        <div class="ws-card__title">可承接项目</div>
        <div v-if="!opportunities.length" class="empty-inline text-secondary">暂无可承接项目</div>
        <div v-for="p in opportunities" :key="p.id" class="ws-item ws-item--col">
          <div class="ws-item__title">{{ p.title }}</div>
          <div class="ws-item__sub text-secondary ellipsis-2">{{ p.description || '—' }}</div>
          <div class="ws-item__meta">
            <span class="glass-badge">{{ PROJECT_STATUS_LABEL[p.status] || p.status }}</span>
            <span v-if="p.target_users" class="text-secondary">适合：{{ p.target_users }}</span>
            <span v-if="p.price" class="text-secondary">参考价 ¥{{ p.price }}</span>
          </div>
          <div class="ws-item__actions">
            <button class="glass-btn glass-btn--sm glass-btn--primary" @click="take(p.id)">承接项目</button>
            <RouterLink :to="`/h5/project/${p.id}`" class="glass-btn glass-btn--sm">查看详情</RouterLink>
          </div>
        </div>
      </div>
    </div>

    <!-- 运营项目 -->
    <div v-else-if="active === 'mine'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">我运营的项目</div>
        <div v-if="!myProjects.length" class="empty-inline text-secondary">暂无运营项目</div>
        <RouterLink v-for="p in myProjects" :key="p.id" :to="`/h5/project/${p.id}`" class="ws-item">
          <div class="ws-item__main">
            <div class="ws-item__title">{{ p.title }}</div>
            <div class="ws-item__sub text-secondary">{{ p.price ? '¥' + p.price : '—' }} · {{ p.created_at?.slice(0, 10) }}</div>
          </div>
          <span class="glass-badge">{{ PROJECT_STATUS_LABEL[p.status] || p.status }}</span>
        </RouterLink>
      </div>
    </div>

    <!-- 现场核销 -->
    <div v-else-if="active === 'verify'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">订单核销（现场运营）</div>
        <div class="form">
          <input v-model="ticketNo" class="glass-input" placeholder="输入凭证/核销码" />
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="doVerify">核销</button>
          <div v-if="verifyResult" class="verify-ok">{{ verifyResult }}</div>
          <div v-if="verifyMsg" class="verify-err">{{ verifyMsg }}</div>
        </div>
      </div>
    </div>

    <!-- 结算 -->
    <div v-else-if="active === 'settlements'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">收入与结算</div>
        <div v-if="!settlements.length" class="empty-inline text-secondary">暂无结算记录</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>金额</th><th>税费</th><th>状态</th><th>时间</th></tr>
          </thead>
          <tbody>
            <tr v-for="s in pageItems(settlements, 'settlements')" :key="s.id">
              <td><span class="cell-num text-primary">¥{{ s.amount }}</span></td>
              <td><span class="cell-sub">¥{{ s.tax_amount }}</span></td>
              <td><span class="glass-badge" :class="{ 'badge-on': s.status === 1 }">{{ s.status === 0 ? '待结算' : s.status === 1 ? '已结算' : '异常' }}</span></td>
              <td><span class="cell-sub">{{ s.created_at?.slice(0, 10) }}</span></td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="settlements.length" v-model:page="pageState.settlements" />
      </div>
    </div>

    <!-- 认证 -->
    <div v-else-if="active === 'auth'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">运营机构认证</div>
        <div class="form">
          <input v-model="authForm.org_name" class="glass-input" placeholder="机构名称" />
          <textarea v-model="authForm.scope" class="glass-input" rows="2" placeholder="服务范围（现场执行/票务/宣传等）"></textarea>
          <input v-model="authForm.contact" class="glass-input" placeholder="应急联系人" />
          <FileUpload v-model="authForm.file_url" label="机构资质文件" accept="image/*,.pdf,.doc,.docx" />
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="submitAuth">提交认证</button>
          <p class="tips text-secondary" v-if="authInfo">
            状态：{{ authInfo.review_status === 0 ? '审核中' : authInfo.review_status === 1 ? '已通过' : '已驳回' }}{{ authInfo.review_comment ? ' · ' + authInfo.review_comment : '' }}
          </p>
        </div>
      </div>
    </div>
    </section>
  </div>
</template>

<style scoped>
.ws-pc { display: flex; flex-direction: column; gap: var(--space-5); }

.ws-bar {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
  padding: var(--space-4);
  border-radius: var(--radius-xl);
  background: #ffffff;
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-fluent);
}
.ws-bar__item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  min-width: 84px;
  padding: 14px 16px;
  border-radius: var(--radius-lg);
  border: none;
  background: transparent;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--dur-fast) var(--ease-fluent);
}
.ws-bar__item:hover { background: #f3f2f1; color: var(--color-text); }
.ws-bar__icon { font-size: 26px; line-height: 1; }
.ws-bar__label { font-size: var(--text-sm); font-weight: 600; }
.ws-bar__item--on {
  background: #0078d4;
  color: #fff;
}
.ws-bar__item--on:hover { background: #106ebe; color: #fff; }

.ws-pc__main { flex: 1; min-width: 0; max-width: 1180px; margin: 0 auto; width: 100%; }
.ws-body { display: grid; grid-template-columns: repeat(2, 1fr); gap: var(--space-5); align-items: start; }
.ws-card { padding: var(--space-4); display: flex; flex-direction: column; gap: var(--space-3); }
.ws-card__title { font-size: var(--text-md); font-weight: var(--font-weight-semibold); }

.form { display: flex; flex-direction: column; gap: var(--space-3); }
.tips { font-size: var(--text-xs); }

.ws-item { display: flex; align-items: center; gap: var(--space-3); padding: var(--space-3); border-radius: var(--radius-md); background: var(--color-bg-glass); text-decoration: none; color: inherit; }
.ws-item--col { flex-direction: column; align-items: stretch; }
.ws-item__main { flex: 1; }
.ws-item__title { font-size: var(--text-sm); font-weight: var(--font-weight-semibold); }
.ws-item__sub { font-size: var(--text-xs); margin-top: 2px; }
.ws-item__meta { display: flex; align-items: center; gap: var(--space-2); font-size: var(--text-xs); margin-top: 6px; }
.ws-item__actions { display: flex; gap: var(--space-2); margin-top: var(--space-2); }

.glass-btn--sm { padding: 6px 12px; font-size: var(--text-xs); text-decoration: none; }
.empty-inline { padding: var(--space-4); text-align: center; }
.empty { padding: var(--space-8); text-align: center; color: var(--color-text-secondary); }
.toast { position: fixed; top: 70px; left: 50%; transform: translateX(-50%); z-index: 80; padding: var(--space-3) var(--space-4); font-size: var(--text-sm); color: var(--color-accent); }
.verify-ok { color: var(--color-accent); font-weight: var(--font-weight-semibold); }
.verify-err { color: var(--color-danger); font-size: var(--text-sm); }
.badge-on { background: rgba(47, 158, 143, 0.18); color: var(--color-accent); }
</style>
