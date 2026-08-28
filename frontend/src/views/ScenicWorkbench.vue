<script setup lang="ts">
/** 景区端工作台：认证、资源管理、需求认领、方案审核、场次管理、经营数据 */
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { projectApi, scenicApi } from '@/api'
import FileUpload from '@/components/FileUpload.vue'
import Pagination from '@/components/Pagination.vue'
import { RESOURCE_TYPE_LABEL } from '@/types'

const router = useRouter()
const active = ref('dashboard')
const loading = ref(false)
const message = ref('')

const tabs = [
  { key: 'dashboard', label: '看板', icon: '▦' },
  { key: 'auth', label: '认证', icon: '☑' },
  { key: 'resources', label: '资源', icon: '▤' },
  { key: 'creations', label: '需求', icon: '✎' },
  { key: 'plans', label: '方案', icon: '◫' },
  { key: 'sessions', label: '场次', icon: '◷' },
  { key: 'orders', label: '订单', icon: '◈' },
  { key: 'settlements', label: '结算', icon: '¥' },
]

// 看板
const bench = ref<any>(null)
const stats = ref<any>(null)
const areaForm = ref({ name: '', city: '', address: '', description: '', cover_url: '' })

async function createArea() {
  message.value = ''
  try {
    await scenicApi.createArea(areaForm.value)
    message.value = '景区已创建，请提交认证材料'
    areaForm.value = { name: '', city: '', address: '', description: '', cover_url: '' }
    await loadDashboard()
  } catch (e: any) {
    message.value = e.message
  }
}

// 认证
const authForm = ref({ business_license_url: '', qualification_url: '', authorization_file_url: '', bank_account: '', contract_subject: '', agent_name: '' })
const authStatus = ref(0)

// 资源
const resources = ref<any[]>([])
const resForm = ref({ name: '', res_type: 'venue', description: '', rights_owner: '', usage_scope: '', price: 0, capacity: 0, open_start: '', open_end: '', image_url: '' })
const showResForm = ref(false)

// 需求
const creations = ref<any[]>([])
const creaFilter = ref('')
const rejectReason = ref('')
const rejectTarget = ref<number | null>(null)

// 方案
const plans = ref<any[]>([])
const planComment = ref('')
const planTarget = ref<number | null>(null)

// 场次
const sessions = ref<any[]>([])
const sessionForm = ref({ project_id: 0, session_date: '', start_time: '19:00', end_time: '21:00', capacity: 30, price: 99 })
const showSessionForm = ref(false)
const myProjects = ref<any[]>([])

// 订单（场次与订单查看）
const myOrdersList = ref<any[]>([])
const ORDER_ST: Record<number, string> = { 0: '待支付', 1: '已支付', 2: '已核销', 3: '已取消', 4: '已退款', 5: '部分退款' }
const INVOICE_ST: Record<number, string> = { 0: '未申请', 1: '已申请', 2: '已开票' }

// 结算（对账与结算确认）
const mySettlements = ref<any[]>([])
const SETTLE_ST: Record<number, string> = { 0: '待确认', 1: '已确认', 2: '已结算' }

const RESOURCE_TYPES = Object.entries(RESOURCE_TYPE_LABEL)

async function loadDashboard() {
  loading.value = true
  try {
    const [b, s] = await Promise.all([scenicApi.workbench(), scenicApi.myStats()])
    bench.value = b
    stats.value = s
  } finally {
    loading.value = false
  }
}

async function loadAuth() {
  const b = await scenicApi.workbench()
  bench.value = b
  authStatus.value = b.cert_status ?? 0
}

async function loadResources() {
  resources.value = await scenicApi.myResources()
}

async function loadCreations() {
  creations.value = await scenicApi.myCreations(creaFilter.value || undefined)
}

async function loadPlans() {
  plans.value = await scenicApi.myPlans()
}

async function loadSessions() {
  sessions.value = await scenicApi.mySessions()
  myProjects.value = (await projectApi.list({ page_size: 100 })).items
}

async function loadOrders() {
  const r = await scenicApi.myOrders()
  myOrdersList.value = r.items
}

async function loadSettlements() {
  mySettlements.value = await scenicApi.mySettlements()
}

async function confirmMySettlement(id: number) {
  message.value = ''
  try {
    await scenicApi.confirmSettlement(id)
    message.value = '已确认该结算单（对账完成）'
    await loadSettlements()
  } catch (e: any) {
    message.value = e.message
  }
}

function switchTab(key: string) {
  active.value = key
  message.value = ''
  if (key === 'dashboard') loadDashboard()
  else if (key === 'auth') loadAuth()
  else if (key === 'resources') loadResources()
  else if (key === 'creations') loadCreations()
  else if (key === 'plans') loadPlans()
  else if (key === 'sessions') loadSessions()
  else if (key === 'orders') loadOrders()
  else if (key === 'settlements') loadSettlements()
}

async function submitAuth() {
  if (!bench.value?.area) return (message.value = '请先创建景区')
  message.value = ''
  try {
    await scenicApi.submitAuth({ scenic_area_id: bench.value.area.id, ...authForm.value })
    message.value = '认证材料已提交，等待平台审核'
    await loadAuth()
  } catch (e: any) {
    message.value = e.message
  }
}

async function addResource() {
  if (!bench.value?.area) return (message.value = '请先创建景区')
  message.value = ''
  try {
    await scenicApi.createResource({
      scenic_area_id: bench.value.area.id,
      name: resForm.value.name,
      res_type: resForm.value.res_type,
      description: resForm.value.description,
      rights_owner: resForm.value.rights_owner,
      usage_scope: resForm.value.usage_scope,
      price: resForm.value.price || null,
      capacity: resForm.value.capacity || null,
      open_start: resForm.value.open_start || null,
      open_end: resForm.value.open_end || null,
      images: resForm.value.image_url ? [resForm.value.image_url] : [],
    })
    showResForm.value = false
    resForm.value = { name: '', res_type: 'venue', description: '', rights_owner: '', usage_scope: '', price: 0, capacity: 0, open_start: '', open_end: '', image_url: '' }
    await loadResources()
  } catch (e: any) {
    message.value = e.message
  }
}

async function removeResource(id: number) {
  await scenicApi.deleteResource(id)
  await loadResources()
}

async function claim(id: number) {
  await scenicApi.claimCreation(id)
  await loadCreations()
}

async function doReject() {
  if (!rejectTarget.value || !rejectReason.value) return
  await scenicApi.rejectCreation(rejectTarget.value, rejectReason.value)
  rejectTarget.value = null
  rejectReason.value = ''
  await loadCreations()
}

async function reviewPlan(id: number, result: number) {
  await scenicApi.reviewPlan(id, result, planComment.value || undefined)
  planComment.value = ''
  planTarget.value = null
  await loadPlans()
}

async function addSession() {
  message.value = ''
  try {
    await scenicApi.createSession(sessionForm.value.project_id, sessionForm.value)
    showSessionForm.value = false
    await loadSessions()
  } catch (e: any) {
    message.value = e.message
  }
}

onMounted(loadDashboard)

const PAGE_SIZE = 10
const pageState = reactive<Record<string, number>>({ orders: 1, settlements: 1, sessions: 1 })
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

    <!-- 看板 -->
    <div v-if="active === 'dashboard'" class="ws-body">
      <div v-if="loading" class="glass-card empty">加载中…</div>
      <template v-else>
        <!-- 未创建景区：创建表单 -->
        <div v-if="!bench?.area" class="glass-card ws-card">
          <div class="ws-card__title">创建我的景区</div>
          <div class="form">
            <input v-model="areaForm.name" class="glass-input" placeholder="景区名称" />
            <div class="form__row">
              <input v-model="areaForm.city" class="glass-input" placeholder="所在城市" />
              <input v-model="areaForm.address" class="glass-input" placeholder="地址" />
            </div>
            <FileUpload v-model="areaForm.cover_url" label="景区封面图" />
            <textarea v-model="areaForm.description" class="glass-input" rows="2" placeholder="景区介绍"></textarea>
            <button class="glass-btn glass-btn--primary glass-btn--block" :disabled="!areaForm.name.trim()" @click="createArea">创建景区</button>
          </div>
        </div>
        <template v-else>
        <div class="glass-card ws-card">
          <div class="ws-card__head">
            <span class="ws-card__title">{{ bench?.area?.name || '未创建景区' }}</span>
            <span class="glass-badge" :class="{ 'badge-on': bench?.cert_status === 2 }">
              {{ bench?.cert_status === 2 ? '已认证' : bench?.cert_status === 1 ? '审核中' : '未认证' }}
            </span>
          </div>
          <div class="ws-card__sub text-secondary">{{ bench?.area?.city || '' }} {{ bench?.area?.address || '' }}</div>
          <div class="kpis">
            <div class="kpi"><span class="kpi__v">{{ bench?.pending_claims ?? 0 }}</span><span class="kpi__l">待认领需求</span></div>
            <div class="kpi"><span class="kpi__v">{{ bench?.pending_plans ?? 0 }}</span><span class="kpi__l">待审核方案</span></div>
            <div class="kpi"><span class="kpi__v">{{ bench?.today_orders ?? 0 }}</span><span class="kpi__l">今日订单</span></div>
          </div>
        </div>

        <div class="glass-card ws-card" v-if="stats">
          <div class="ws-card__title">经营数据</div>
          <div class="kpis kpis--4">
            <div class="kpi"><span class="kpi__v kpi__v--money">¥{{ stats.income_total }}</span><span class="kpi__l">总收入</span></div>
            <div class="kpi"><span class="kpi__v">{{ stats.verified_count }}</span><span class="kpi__l">已核销</span></div>
            <div class="kpi"><span class="kpi__v">{{ stats.satisfaction ?? '—' }}</span><span class="kpi__l">满意度</span></div>
            <div class="kpi"><span class="kpi__v">{{ stats.repeat_rate }}%</span><span class="kpi__l">复购率</span></div>
          </div>
          <div class="ws-stats">
            <span>项目 {{ stats.project_count }}</span>
            <span>场次 {{ stats.session_count }}</span>
            <span>客单价 ¥{{ stats.avg_order }}</span>
            <span>退款 ¥{{ stats.refund_total }}</span>
          </div>
        </div>
        </template>
      </template>
    </div>

    <!-- 认证 -->
    <div v-else-if="active === 'auth'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">景区认证材料</div>
        <div class="form">
          <FileUpload v-model="authForm.business_license_url" label="营业执照" accept="image/*,.pdf" />
          <FileUpload v-model="authForm.qualification_url" label="经营/管理资质" accept="image/*,.pdf" />
          <FileUpload v-model="authForm.authorization_file_url" label="授权文件" accept="image/*,.pdf" />
          <input v-model="authForm.bank_account" class="glass-input" placeholder="收款账户" />
          <input v-model="authForm.contract_subject" class="glass-input" placeholder="合同主体" />
          <input v-model="authForm.agent_name" class="glass-input" placeholder="经办人" />
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="submitAuth">提交认证</button>
          <p class="tips text-secondary">当前状态：{{ authStatus === 2 ? '已认证' : authStatus === 1 ? '审核中' : '未提交' }}</p>
        </div>
      </div>
    </div>

    <!-- 资源 -->
    <div v-else-if="active === 'resources'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">资源管理</span>
          <button class="glass-btn" @click="showResForm = !showResForm">{{ showResForm ? '收起' : '+ 发布' }}</button>
        </div>
        <div v-if="showResForm" class="form">
          <input v-model="resForm.name" class="glass-input" placeholder="资源名称" />
          <select v-model="resForm.res_type" class="glass-input">
            <option v-for="[k, v] in RESOURCE_TYPES" :key="k" :value="k">{{ v }}</option>
          </select>
          <textarea v-model="resForm.description" class="glass-input" rows="2" placeholder="描述（文化故事/IP 等）"></textarea>
          <FileUpload v-model="resForm.image_url" label="资源图片" />
          <input v-model="resForm.rights_owner" class="glass-input" placeholder="权利主体" />
          <div class="form__row">
            <input v-model.number="resForm.price" type="number" class="glass-input" placeholder="价格/合作条件" />
            <input v-model.number="resForm.capacity" type="number" class="glass-input" placeholder="容量限制" />
          </div>
          <div class="form__row">
            <input v-model="resForm.open_start" type="date" class="glass-input" />
            <input v-model="resForm.open_end" type="date" class="glass-input" />
          </div>
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="addResource">发布资源</button>
        </div>
        <div v-if="!resources.length" class="empty-inline text-secondary">暂无资源</div>
        <div v-for="r in resources" :key="r.id" class="ws-item">
          <div class="ws-item__main">
            <div class="ws-item__title">{{ r.name }} <span class="glass-badge">{{ RESOURCE_TYPE_LABEL[r.res_type] || r.res_type }}</span></div>
            <div class="ws-item__sub text-secondary">{{ r.rights_owner ? '权利主体：' + r.rights_owner : '' }}{{ r.price ? ' · ¥' + r.price : '' }}{{ r.capacity ? ' · 容量 ' + r.capacity : '' }}</div>
          </div>
          <button v-if="r.status === 1" class="glass-btn glass-btn--sm" @click="removeResource(r.id)">下架</button>
          <span v-else class="glass-badge badge-off">已下架</span>
        </div>
      </div>
    </div>

    <!-- 需求 -->
    <div v-else-if="active === 'creations'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">游客需求</span>
          <select v-model="creaFilter" class="glass-input glass-input--sm" @change="loadCreations">
            <option value="">全部</option>
            <option value="idea">想法征集</option>
            <option value="validating">需求验证</option>
            <option value="rejected">已拒绝</option>
          </select>
        </div>
        <div v-if="!creations.length" class="empty-inline text-secondary">暂无需求</div>
        <div v-for="c in creations" :key="c.id" class="ws-item ws-item--col">
          <div class="ws-item__title">{{ c.title }}</div>
          <div class="ws-item__sub text-secondary ellipsis-2">{{ c.content }}</div>
          <div class="ws-item__meta">
            <span class="glass-badge">{{ c.exp_type || '未分类' }}</span>
            <span class="text-secondary">支持 {{ c.support_count }} · 意向 {{ c.intention_count }}</span>
            <span class="text-secondary">{{ c.status === 'rejected' ? '已拒绝' : c.claimed ? '已认领' : '未认领' }}</span>
          </div>
          <div class="ws-item__actions" v-if="c.status === 'idea'">
            <button class="glass-btn glass-btn--sm glass-btn--primary" @click="claim(c.id)">认领需求</button>
            <button class="glass-btn glass-btn--sm" @click="rejectTarget = c.id">拒绝</button>
          </div>
          <div v-if="rejectTarget === c.id" class="form form--inline">
            <input v-model="rejectReason" class="glass-input" placeholder="拒绝原因" />
            <button class="glass-btn glass-btn--sm" @click="doReject">确认</button>
          </div>
          <p v-if="c.status === 'rejected' && c.reject_reason" class="ws-item__reject">原因：{{ c.reject_reason }}</p>
        </div>
      </div>
    </div>

    <!-- 方案 -->
    <div v-else-if="active === 'plans'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">待审核方案</div>
        <div v-if="!plans.length" class="empty-inline text-secondary">暂无待审核方案</div>
        <div v-for="p in plans" :key="p.id" class="ws-item ws-item--col">
          <div class="ws-item__title">{{ p.title }}</div>
          <div class="ws-item__sub text-secondary ellipsis-2">{{ p.experience_flow || '未写体验流程' }}</div>
          <div class="ws-item__meta">
            <span class="text-secondary">周期：{{ p.dev_cycle || '—' }}</span>
            <span class="text-secondary">预算：{{ p.cost_budget || '—' }}</span>
            <span class="text-secondary">收益：{{ p.revenue_suggestion || '—' }}</span>
          </div>
          <div v-if="planTarget === p.id" class="plan-detail">
            <div v-if="p.script" class="plan-detail__row"><span class="plan-detail__label">剧本/样稿</span><span class="plan-detail__text">{{ p.script }}</span></div>
            <div v-if="p.team_resume" class="plan-detail__row"><span class="plan-detail__label">团队履历</span><span class="plan-detail__text">{{ p.team_resume }}</span></div>
            <div v-if="p.ip_declaration" class="plan-detail__row"><span class="plan-detail__label">IP声明</span><span class="plan-detail__text">{{ p.ip_declaration }}</span></div>
            <div v-if="p.risk_desc" class="plan-detail__row"><span class="plan-detail__label">风险说明</span><span class="plan-detail__text">{{ p.risk_desc }}</span></div>
            <div class="form form--inline plan-detail__form">
              <input v-model="planComment" class="glass-input" placeholder="审核意见" />
              <button class="glass-btn glass-btn--sm glass-btn--primary" @click="reviewPlan(p.id, 1)">通过</button>
              <button class="glass-btn glass-btn--sm" @click="reviewPlan(p.id, 2)">驳回</button>
            </div>
          </div>
          <button v-else class="glass-btn glass-btn--sm" @click="planTarget = p.id">查看并审核</button>
        </div>
      </div>
    </div>

    <!-- 场次 -->
    <div v-else-if="active === 'sessions'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">场次管理</span>
          <button class="glass-btn" @click="showSessionForm = !showSessionForm">{{ showSessionForm ? '收起' : '+ 排期' }}</button>
        </div>
        <div v-if="showSessionForm" class="form">
          <select v-model.number="sessionForm.project_id" class="glass-input">
            <option :value="0" disabled>选择项目</option>
            <option v-for="p in myProjects" :key="p.id" :value="p.id">{{ p.title }}</option>
          </select>
          <input v-model="sessionForm.session_date" type="date" class="glass-input" />
          <div class="form__row">
            <input v-model="sessionForm.start_time" type="time" class="glass-input" />
            <input v-model="sessionForm.end_time" type="time" class="glass-input" />
          </div>
          <div class="form__row">
            <input v-model.number="sessionForm.capacity" type="number" class="glass-input" placeholder="容量" />
            <input v-model.number="sessionForm.price" type="number" class="glass-input" placeholder="价格" />
          </div>
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="addSession">创建场次</button>
        </div>
        <div v-if="!sessions.length" class="empty-inline text-secondary">暂无场次</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>项目</th><th>日期</th><th>时间</th><th>价格</th><th>容量</th><th>已售</th><th>核销</th><th>状态</th></tr>
          </thead>
          <tbody>
            <tr v-for="s in pageItems(sessions, 'sessions')" :key="s.id">
              <td><span class="cell-main">{{ s.project_title }}</span></td>
              <td><span class="cell-sub">{{ s.session_date }}</span></td>
              <td><span class="cell-sub">{{ s.start_time }}-{{ s.end_time }}</span></td>
              <td><span class="cell-num">¥{{ s.price }}</span></td>
              <td><span class="cell-sub">{{ s.capacity }}</span></td>
              <td><span class="cell-num">{{ s.sold }}/{{ s.capacity }}</span></td>
              <td><span class="cell-num">{{ s.verified }}</span></td>
              <td>
                <span class="glass-badge" :class="{ 'badge-sold': s.remaining === 0 }">{{ s.remaining === 0 ? '已满' : s.status === 3 ? '停运' : '可售' }}</span>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="sessions.length" v-model:page="pageState.sessions" />
      </div>
      </div>

    <!-- 订单 -->
    <div v-else-if="active === 'orders'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">订单查看</span>
          <span class="tips text-secondary">共 {{ myOrdersList.length }} 笔 · 点击行查看买家信息</span>
        </div>
        <div v-if="!myOrdersList.length" class="empty-inline text-secondary">暂无订单</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>订单号</th><th>项目 / 场次</th><th>买家</th><th>金额</th><th>状态</th><th>核销</th><th>发票</th></tr>
          </thead>
          <tbody>
            <tr v-for="o in pageItems(myOrdersList, 'orders')" :key="o.id">
              <td><span class="cell-main">{{ o.order_no }}</span><div class="cell-sub">{{ o.created_at?.slice(0, 16) }}</div></td>
              <td><span class="cell-sub">{{ o.project_title }}<template v-if="o.session_date"><br />{{ o.session_date }}</template></span></td>
              <td><span class="cell-main">{{ o.buyer?.nickname || '游客' }}</span><div class="cell-sub">{{ o.buyer?.phone || '—' }}</div></td>
              <td><span class="cell-num">¥{{ o.payable_amount }}</span> <span class="cell-sub">×{{ o.quantity }}</span></td>
              <td><span class="glass-badge">{{ ORDER_ST[o.status] || o.status }}</span></td>
              <td><span class="cell-num">{{ o.verified }}/{{ o.quantity }}</span></td>
              <td><span class="glass-badge" :class="{ 'badge-on': o.invoice_status === 2 }">{{ INVOICE_ST[o.invoice_status] }}</span></td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="myOrdersList.length" v-model:page="pageState.orders" />
      </div>
    </div>

    <!-- 结算 -->
    <div v-else-if="active === 'settlements'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">对账与结算确认</span>
          <span class="tips text-secondary">确认后提交平台结算</span>
        </div>
        <div v-if="!mySettlements.length" class="empty-inline text-secondary">暂无结算单</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>结算单号</th><th>项目</th><th>收入</th><th>成本</th><th>毛利</th><th>状态</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="s in pageItems(mySettlements, 'settlements')" :key="s.id">
              <td><span class="cell-main">{{ s.settlement_no }}</span></td>
              <td><span class="cell-sub">{{ s.project_title }}</span></td>
              <td><span class="cell-num">¥{{ s.income_amount }}</span></td>
              <td><span class="cell-sub">¥{{ s.cost_amount }}</span></td>
              <td><span class="cell-num text-primary">¥{{ s.gross_profit }}</span></td>
              <td><span class="glass-badge">{{ SETTLE_ST[s.status] || s.status }}</span></td>
              <td class="row-actions">
                <button v-if="s.status === 0" class="glass-btn glass-btn--sm glass-btn--primary" @click="confirmMySettlement(s.id)">确认（对账）</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="mySettlements.length" v-model:page="pageState.settlements" />
        <div v-if="mySettlements.some((s) => s.records?.length)" class="ws-stats">
          <template v-for="s in mySettlements" :key="'r' + s.id">
            <span v-for="r in s.records" :key="r.id" class="glass-badge">{{ r.role }} ¥{{ r.amount }}</span>
          </template>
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
.ws-card__head { display: flex; align-items: center; justify-content: space-between; }
.ws-card__title { font-size: var(--text-md); font-weight: var(--font-weight-semibold); }
.ws-card__sub { font-size: var(--text-xs); }

.kpis { display: flex; gap: var(--space-2); margin-top: var(--space-2); }
.kpi { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: var(--space-3); border-radius: var(--radius-md); background: var(--color-bg-glass); }
.kpi__v { font-size: var(--text-lg); font-weight: 700; color: var(--color-primary); }
.kpi__v--money { color: var(--color-accent); font-size: var(--text-md); }
.kpi__l { font-size: var(--text-xs); color: var(--color-text-secondary); }
.ws-stats { display: flex; flex-wrap: wrap; gap: var(--space-2); font-size: var(--text-xs); color: var(--color-text-secondary); }

.form { display: flex; flex-direction: column; gap: var(--space-3); }
.form__row { display: flex; gap: var(--space-3); }
.form__row > * { flex: 1; }
.form--inline { flex-direction: row; align-items: center; }
.glass-input--sm { width: auto; padding: 6px 10px; font-size: var(--text-xs); }
.tips { font-size: var(--text-xs); }

.ws-item { display: flex; align-items: center; gap: var(--space-3); padding: var(--space-3); border-radius: var(--radius-md); background: var(--color-bg-glass); }
.ws-item--col { flex-direction: column; align-items: stretch; }
.ws-item__main { flex: 1; }
.ws-item__title { font-size: var(--text-sm); font-weight: var(--font-weight-semibold); display: flex; align-items: center; gap: var(--space-2); }
.ws-item__sub { font-size: var(--text-xs); margin-top: 2px; }
.ws-item__meta { display: flex; align-items: center; gap: var(--space-2); font-size: var(--text-xs); margin-top: 6px; }
.ws-item__actions { display: flex; gap: var(--space-2); margin-top: var(--space-2); }
.ws-item__reject { font-size: var(--text-xs); color: var(--color-danger); margin-top: 4px; }

.plan-detail { display: flex; flex-direction: column; gap: var(--space-2); padding: var(--space-3); border-radius: var(--radius-md); background: rgba(255, 255, 255, 0.6); }
.plan-detail__row { display: flex; gap: var(--space-3); font-size: var(--text-sm); }
.plan-detail__label { flex-shrink: 0; color: var(--color-text-secondary); font-size: var(--text-xs); padding-top: 2px; }
.plan-detail__text { flex: 1; white-space: pre-wrap; word-break: break-all; }
.plan-detail__form { margin-top: var(--space-1); }

.glass-btn--sm { padding: 6px 12px; font-size: var(--text-xs); }
.empty-inline { padding: var(--space-4); text-align: center; }
.empty { padding: var(--space-8); text-align: center; color: var(--color-text-secondary); }
.toast { position: fixed; top: 70px; left: 50%; transform: translateX(-50%); z-index: 80; padding: var(--space-3) var(--space-4); font-size: var(--text-sm); color: var(--color-accent); }
.badge-on { background: rgba(47, 158, 143, 0.18); color: var(--color-accent); }
.badge-off { opacity: 0.6; }
.badge-sold { background: rgba(209, 52, 56, 0.14); color: var(--color-danger); }
</style>
