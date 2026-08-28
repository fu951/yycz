<script setup lang="ts">
/** 创作者端工作台：认证、项目机会大厅、方案投稿、我的项目/方案、结算 */
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { creatorApi, projectApi } from '@/api'
import FileUpload from '@/components/FileUpload.vue'
import Pagination from '@/components/Pagination.vue'
import { PROJECT_STATUS_LABEL } from '@/types'

const router = useRouter()
const active = ref('opportunities')
const loading = ref(false)
const message = ref('')

const tabs = [
  { key: 'opportunities', label: '机会大厅', icon: '◎' },
  { key: 'submit', label: '方案投稿', icon: '✎' },
  { key: 'mine', label: '我的项目', icon: '◫' },
  { key: 'settlements', label: '结算', icon: '¥' },
  { key: 'auth', label: '认证', icon: '☑' },
]

const opportunities = ref<any[]>([])
const projects = ref<any[]>([])
const myProjects = ref<any[]>([])
const myPlans = ref<any[]>([])
const settlements = ref<any[]>([])
const authInfo = ref<any>(null)

const planForm = ref({ project_id: 0, title: '', experience_flow: '', script: '', team_resume: '', dev_cycle: '', cost_budget: '', revenue_suggestion: '', ip_declaration: '', risk_desc: '' })
const authForm = ref({ org_name: '', intro: '', portfolio_url: '' })

async function loadOpportunities() {
  loading.value = true
  try {
    const [opps, projs] = await Promise.all([creatorApi.opportunities(), projectApi.list({ status: 'design', page_size: 50 })])
    opportunities.value = opps
    // 仅展示未被当前用户投稿过的可投稿项目
    projects.value = projs.items.filter((p) => p.status === 'design')
  } finally {
    loading.value = false
  }
}

async function loadMine() {
  loading.value = true
  try {
    const [p, pl] = await Promise.all([creatorApi.myProjects(), creatorApi.myPlans()])
    myProjects.value = p
    myPlans.value = pl
  } finally {
    loading.value = false
  }
}

async function loadSettlements() {
  settlements.value = await creatorApi.mySettlements()
}

async function loadAuth() {
  authInfo.value = await creatorApi.auth()
}

function switchTab(key: string) {
  active.value = key
  message.value = ''
  if (key === 'opportunities') loadOpportunities()
  else if (key === 'mine') loadMine()
  else if (key === 'settlements') loadSettlements()
  else if (key === 'auth') loadAuth()
}

async function submitAuth() {
  message.value = ''
  try {
    await creatorApi.submitAuth({ org_type: 'creator', org_name: authForm.value.org_name, materials: { intro: authForm.value.intro, portfolio_url: authForm.value.portfolio_url } })
    message.value = '认证已提交，等待平台审核'
    await loadAuth()
  } catch (e: any) {
    message.value = e.message
  }
}

async function submitPlan() {
  if (!planForm.value.project_id) return (message.value = '请选择投稿项目')
  message.value = ''
  try {
    await projectApi.submitPlan(planForm.value)
    message.value = '方案已提交，等待景区/平台审核'
    planForm.value = { project_id: 0, title: '', experience_flow: '', script: '', team_resume: '', dev_cycle: '', cost_budget: '', revenue_suggestion: '', ip_declaration: '', risk_desc: '' }
  } catch (e: any) {
    message.value = e.message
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

    <!-- 机会大厅 -->
    <div v-if="active === 'opportunities'" class="ws-body">
      <div v-if="loading" class="glass-card empty">加载中…</div>
      <template v-else>
        <div class="glass-card ws-card">
          <div class="ws-card__title">游客真实需求（已认领）</div>
          <div v-if="!opportunities.length" class="empty-inline text-secondary">暂无已认领需求</div>
          <div v-for="o in opportunities" :key="o.creation_id" class="ws-item ws-item--col">
            <div class="ws-item__title">{{ o.title }}</div>
            <div class="ws-item__sub text-secondary ellipsis-2">{{ o.content }}</div>
            <div class="ws-item__meta">
              <span class="glass-badge">{{ o.exp_type || '未分类' }}</span>
              <span class="text-secondary">支持 {{ o.support_count }} · 意向 {{ o.intention_count }}</span>
              <span class="text-secondary">等待平台立项后投稿方案</span>
            </div>
          </div>
        </div>
        <div class="glass-card ws-card">
          <div class="ws-card__title">可投稿项目（方案征集）</div>
          <div v-if="!projects.length" class="empty-inline text-secondary">暂无征集方案的项目</div>
          <RouterLink v-for="p in projects" :key="p.id" :to="`/h5/project/${p.id}`" class="ws-item">
            <div class="ws-item__main">
              <div class="ws-item__title">{{ p.title }}</div>
              <div class="ws-item__sub text-secondary">{{ p.target_users || '—' }}{{ p.price ? ' · 预算 ¥' + p.price : '' }}</div>
            </div>
            <span class="glass-badge">{{ PROJECT_STATUS_LABEL[p.status] || p.status }}</span>
          </RouterLink>
        </div>
      </template>
    </div>

    <!-- 方案投稿 -->
    <div v-else-if="active === 'submit'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">提交项目方案</div>
        <div class="form">
          <select v-model.number="planForm.project_id" class="glass-input">
            <option :value="0" disabled>选择投稿项目</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.title }}</option>
          </select>
          <input v-model="planForm.title" class="glass-input" placeholder="方案标题" />
          <textarea v-model="planForm.experience_flow" class="glass-input" rows="2" placeholder="体验流程"></textarea>
          <textarea v-model="planForm.script" class="glass-input" rows="2" placeholder="剧本/样稿"></textarea>
          <textarea v-model="planForm.team_resume" class="glass-input" rows="2" placeholder="团队履历"></textarea>
          <div class="form__row">
            <input v-model="planForm.dev_cycle" class="glass-input" placeholder="开发周期" />
            <input v-model="planForm.cost_budget" class="glass-input" placeholder="成本预算" />
          </div>
          <textarea v-model="planForm.revenue_suggestion" class="glass-input" rows="2" placeholder="收益建议"></textarea>
          <textarea v-model="planForm.ip_declaration" class="glass-input" rows="2" placeholder="知识产权声明"></textarea>
          <textarea v-model="planForm.risk_desc" class="glass-input" rows="2" placeholder="风险说明"></textarea>
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="submitPlan">提交方案</button>
        </div>
      </div>
    </div>

    <!-- 我的项目/方案 -->
    <div v-else-if="active === 'mine'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">我参与的项目</div>
        <div v-if="!myProjects.length" class="empty-inline text-secondary">暂无参与项目</div>
        <RouterLink v-for="p in myProjects" :key="p.id" :to="`/h5/project/${p.id}`" class="ws-item">
          <div class="ws-item__main">
            <div class="ws-item__title">{{ p.title }}</div>
            <div class="ws-item__sub text-secondary">{{ p.price ? '¥' + p.price : '—' }}</div>
          </div>
          <span class="glass-badge">{{ PROJECT_STATUS_LABEL[p.status] || p.status }}</span>
        </RouterLink>
      </div>
      <div class="glass-card ws-card">
        <div class="ws-card__title">我的方案</div>
        <div v-if="!myPlans.length" class="empty-inline text-secondary">暂无方案</div>
        <div v-for="p in myPlans" :key="p.id" class="ws-item ws-item--col">
          <div class="ws-item__title">{{ p.title }}</div>
          <div class="ws-item__meta">
            <span class="glass-badge" :class="{ 'badge-on': p.review_status === 1, 'badge-off': p.review_status === 2 }">
              {{ p.review_status === 0 ? '待审核' : p.review_status === 1 ? '已通过' : '已驳回' }}
            </span>
            <span v-if="p.review_comment" class="text-secondary">{{ p.review_comment }}</span>
          </div>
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
        <div class="ws-card__title">创作者认证</div>
        <div class="form">
          <input v-model="authForm.org_name" class="glass-input" placeholder="机构/个人名称" />
          <textarea v-model="authForm.intro" class="glass-input" rows="2" placeholder="简介（编剧/策划/设计师/团队等）"></textarea>
          <FileUpload v-model="authForm.portfolio_url" label="作品集/资质文件" accept="image/*,.pdf,.doc,.docx" />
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
.form__row { display: flex; gap: var(--space-3); }
.form__row > * { flex: 1; }
.tips { font-size: var(--text-xs); }

.ws-item { display: flex; align-items: center; gap: var(--space-3); padding: var(--space-3); border-radius: var(--radius-md); background: var(--color-bg-glass); text-decoration: none; color: inherit; }
.ws-item--col { flex-direction: column; align-items: stretch; }
.ws-item__main { flex: 1; }
.ws-item__title { font-size: var(--text-sm); font-weight: var(--font-weight-semibold); }
.ws-item__sub { font-size: var(--text-xs); margin-top: 2px; }
.ws-item__meta { display: flex; align-items: center; gap: var(--space-2); font-size: var(--text-xs); margin-top: 6px; }

.empty-inline { padding: var(--space-4); text-align: center; }
.empty { padding: var(--space-8); text-align: center; color: var(--color-text-secondary); }
.toast { position: fixed; top: 70px; left: 50%; transform: translateX(-50%); z-index: 80; padding: var(--space-3) var(--space-4); font-size: var(--text-sm); color: var(--color-accent); }
.badge-on { background: rgba(47, 158, 143, 0.18); color: var(--color-accent); }
.badge-off { opacity: 0.6; }
</style>
