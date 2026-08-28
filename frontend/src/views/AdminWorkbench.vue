<script setup lang="ts">
/** 平台系统后台内容区：看板、审核、用户、订单退款、项目准入、结算、合同、存证日志、通知、系统设置 */
import { computed, onMounted, reactive, ref, watch } from 'vue'

import { adminApi, authApi, creationApi, projectApi, scenicApi } from '@/api'
import DetailModal from '@/components/DetailModal.vue'
import FileUpload from '@/components/FileUpload.vue'
import Pagination from '@/components/Pagination.vue'
import {
  AUDIT_TYPE_LABEL, ORDER_STATUS_LABEL, PROJECT_STATUS_LABEL, REFUND_STATUS_LABEL,
  SETTLEMENT_STATUS_LABEL, type AdminStats, type AuditItem, type Contract, type EvidenceItem,
  type LogItem, type ManagedOrder, type ManagedUser, type RefundItem, type Settlement,
  type SettlementRecord,
} from '@/types'

const props = defineProps<{ activeTab?: string }>()
const emit = defineEmits<{ (e: 'tab-change', key: string): void }>()

const active = ref(props.activeTab ?? 'dashboard')
watch(() => props.activeTab, (v) => { if (v && v !== active.value) switchTab(v) })
watch(active, (v) => emit('tab-change', v))

const PAGE_SIZE = 10
// 各列表分页状态（切片展示）
const pageState = reactive<Record<string, number>>({
  audits: 1, users: 1, orders: 1, refunds: 1, projects: 1,
  settlements: 1, contracts: 1, evidence: 1, logs: 1,
  communityPosts: 1, socialFriendships: 1, socialMessages: 1, adminCreations: 1,
})
const pageItems = (list: any[], key: string) => {
  const p = pageState[key]
  return list.slice((p - 1) * PAGE_SIZE, p * PAGE_SIZE)
}

const loading = ref(false)
const message = ref('')

// 看板
const stats = ref<AdminStats | null>(null)
const barPct = (v: number, max: number) => (max > 0 ? Math.max(4, Math.round((v / max) * 100)) : 0)

// 审核
const audits = ref<AuditItem[]>([])
const auditType = ref('')
const auditComment = ref('')
const auditTarget = ref<AuditItem | null>(null)

// 用户
const users = ref<ManagedUser[]>([])
const userKeyword = ref('')
const userRoleFilter = ref('')
const showAddUser = ref(false)
const newUser = ref({ phone: '', nickname: '', role_codes: ['tourist'], real_name: '', id_card_no: '' })
const allRoles = [
  { code: 'tourist', label: '游客' },
  { code: 'scenic', label: '景区' },
  { code: 'creator', label: '创作者' },
  { code: 'operator', label: '运营方' },
  { code: 'platform', label: '平台管理' },
]

// 订单退款
const orders = ref<ManagedOrder[]>([])
const refunds = ref<RefundItem[]>([])
const orderStatus = ref<number | null>(null)
const refundStatus = ref<number | null>(null)
const refundReason = ref('')

// 项目
const projects = ref<any[]>([])
const projForm = ref({ title: '', description: '', target_users: '', price: 0, scenic_area_id: 0, creation_id: 0 })
const showProjForm = ref(false)
const stageForm = ref({ id: 0, to_status: '', comment: '' })
const stageTarget = ref<number | null>(null)
const logForm = ref({ id: 0, content: '' })
const logTarget = ref<number | null>(null)
const scenicAreas = ref<any[]>([])
const creations = ref<any[]>([])
const stageOptions = ['design', 'develop', 'beta', 'operating', 'review', 'paused', 'ended']

// 社区管理
const communityPosts = ref<any[]>([])
const communityPostKeyword = ref('')

// 社交管理
const socialFriendships = ref<any[]>([])
const socialMessages = ref<any[]>([])
const socialMsgKeyword = ref('')

// 12 项项目准入核查
const ADMISSION_ITEMS: { key: string; label: string }[] = [
  { key: 'scenic_confirmed', label: '景区已确认合作与开放资源' },
  { key: 'resource_confirmed', label: '项目所需资源与场地已落实' },
  { key: 'target_confirmed', label: '目标游客与需求已确认' },
  { key: 'price_tested', label: '定价合理且经过测试验证' },
  { key: 'team_confirmed', label: '主创/运营团队已确认' },
  { key: 'budget_reviewed', label: '成本预算已评审' },
  { key: 'breakeven_calculated', label: '盈亏平衡已测算' },
  { key: 'capacity_confirmed', label: '场次容量与接待能力已确认' },
  { key: 'safety_submitted', label: '安全预案已提交' },
  { key: 'refund_clear', label: '退款规则清晰明确' },
  { key: 'settlement_confirmed', label: '收益分配与结算方式已确认' },
  { key: 'contract_signed', label: '相关合同已签署' },
]
const admissionTarget = ref<number | null>(null)
const admissionChecklist = ref<Record<string, boolean>>({})

// 结算
const settlements = ref<Settlement[]>([])
const records = ref<SettlementRecord[]>([])
const recordTarget = ref<number | null>(null)
const settleForm = ref({ project_id: 0, cost_amount: 0 })

// 合同
const contracts = ref<Contract[]>([])
const contractForm = ref({ project_id: 0, contract_type: '项目合同', parties_text: '', content: '', expire_at: '' })
const showContractForm = ref(false)

// 存证日志
const evidence = ref<EvidenceItem[]>([])
const logs = ref<LogItem[]>([])

// 通知
const notifyForm = ref({ user_id: 0, title: '', content: '' })
const notifyUsers = ref<ManagedUser[]>([])

async function loadDashboard() {
  loading.value = true
  try {
    stats.value = await adminApi.stats()
  } finally {
    loading.value = false
  }
}

async function loadAudits() {
  loading.value = true
  try {
    audits.value = await adminApi.audits(auditType.value || undefined)
    await loadModReports()
  } finally {
    loading.value = false
  }
}

async function decide(result: number) {
  if (!auditTarget.value) return
  await adminApi.decide({ target_type: auditTarget.value.target_type, target_id: auditTarget.value.target_id, result, comment: auditComment.value || undefined })
  auditTarget.value = null
  auditComment.value = ''
  await loadAudits()
  message.value = result === 1 ? '已通过' : '已驳回'
}

// 举报处理
const modReports = ref<any[]>([])
async function loadModReports() {
  try {
    modReports.value = await adminApi.reports()
  } catch { /* 忽略 */ }
}
async function handleModReport(id: number, result: number) {
  try {
    await adminApi.handleReport(id, result)
    message.value = result === 1 ? '已处理（内容隐藏/账号禁用）' : '已驳回举报'
  } catch (e: any) {
    message.value = e.message
  }
  await loadModReports()
}

async function loadUsers() {
  loading.value = true
  try {
    const r = await adminApi.users({
      keyword: userKeyword.value || undefined,
      role: userRoleFilter.value || undefined,
      page_size: 50,
    })
    users.value = r.items
  } finally {
    loading.value = false
  }
}

async function toggleUser(u: ManagedUser) {
  await adminApi.setUserStatus(u.id, u.status === 1 ? 0 : 1)
  await loadUsers()
}

async function addUser() {
  const f = newUser.value
  if (!f.phone.trim()) { message.value = '请输入手机号'; return }
  try {
    await adminApi.createUser({
      phone: f.phone.trim(),
      nickname: f.nickname.trim() || undefined,
      role_codes: f.role_codes.length ? f.role_codes : ['tourist'],
      real_name: f.real_name.trim() || undefined,
      id_card_no: f.id_card_no.trim() || undefined,
    })
    message.value = '用户创建成功'
    showAddUser.value = false
    newUser.value = { phone: '', nickname: '', role_codes: ['tourist'], real_name: '', id_card_no: '' }
    await loadUsers()
  } catch (e: any) {
    message.value = e.message
  }
}

function toggleRole(code: string) {
  const i = newUser.value.role_codes.indexOf(code)
  if (i >= 0) newUser.value.role_codes.splice(i, 1)
  else newUser.value.role_codes.push(code)
}

async function loadOrders() {
  loading.value = true
  try {
    const [o, r] = await Promise.all([
      adminApi.orders(orderStatus.value != null ? { status: orderStatus.value } : undefined),
      adminApi.refunds(refundStatus.value ?? undefined),
    ])
    orders.value = o.items
    refunds.value = r
  } finally {
    loading.value = false
  }
}

async function handleRefund(id: number, result: number) {
  await adminApi.handleRefund(id, result, refundReason.value || undefined)
  refundReason.value = ''
  await loadOrders()
}

async function adminRefund(orderId: number) {
  await adminApi.adminRefund(orderId, '平台售后处理')
  await loadOrders()
}

async function loadProjects() {
  loading.value = true
  try {
    const [p, s, c] = await Promise.all([adminApi.projects(), scenicApi.list({ page_size: 50 }), creationApi.list({ page_size: 50 })])
    projects.value = p
    scenicAreas.value = s.items
    creations.value = c.items
  } finally {
    loading.value = false
  }
}

async function createProject() {
  message.value = ''
  try {
    await adminApi.createProject({
      title: projForm.value.title,
      description: projForm.value.description || undefined,
      target_users: projForm.value.target_users || undefined,
      price: projForm.value.price || undefined,
      scenic_area_id: projForm.value.scenic_area_id || undefined,
      creation_id: projForm.value.creation_id || undefined,
    })
    projForm.value = { title: '', description: '', target_users: '', price: 0, scenic_area_id: 0, creation_id: 0 }
    showProjForm.value = false
    await loadProjects()
    message.value = '项目已立项'
  } catch (e: any) {
    message.value = e.message
  }
}

async function passAdmission(id: number) {
  await adminApi.passAdmission(id)
  await loadProjects()
  message.value = '已通过项目准入（12 项核查）'
}

function openAdmission(id: number) {
  admissionTarget.value = id
  admissionChecklist.value = Object.fromEntries(ADMISSION_ITEMS.map((i) => [i.key, true]))
}

async function submitAdmission() {
  if (admissionTarget.value == null) return
  const missing = ADMISSION_ITEMS.filter((i) => !admissionChecklist.value[i.key]).map((i) => i.label)
  if (missing.length) {
    message.value = `尚有未确认项：${missing.slice(0, 3).join('、')}${missing.length > 3 ? '…' : ''}`
    return
  }
  try {
    await adminApi.passAdmission(admissionTarget.value, admissionChecklist.value)
    admissionTarget.value = null
    message.value = '已通过项目准入（12 项核查全部确认）'
  } catch (e: any) {
    message.value = e.message
  }
  await loadProjects()
}

async function advanceStage() {
  if (!stageTarget.value) return
  await projectApi.advanceStage(stageTarget.value, stageForm.value.to_status, stageForm.value.comment || undefined)
  stageTarget.value = null
  stageForm.value = { id: 0, to_status: '', comment: '' }
  await loadProjects()
}

async function appendLog() {
  if (!logTarget.value) return
  await projectApi.updateLog(logTarget.value, logForm.value.content)
  logTarget.value = null
  logForm.value = { id: 0, content: '' }
  await loadProjects()
}

async function loadSettlements() {
  loading.value = true
  try {
    settlements.value = await adminApi.settlements()
  } finally {
    loading.value = false
  }
}

async function createSettlement() {
  message.value = ''
  try {
    await adminApi.createSettlement(settleForm.value.project_id, settleForm.value.cost_amount)
    settleForm.value = { project_id: 0, cost_amount: 0 }
    await loadSettlements()
    message.value = '结算单已创建（按收益共享原则生成分账明细）'
  } catch (e: any) {
    message.value = e.message
  }
}

async function confirmSettlement(id: number) {
  await adminApi.confirmSettlement(id)
  await loadSettlements()
  message.value = '结算已确认并生成存证'
}

async function showRecords(id: number) {
  recordTarget.value = id === recordTarget.value ? null : id
  if (recordTarget.value) records.value = await adminApi.settlementRecords(id)
}

async function loadContracts() {
  loading.value = true
  try {
    contracts.value = await adminApi.contracts()
  } finally {
    loading.value = false
  }
}

async function createContract() {
  message.value = ''
  const parties = contractForm.value.parties_text.split('\n').filter(Boolean).map((line) => ({ party: line }))
  try {
    await adminApi.createContract({
      project_id: contractForm.value.project_id,
      contract_type: contractForm.value.contract_type,
      parties,
      content: contractForm.value.content || undefined,
      expire_at: contractForm.value.expire_at || undefined,
    })
    contractForm.value = { project_id: 0, contract_type: '项目合同', parties_text: '', content: '', expire_at: '' }
    showContractForm.value = false
    await loadContracts()
  } catch (e: any) {
    message.value = e.message
  }
}

async function signContract(id: number) {
  await adminApi.signContract(id)
  await loadContracts()
  message.value = '合同已签署并生成存证'
}

async function updateContractStatus(id: number, status: number) {
  await adminApi.updateContractStatus(id, status)
  await loadContracts()
}

async function loadEvidence() {
  loading.value = true
  try {
    const [e, l] = await Promise.all([adminApi.evidence(), adminApi.logs()])
    evidence.value = e
    logs.value = l
  } finally {
    loading.value = false
  }
}

async function loadNotifyUsers() {
  const r = await adminApi.users({ page_size: 100 })
  notifyUsers.value = r.items
}

async function sendNotify() {
  message.value = ''
  try {
    await adminApi.notify(notifyForm.value.user_id, notifyForm.value.title, notifyForm.value.content || undefined)
    notifyForm.value = { user_id: 0, title: '', content: '' }
    message.value = '通知已发送'
  } catch (e: any) {
    message.value = e.message
  }
}

// 社区帖子管理
async function loadCommunityPosts() {
  loading.value = true
  try {
    const res = await adminApi.communityPosts({ keyword: communityPostKeyword.value || undefined, page: pageState.communityPosts, page_size: PAGE_SIZE })
    communityPosts.value = res.items
  } catch { communityPosts.value = [] }
  loading.value = false
}

async function deleteCommunityPost(postId: number) {
  if (!confirm('确定删除该帖子？')) return
  try {
    await adminApi.deleteCommunityPost(postId)
    message.value = '帖子已删除'
    loadCommunityPosts()
  } catch (e: any) { message.value = e.message }
}

// 社交关系管理
async function loadSocialFriendships() {
  loading.value = true
  try { socialFriendships.value = await adminApi.friendships() } catch { socialFriendships.value = [] }
  loading.value = false
}

async function loadSocialMessages() {
  loading.value = true
  try {
    const res = await adminApi.socialMessages({ keyword: socialMsgKeyword.value || undefined, page: pageState.socialMessages })
    socialMessages.value = res.items
  } catch { socialMessages.value = [] }
  loading.value = false
}

// 共创想法管理
async function loadAdminCreations() {
  loading.value = true
  try {
    const res = await adminApi.creations({ page: pageState.adminCreations, page_size: PAGE_SIZE })
    creations.value = res.items
  } catch { creations.value = [] }
  loading.value = false
}

function switchTab(key: string) {
  active.value = key
  message.value = ''
  if (key === 'dashboard') loadDashboard()
  else if (key === 'audits') loadAudits()
  else if (key === 'users') loadUsers()
  else if (key === 'orders') loadOrders()
  else if (key === 'projects') loadProjects()
  else if (key === 'settlements') loadSettlements()
  else if (key === 'contracts') loadContracts()
  else if (key === 'evidence') loadEvidence()
  else if (key === 'notify') loadNotifyUsers()
  else if (key === 'content') loadContent()
  else if (key === 'community-posts') loadCommunityPosts()
  else if (key === 'social') { loadSocialFriendships(); loadSocialMessages() }
  else if (key === 'admin-creations') loadAdminCreations()
}

// 内容管理（系统后台自由配置前台图片/文案）
const banner = ref({ image_url: '', title: '', subtitle: '', badge: '' })
const configMsg = ref('')
async function loadContent() {
  try {
    const cfg = await adminApi.configs()
    const b = cfg.find((c) => c.key === 'home_banner')
    if (b?.value) banner.value = { image_url: b.value.image_url || '', title: b.value.title || '', subtitle: b.value.subtitle || '', badge: b.value.badge || '' }
  } catch { /* 忽略 */ }
}
async function saveBanner() {
  configMsg.value = ''
  try {
    await adminApi.updateConfig('home_banner', banner.value)
    configMsg.value = '首页 Banner 已更新，游客端即时生效'
  } catch (e: any) {
    configMsg.value = e.message
  }
}

// 系统设置
const roles = ref<any[]>([])
const roleInfo = ref<any[]>([])
const roleLabel: Record<string, string> = { tourist: '游客', scenic: '景区', creator: '创作者', operator: '运营方', platform: '平台' }
async function loadSettings() {
  // 角色权限说明（/admin/roles）+ 当前账号角色
  try {
    roleInfo.value = await adminApi.roles()
  } catch { /* 忽略 */ }
  try {
    const me = await authApi.me()
    roles.value = (me.roles ?? []).map((code: string) => ({ code, name: roleLabel[code] || code }))
  } catch { /* 忽略 */ }
}

// ---- 详情查看（真实数据） ----
const detail = ref<{ title: string; kind: string; data: any } | null>(null)
const detailLoading = ref(false)
const previewImg = ref('')

// 全局中文字典（消除英文显示）
const ROLE_LABEL: Record<string, string> = { tourist: '游客', scenic: '景区', creator: '创作者', operator: '运营方', platform: '平台' }
const MODULE_LABEL: Record<string, string> = {
  auth: '认证', user: '个人中心', scenic: '景区', creation: '共创', project: '项目',
  trade: '交易', creator: '创作者', operator: '运营方', admin: '系统后台', site: '站点配置',
}
const TARGET_LABEL: Record<string, string> = {
  scenic_auth: '景区认证', org_auth: '机构认证', creation: '创意', project_plan: '方案',
  project: '项目', review: '评价', order: '订单', settlement: '结算', contract: '合同',
  order_ticket: '电子凭证', scenic_resource: '资源', evidence: '存证', notification: '通知', user: '用户',
}
const PAY_LABEL: Record<string, string> = { wechat: '微信支付', alipay: '支付宝' }
const SUPPORT_LABEL: Record<number, string> = { 1: '支持', 2: '收藏', 3: '意向预约', 4: '意向金', 5: '内测报名' }
const EXP_TYPE_LABEL: Record<string, string> = {
  '亲子': '亲子', '夜游': '夜游', 'NPC互动': 'NPC互动', '沉浸演艺': '沉浸演艺', '研学': '研学',
  '户外挑战': '户外挑战', '情侣约会': '情侣约会', '团队活动': '团队活动', '非遗体验': '非遗体验', '文创市集': '文创市集',
}

const detailLabels: Record<string, string> = {
  id: 'ID', order_no: '订单号', status: '状态', quantity: '数量', unit_price: '单价(元)',
  amount: '总额(元)', discount_amount: '优惠(元)', payable_amount: '实付(元)', pay_method: '支付方式',
  paid_at: '支付时间', created_at: '创建时间', invoice_status: '发票状态', invoice_no: '发票号',
  invoice_title: '发票抬头', nickname: '昵称', phone: '手机号', real_name_verified: '已实名',
  real_name: '真实姓名', id_card_no_masked: '证件号(脱敏)', scenic_name: '关联景区', refund_no: '退款单号', reason: '原因', refunded_at: '退款时间',
  contract_no: '合同编号', contract_type: '合同类型', version: '版本', signed_at: '签署时间', expire_at: '到期时间',
  settlement_no: '结算单号', income_amount: '收入(元)', refund_amount: '退款(元)', cost_amount: '成本(元)', gross_profit: '毛利(元)',
  evidence_no: '存证编号', target_type: '目标类型', target_id: '目标ID', content_hash: '内容哈希',
  module: '模块', action: '动作', ip: 'IP', roles: '角色', title: '标题', description: '描述',
  project_id: '项目ID', project_title: '项目', creator_name: '创作者', operator_name: '运营方',
  buyer: '购买人', quantity_n: '数量', exp_type: '玩法类型', with_whom: '和谁一起',
  price_min: '最低价(元)', price_max: '最高价(元)', duration_min: '时长(分钟)', expect_date: '期望日期',
  support_count: '支持数', intention_count: '意向数', deposit_count: '意向金数', view_count: '浏览数',
  reject_reason: '驳回原因', audit_status: '审核状态', review_status: '审核状态',
  admission_passed: '已准入', expected_launch: '预计上线', target_users: '目标游客',
  fun_score: '趣味分', service_score: '服务分', actor_score: '表演分', price_score: '价格分', safety_score: '安全分',
  recommend: '推荐', improvement: '改进建议', org_name: '机构名称', org_type: '机构类型',
  bank_account: '收款账户', contract_subject: '合同主体', agent_name: '经办人',
  experience_flow: '体验流程', script: '剧本/样稿', team_resume: '团队履历', dev_cycle: '开发周期',
  cost_budget: '成本预算', revenue_suggestion: '收益建议', ip_declaration: 'IP声明', risk_desc: '风险说明',
  review_comment: '审核意见', session_date: '场次日期', start_time: '开始', end_time: '结束',
}

/** 详情值中文化：角色/模块/类型/支付方式/支持类型等英文转中文 */
function prettyValue(label: string, v: any): any {
  if (v === null || v === undefined) return v
  if (label === '角色' && Array.isArray(v)) return v.map((r: string) => ROLE_LABEL[r] || r).join('、')
  if (label === '模块') return MODULE_LABEL[v] ?? v
  if (label === '目标类型') return TARGET_LABEL[v] ?? v
  if (label === '支付方式') return PAY_LABEL[v] ?? v
  if (label === '机构类型') return ROLE_LABEL[v] ?? v
  if (label === '发票状态' && typeof v === 'number') return INVOICE_ST[v] ?? v
  if (label === '已实名' || label === '推荐' || label === '已准入') return v === true ? '是' : v === false ? '否' : v
  return v
}

function isImageUrl(v: any): boolean {
  return typeof v === 'string' && v.length > 0 && (/\.(jpg|jpeg|png|gif|webp)(\?|#|$)/i.test(v) || /^data:image\//.test(v) || v.includes('/uploads/'))
}

function detailRows(data: any, keys: string[]): { label: string; value: any }[] {
  return keys.filter((k) => data?.[k] !== undefined && data?.[k] !== null && data?.[k] !== '').map((k) => ({
    label: detailLabels[k] || k,
    value: data[k],
  }))
}

const ORDER_ST: Record<number, string> = { 0: '待支付', 1: '已支付', 2: '已核销', 3: '已取消', 4: '已退款', 5: '部分退款' }
const INVOICE_ST: Record<number, string> = { 0: '未申请', 1: '已申请', 2: '已开票' }
const AUDIT_ST: Record<number, string> = { 0: '待审核', 1: '已通过', 2: '已驳回' }
const TICKET_ST: Record<number, string> = { 0: '未使用', 1: '已核销', 2: '已退款' }
const PAY_ST: Record<number, string> = { 0: '待支付', 1: '成功', 2: '失败' }
const REFUND_ST: Record<number, string> = { 0: '待处理', 1: '已退款', 2: '已驳回' }
const SETTLE_ST: Record<number, string> = { 0: '待确认', 1: '已确认', 2: '已结算' }
const CONTRACT_ST: Record<number, string> = { 0: '草拟', 1: '签署中', 2: '已签署', 3: '已履约', 4: '争议', 5: '终止' }
const SUPPORT_ST: Record<number, string> = { 1: '支持', 2: '收藏', 3: '意向预约', 4: '意向金', 5: '内测报名' }

async function openDetail(kind: string, id: number, title: string) {
  detail.value = { kind, data: null, title }
  detailLoading.value = true
  try {
    let data: any = null
    if (kind === 'order') data = await adminApi.orderDetail(id)
    else if (kind === 'project') data = await adminApi.projectDetail(id)
    else if (kind === 'creation') data = await adminApi.creationDetail(id)
    else if (kind === 'log') data = await adminApi.logDetail(id)
    if (data) detail.value = { kind, data, title }
  } catch (e: any) {
    message.value = e.message
    detail.value = null
  } finally {
    detailLoading.value = false
  }
}

async function openAuditDetail(a: AuditItem) {
  detail.value = { kind: 'audit-detail', data: null, title: a.title }
  detailLoading.value = true
  try {
    const data = await adminApi.auditDetail(a.target_type, a.target_id)
    detail.value = { kind: 'audit-detail', data, title: a.title }
  } catch (e: any) {
    message.value = e.message
    detail.value = null
  } finally {
    detailLoading.value = false
  }
}

async function issueInvoice(orderId: number) {
  message.value = ''
  try {
    const r = await adminApi.issueInvoice(orderId)
    message.value = `发票已开具：${r.invoice_no}`
    detail.value = null
    await loadOrders()
  } catch (e: any) {
    message.value = e.message
  }
}

function showLocalDetail(kind: string, data: any, title: string) {
  detail.value = { kind, data, title }
}

const detailViewRows = computed(() => {
  if (!detail.value?.data) return []
  const kind = detail.value.kind
  const d = detail.value.data
  let rows: { label: string; value: any }[] = []
  if (kind === 'user') rows = detailRows(d, ['id', 'nickname', 'phone', 'roles', 'scenic_name', 'real_name_verified', 'real_name', 'id_card_no_masked', 'status', 'created_at'])
  else if (kind === 'refund') rows = detailRows(d, ['id', 'refund_no', 'order_id', 'amount', 'reason', 'status', 'created_at'])
  else if (kind === 'settlement') rows = detailRows(d, ['id', 'settlement_no', 'project_id', 'income_amount', 'refund_amount', 'cost_amount', 'gross_profit', 'status', 'created_at'])
  else if (kind === 'contract') rows = detailRows(d, ['id', 'contract_no', 'project_id', 'contract_type', 'status', 'version', 'signed_at', 'expire_at', 'created_at'])
  else if (kind === 'evidence') rows = detailRows(d, ['id', 'evidence_no', 'target_type', 'target_id', 'content_hash', 'created_at'])
  else if (kind === 'audit') rows = detailRows(d, ['title', 'summary', 'submitter_name', 'submitter_phone', 'created_at'])
  else if (kind === 'audit-detail') rows = detailRows(d, ['type_label', 'scenic_name', 'project_title', 'org_name', 'org_type', 'bank_account', 'contract_subject', 'agent_name', 'review_status', 'review_comment', 'created_at'])
  else if (kind === 'order') rows = detailRows(d, ['order_no', 'status', 'quantity', 'unit_price', 'amount', 'discount_amount', 'payable_amount', 'pay_method', 'paid_at', 'created_at', 'invoice_status', 'invoice_no', 'invoice_title'])
  else if (kind === 'project') rows = detailRows(d, ['id', 'title', 'description', 'target_users', 'price', 'status', 'expected_launch', 'admission_passed', 'scenic_name', 'creator_name', 'operator_name', 'created_at'])
  else if (kind === 'creation') rows = detailRows(d, ['id', 'title', 'content', 'exp_type', 'with_whom', 'price_min', 'price_max', 'duration_min', 'expect_date', 'status', 'support_count', 'intention_count', 'deposit_count', 'view_count', 'reject_reason', 'created_at', 'scenic_name'])
  else if (kind === 'log') rows = detailRows(d, ['id', 'module', 'action', 'target_type', 'target_id', 'ip', 'created_at'])
  // 状态字段转文本 + 全字段中文化
  const statusMap = kind === 'order' ? ORDER_ST : kind === 'settlement' ? SETTLE_ST : kind === 'contract' ? CONTRACT_ST : kind === 'user' ? { 1: '正常', 0: '禁用' } : null
  return rows.map((r) => {
    let v = r.value
    if (r.label === '状态' && statusMap && typeof v === 'number') v = (statusMap as Record<number, string>)[v] ?? v
    if ((r.label === '审核状态') && typeof v === 'number') v = AUDIT_ST[v] ?? v
    v = prettyValue(r.label, v)
    return { label: r.label, value: v }
  })
})

function fmt(v: any) {
  if (v === null || v === undefined || v === '') return '—'
  if (typeof v === 'object') return JSON.stringify(v)
  return String(v)
}

onMounted(() => switchTab(active.value))
</script>

<template>
  <div class="admin-main">
    <div v-if="message" class="toast glass-card">{{ message }}</div>

    <!-- 看板 -->
    <div v-if="active === 'dashboard'" class="ws-body">
      <div v-if="loading" class="glass-card empty">加载中…</div>
      <template v-else-if="stats">
        <div class="glass-card ws-card">
          <div class="ws-card__title">平台总览</div>
          <div class="kpis">
            <div class="kpi"><span class="kpi__v">{{ stats.user_total }}</span><span class="kpi__l">用户总数</span></div>
            <div class="kpi"><span class="kpi__v">+{{ stats.user_new_7d }}</span><span class="kpi__l">近7日新增</span></div>
            <div class="kpi"><span class="kpi__v">{{ stats.creation_total }}</span><span class="kpi__l">共创想法</span></div>
            <div class="kpi"><span class="kpi__v">{{ stats.project_total }}</span><span class="kpi__l">项目</span></div>
          </div>
          <div class="kpis">
            <div class="kpi"><span class="kpi__v">{{ stats.project_operating }}</span><span class="kpi__l">运营中</span></div>
            <div class="kpi"><span class="kpi__v">{{ stats.order_total }}</span><span class="kpi__l">订单</span></div>
            <div class="kpi"><span class="kpi__v kpi__v--money">¥{{ stats.order_paid_amount }}</span><span class="kpi__l">已支付</span></div>
            <div class="kpi"><span class="kpi__v kpi__v--money">¥{{ stats.gross_profit_total }}</span><span class="kpi__l">毛利</span></div>
          </div>
          <p class="tips text-secondary">退款总额 ¥{{ stats.refund_total }} · 数据实时统计</p>
        </div>

        <div class="glass-card ws-card">
          <div class="ws-card__title">平台数据构成</div>
          <div class="bar-row">
            <span class="bar-label">用户</span>
            <div class="bar"><div class="bar__fill bar__fill--blue" :style="{ width: barPct(stats.user_total, stats.user_total) + '%' }"></div></div>
            <span class="bar-val">{{ stats.user_total }}</span>
          </div>
          <div class="bar-row">
            <span class="bar-label">创意</span>
            <div class="bar"><div class="bar__fill" :style="{ width: barPct(stats.creation_total, stats.user_total) + '%' }"></div></div>
            <span class="bar-val">{{ stats.creation_total }}</span>
          </div>
          <div class="bar-row">
            <span class="bar-label">项目</span>
            <div class="bar"><div class="bar__fill" :style="{ width: barPct(stats.project_total, stats.user_total) + '%' }"></div></div>
            <span class="bar-val">{{ stats.project_total }}</span>
          </div>
          <div class="bar-row">
            <span class="bar-label">订单</span>
            <div class="bar"><div class="bar__fill" :style="{ width: barPct(stats.order_total, stats.user_total) + '%' }"></div></div>
            <span class="bar-val">{{ stats.order_total }}</span>
          </div>
          <p class="tips text-secondary">创意转项目率：{{ stats.project_total && stats.creation_total ? Math.round(stats.project_total / stats.creation_total * 100) : 0 }}% · 近 7 日新增用户 +{{ stats.user_new_7d }}</p>
        </div>
      </template>
    </div>

    <!-- 审核 -->
    <div v-else-if="active === 'audits'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">审核中心</span>
          <select v-model="auditType" class="glass-input glass-input--sm" @change="loadAudits">
            <option value="">全部类型</option>
            <option v-for="(label, k) in AUDIT_TYPE_LABEL" :key="k" :value="k">{{ label }}</option>
          </select>
        </div>
        <div v-if="!audits.length" class="empty-inline text-secondary">暂无待审核项</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>类型</th><th>标题 / 摘要</th><th>提交人</th><th>时间</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="a in pageItems(audits, 'audits')" :key="a.target_type + a.target_id" @click="openAuditDetail(a)">
              <td><span class="glass-badge">{{ AUDIT_TYPE_LABEL[a.target_type] || a.target_type }}</span></td>
              <td><div class="cell-main">{{ a.title }}</div><div class="cell-sub ellipsis-2">{{ a.summary }}</div></td>
              <td><span class="cell-sub">{{ a.submitter_name || '—' }}<br />{{ a.submitter_phone || '' }}</span></td>
              <td><span class="cell-sub">{{ a.created_at?.slice(0, 16) }}</span></td>
              <td class="row-actions">
                <template v-if="auditTarget === a">
                  <input v-model="auditComment" class="glass-input glass-input--sm" style="width: 150px" placeholder="审核意见" @click.stop />
                  <button class="glass-btn glass-btn--sm glass-btn--primary" @click.stop="decide(1)">通过</button>
                  <button class="glass-btn glass-btn--sm" @click.stop="decide(2)">驳回</button>
                </template>
                <button v-else class="glass-btn glass-btn--sm" @click.stop="auditTarget = a">处理</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="audits.length" v-model:page="pageState.audits" />
      </div>

      <!-- 举报处理 -->
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">举报处理</span>
          <span class="glass-badge">{{ modReports.filter(r => r.status === 0).length }} 待处理</span>
        </div>
        <div v-if="!modReports.length" class="empty-inline text-secondary">暂无举报</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>类型</th><th>举报人</th><th>被举报内容/人</th><th>原因</th><th>状态</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="r in modReports" :key="r.id">
              <td><span class="glass-badge">{{ r.target_type_label }}</span></td>
              <td><span class="cell-sub">{{ r.reporter?.nickname }}<br />{{ r.reporter?.phone }}</span></td>
              <td><div class="cell-main">{{ r.target_owner?.nickname || r.target_type_label }}</div><div class="cell-sub">#{{ r.target_id }}</div></td>
              <td><span class="cell-sub">{{ r.reason }}</span></td>
              <td><span class="glass-badge">{{ ['待处理', '已处理', '已驳回'][r.status] || r.status }}</span></td>
              <td class="row-actions">
                <template v-if="r.status === 0">
                  <button class="glass-btn glass-btn--sm glass-btn--primary" @click.stop="handleModReport(r.id, 1)">处理</button>
                  <button class="glass-btn glass-btn--sm" @click.stop="handleModReport(r.id, 2)">驳回</button>
                </template>
                <span v-else class="cell-sub">已办结</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 用户 -->
    <div v-else-if="active === 'users'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">用户管理</span>
          <div class="ws-card__filters">
            <select v-model="userRoleFilter" class="glass-input glass-input--sm" @change="loadUsers">
              <option value="">全部角色</option>
              <option v-for="r in allRoles" :key="r.code" :value="r.code">{{ r.label }}</option>
            </select>
            <input v-model="userKeyword" class="glass-input glass-input--sm" placeholder="手机号/昵称" @keyup.enter="loadUsers" />
            <button class="glass-btn glass-btn--sm glass-btn--primary" @click="showAddUser = !showAddUser">{{ showAddUser ? '收起' : '+ 新增用户' }}</button>
          </div>
        </div>

        <!-- 新增用户表单 -->
        <div v-if="showAddUser" class="add-user-form">
          <div class="form__row">
            <input v-model="newUser.phone" class="glass-input" placeholder="手机号（必填）" maxlength="11" />
            <input v-model="newUser.nickname" class="glass-input" placeholder="昵称（选填）" />
          </div>
          <div class="form__row">
            <input v-model="newUser.real_name" class="glass-input" placeholder="真实姓名（选填，填则自动实名）" />
            <input v-model="newUser.id_card_no" class="glass-input" placeholder="身份证号（选填，18位）" maxlength="18" />
          </div>
          <div class="role-select">
            <span class="role-select__label">分配角色：</span>
            <label v-for="r in allRoles" :key="r.code" class="role-select__item">
              <input type="checkbox" :checked="newUser.role_codes.includes(r.code)" @change="toggleRole(r.code)" />
              <span>{{ r.label }}</span>
            </label>
          </div>
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="addUser">创建用户</button>
        </div>

        <div v-if="!users.length" class="empty-inline text-secondary">暂无用户</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>ID</th><th>昵称 / 手机号</th><th>角色</th><th>关联景区</th><th>实名</th><th>状态</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="u in pageItems(users, 'users')" :key="u.id" @click="showLocalDetail('user', u, '用户详情')">
              <td><span class="cell-sub">#{{ u.id }}</span></td>
              <td><div class="cell-main">{{ u.nickname || '游客' }}</div><div class="cell-sub">{{ u.phone }}</div></td>
              <td><span v-for="r in u.roles" :key="r" class="glass-badge">{{ ROLE_LABEL[r] || r }}</span></td>
              <td><span v-if="u.scenic_name" class="glass-badge badge-on">{{ u.scenic_name }}</span><span v-else class="cell-sub">—</span></td>
              <td><span :class="u.real_name_verified ? 'text-accent' : 'cell-sub'">{{ u.real_name_verified ? '已实名' : '未实名' }}</span></td>
              <td><span :class="u.status === 1 ? 'text-accent' : 'text-danger'">{{ u.status === 1 ? '正常' : '禁用' }}</span></td>
              <td class="row-actions">
                <button class="glass-btn glass-btn--sm" :class="{ 'glass-btn--danger': u.status === 1 }" @click.stop="toggleUser(u)">
                  {{ u.status === 1 ? '禁用' : '启用' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="users.length" v-model:page="pageState.users" />
      </div>
    </div>

    <!-- 订单退款 -->
    <div v-else-if="active === 'orders'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">订单</span>
          <select v-model="orderStatus" class="glass-input glass-input--sm" @change="loadOrders">
            <option :value="null">全部状态</option>
            <option v-for="(label, k) in ORDER_STATUS_LABEL" :key="k" :value="Number(k)">{{ label }}</option>
          </select>
        </div>
        <div v-if="!orders.length" class="empty-inline text-secondary">暂无订单</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>订单号</th><th>买家</th><th>金额</th><th>状态</th><th>时间</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="o in pageItems(orders, 'orders')" :key="o.id" @click="openDetail('order', o.id, '订单详情')">
              <td><span class="cell-main">{{ o.order_no }}</span></td>
              <td><span class="cell-sub">用户 #{{ o.user_id }}</span></td>
              <td><span class="cell-num">¥{{ o.payable_amount }}</span> <span class="cell-sub">×{{ o.quantity }}</span></td>
              <td><span class="glass-badge" :class="{ 'badge-on': o.status === 1 || o.status === 2 }">{{ ORDER_STATUS_LABEL[o.status] || o.status }}</span></td>
              <td><span class="cell-sub">{{ o.created_at?.slice(0, 16) }}</span></td>
              <td class="row-actions">
                <button v-if="[1, 2].includes(o.status)" class="glass-btn glass-btn--sm" @click.stop="adminRefund(o.id)">后台退款</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="orders.length" v-model:page="pageState.orders" />
      </div>
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">退款处理</span>
          <select v-model="refundStatus" class="glass-input glass-input--sm" @change="loadOrders">
            <option :value="null">全部</option>
            <option :value="0">待处理</option>
            <option :value="1">已退款</option>
            <option :value="2">已驳回</option>
          </select>
        </div>
        <div v-if="!refunds.length" class="empty-inline text-secondary">暂无退款</div>
        <div v-if="!refunds.length" class="empty-inline text-secondary">暂无退款</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>退款单号</th><th>关联订单</th><th>金额</th><th>原因</th><th>状态</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="r in pageItems(refunds, 'refunds')" :key="r.id" @click="showLocalDetail('refund', r, '退款详情')">
              <td><span class="cell-main">{{ r.refund_no }}</span></td>
              <td><span class="cell-sub">#{{ r.order_id }}</span></td>
              <td><span class="cell-num">¥{{ r.amount }}</span></td>
              <td><span class="cell-sub ellipsis-2">{{ r.reason || '—' }}</span></td>
              <td><span class="glass-badge">{{ REFUND_STATUS_LABEL[r.status] }}</span></td>
              <td class="row-actions">
                <template v-if="r.status === 0">
                  <input v-model="refundReason" class="glass-input glass-input--sm" style="width: 130px" placeholder="备注" @click.stop />
                  <button class="glass-btn glass-btn--sm glass-btn--primary" @click.stop="handleRefund(r.id, 1)">同意</button>
                  <button class="glass-btn glass-btn--sm" @click.stop="handleRefund(r.id, 2)">驳回</button>
                </template>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="refunds.length" v-model:page="pageState.refunds" />
      </div>
    </div>

    <!-- 项目 -->
    <div v-else-if="active === 'projects'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">项目管理</span>
          <button class="glass-btn" @click="showProjForm = !showProjForm">{{ showProjForm ? '收起' : '+ 立项' }}</button>
        </div>
        <div v-if="showProjForm" class="form">
          <input v-model="projForm.title" class="glass-input" placeholder="项目名称" />
          <textarea v-model="projForm.description" class="glass-input" rows="2" placeholder="项目描述"></textarea>
          <input v-model="projForm.target_users" class="glass-input" placeholder="目标游客" />
          <div class="form__row">
            <input v-model.number="projForm.price" type="number" class="glass-input" placeholder="预计价格" />
            <select v-model.number="projForm.scenic_area_id" class="glass-input">
              <option :value="0">选择目标景区</option>
              <option v-for="a in scenicAreas" :key="a.id" :value="a.id">{{ a.name }}</option>
            </select>
          </div>
          <select v-model.number="projForm.creation_id" class="glass-input">
            <option :value="0">关联游客想法（可选）</option>
            <option v-for="c in creations" :key="c.id" :value="c.id">{{ c.title }}</option>
          </select>
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="createProject">立项</button>
        </div>
        <div v-if="!projects.length" class="empty-inline text-secondary">暂无项目</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>项目名称</th><th>状态</th><th>价格</th><th>准入</th><th>创建时间</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="p in pageItems(projects, 'projects')" :key="p.id" @click="openDetail('project', p.id, '项目详情')">
              <td><div class="cell-main">{{ p.title }}</div><div class="cell-sub ellipsis-2">{{ p.description || '—' }}</div></td>
              <td><span class="glass-badge">{{ PROJECT_STATUS_LABEL[p.status] || p.status }}</span></td>
              <td><span class="cell-num">{{ p.price ? '¥' + p.price : '—' }}</span></td>
              <td><span v-if="p.admission_passed" class="badge-on">已准入</span><span v-else class="cell-sub">未准入</span></td>
              <td><span class="cell-sub">{{ p.created_at?.slice(0, 10) }}</span></td>
              <td class="row-actions">
                <button v-if="!p.admission_passed" class="glass-btn glass-btn--sm glass-btn--primary" @click.stop="openAdmission(p.id)">通过准入</button>
                <button class="glass-btn glass-btn--sm" @click.stop="stageTarget = p.id">阶段</button>
                <button class="glass-btn glass-btn--sm" @click.stop="logTarget = p.id">日志</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="projects.length" v-model:page="pageState.projects" />
        <div v-if="stageTarget" class="form form--inline">
          <select v-model="stageForm.to_status" class="glass-input">
            <option value="" disabled>目标阶段</option>
            <option v-for="s in stageOptions" :key="s" :value="s">{{ PROJECT_STATUS_LABEL[s] || s }}</option>
          </select>
          <input v-model="stageForm.comment" class="glass-input" placeholder="备注" />
          <button class="glass-btn glass-btn--sm glass-btn--primary" @click="advanceStage">确认推进</button>
          <button class="glass-btn glass-btn--sm" @click="stageTarget = null; stageForm = { id: 0, to_status: '', comment: '' }">取消</button>
        </div>
        <div v-if="logTarget" class="form form--inline">
          <input v-model="logForm.content" class="glass-input" placeholder="更新内容" />
          <button class="glass-btn glass-btn--sm glass-btn--primary" @click="appendLog">追加日志</button>
          <button class="glass-btn glass-btn--sm" @click="logTarget = null; logForm = { id: 0, content: '' }">取消</button>
        </div>

        <!-- 12 项准入核查确认 -->
        <div v-if="admissionTarget != null" class="admission-panel">
          <div class="ws-card__title">项目准入核查（12 项 · 全部确认方可上线售卖）</div>
          <div class="admission-list">
            <label v-for="item in ADMISSION_ITEMS" :key="item.key" class="admission-item">
              <input type="checkbox" v-model="admissionChecklist[item.key]" :checked="admissionChecklist[item.key]" />
              <span>{{ item.label }}</span>
            </label>
          </div>
          <div class="form form--inline">
            <button class="glass-btn glass-btn--sm glass-btn--primary" @click="submitAdmission">全部确认，通过准入</button>
            <button class="glass-btn glass-btn--sm" @click="admissionTarget = null">取消</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 结算 -->
    <div v-else-if="active === 'settlements'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">财务结算</span>
          <button class="glass-btn" @click="createSettlement">创建结算单</button>
        </div>
        <div class="form form--inline">
          <select v-model.number="settleForm.project_id" class="glass-input">
            <option :value="0" disabled>选择项目</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.title }}</option>
          </select>
          <input v-model.number="settleForm.cost_amount" type="number" class="glass-input" placeholder="成本" />
        </div>
        <div v-if="!settlements.length" class="empty-inline text-secondary">暂无结算单</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>结算单号</th><th>项目</th><th>收入</th><th>成本</th><th>毛利</th><th>状态</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="s in pageItems(settlements, 'settlements')" :key="s.id" @click="showLocalDetail('settlement', s, '结算详情')">
              <td><span class="cell-main">{{ s.settlement_no }}</span></td>
              <td><span class="cell-sub">项目 #{{ s.project_id }}</span></td>
              <td><span class="cell-num">¥{{ s.income_amount }}</span></td>
              <td><span class="cell-sub">¥{{ s.cost_amount }}</span></td>
              <td><span class="cell-num text-primary">¥{{ s.gross_profit }}</span></td>
              <td><span class="glass-badge">{{ SETTLEMENT_STATUS_LABEL[s.status] || s.status }}</span></td>        <td class="row-actions">
                <button class="glass-btn glass-btn--sm" @click.stop="showRecords(s.id)">{{ recordTarget === s.id ? '收起' : '分账' }}</button>
                <button v-if="s.status === 0" class="glass-btn glass-btn--sm glass-btn--primary" @click.stop="confirmSettlement(s.id)">确认结算</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="settlements.length" v-model:page="pageState.settlements" />
        <div v-if="recordTarget" class="records">
          <div v-for="r in records" :key="r.id" class="record">
            <span class="glass-badge">{{ r.role }}</span>
            <span class="record__amount">¥{{ r.amount }} <span class="text-secondary">税 ¥{{ r.tax_amount }}</span></span>
            <span class="text-secondary">{{ r.status === 0 ? '待结算' : r.status === 1 ? '已结算' : '异常' }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 合同 -->
    <div v-else-if="active === 'contracts'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">合同与授权</span>
          <button class="glass-btn" @click="showContractForm = !showContractForm">{{ showContractForm ? '收起' : '+ 创建' }}</button>
        </div>
        <div v-if="showContractForm" class="form">
          <select v-model.number="contractForm.project_id" class="glass-input">
            <option :value="0" disabled>选择项目</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.title }}</option>
          </select>
          <select v-model="contractForm.contract_type" class="glass-input">
            <option>项目合同</option><option>授权合同</option><option>劳务合同</option>
          </select>
          <textarea v-model="contractForm.parties_text" class="glass-input" rows="2" placeholder="合同主体（每行一个，如：景区-云溪古村）"></textarea>
          <textarea v-model="contractForm.content" class="glass-input" rows="2" placeholder="合同内容摘要"></textarea>
          <input v-model="contractForm.expire_at" type="date" class="glass-input" />
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="createContract">创建合同</button>
        </div>
        <div v-if="!contracts.length" class="empty-inline text-secondary">暂无合同</div>
        <div v-if="!contracts.length" class="empty-inline text-secondary">暂无合同</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>合同编号</th><th>类型</th><th>主体</th><th>状态</th><th>版本</th><th>到期</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="c in pageItems(contracts, 'contracts')" :key="c.id" @click="showLocalDetail('contract', c, '合同详情')">
              <td><span class="cell-main">{{ c.contract_no }}</span></td>
              <td><span class="glass-badge">{{ c.contract_type || '—' }}</span></td>
              <td><span class="cell-sub ellipsis-2">{{ (c.parties || []).map((p: any) => p.party || p.role).join('、') || '—' }}</span></td>
              <td><span class="glass-badge">{{ c.status_label }}</span></td>
              <td><span class="cell-sub">v{{ c.version }}</span></td>
              <td><span class="cell-sub">{{ c.expire_at || '—' }}</span></td>
              <td class="row-actions">               <button v-if="c.status === 1" class="glass-btn glass-btn--sm glass-btn--primary" @click.stop="signContract(c.id)">签署</button>
                <button v-if="c.status === 2" class="glass-btn glass-btn--sm" @click.stop="updateContractStatus(c.id, 3)">履约</button>
                <button v-if="c.status === 3" class="glass-btn glass-btn--sm" @click.stop="updateContractStatus(c.id, 5)">终止</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="contracts.length" v-model:page="pageState.contracts" />
      </div>
    </div>

    <!-- 存证日志 -->
    <div v-else-if="active === 'evidence'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">关键操作存证</div>
        <div v-if="!evidence.length" class="empty-inline text-secondary">暂无存证</div>
        <div v-if="!evidence.length" class="empty-inline text-secondary">暂无存证</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>存证编号</th><th>类型</th><th>内容摘要</th><th>时间</th></tr>
          </thead>
          <tbody>
            <tr v-for="e in pageItems(evidence, 'evidence')" :key="e.id" @click="showLocalDetail('evidence', e, '存证详情')">
              <td><span class="cell-main">{{ e.evidence_no }}</span></td>
              <td><span class="glass-badge">{{ TARGET_LABEL[e.target_type] || e.target_type }}</span></td>
              <td><span class="cell-sub ellipsis-2">{{ JSON.stringify(e.content_json) }}</span></td>
              <td><span class="cell-sub">{{ e.created_at?.slice(0, 16) }}</span></td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="evidence.length" v-model:page="pageState.evidence" />
      </div>
      <div class="glass-card ws-card">
        <div class="ws-card__title">操作日志</div>
        <div v-if="!logs.length" class="empty-inline text-secondary">暂无日志</div>
        <div v-if="!logs.length" class="empty-inline text-secondary">暂无日志</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>模块</th><th>动作</th><th>目标</th><th>操作人</th><th>时间</th></tr>
          </thead>
          <tbody>
            <tr v-for="l in pageItems(logs, 'logs')" :key="l.id" @click="openDetail('log', l.id, '操作日志详情')">
              <td><span class="glass-badge">{{ MODULE_LABEL[l.module] || l.module }}</span></td>
              <td><span class="cell-main">{{ l.action }}</span></td>
              <td><span class="cell-sub">{{ l.target_type ? (TARGET_LABEL[l.target_type] || l.target_type) : '—' }}<template v-if="l.target_id"> #{{ l.target_id }}</template></span></td>
              <td><span class="cell-sub">用户 #{{ l.user_id ?? '—' }}</span></td>
              <td><span class="cell-sub">{{ l.created_at?.slice(0, 16) }}</span></td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="logs.length" v-model:page="pageState.logs" />
      </div>
    </div>

    <!-- 通知 -->
    <div v-else-if="active === 'notify'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">发送站内通知</div>
        <div class="form">
          <select v-model.number="notifyForm.user_id" class="glass-input">
            <option :value="0" disabled>选择接收用户</option>
            <option v-for="u in notifyUsers" :key="u.id" :value="u.id">{{ u.nickname || u.phone }}（{{ u.phone }}）</option>
          </select>
          <input v-model="notifyForm.title" class="glass-input" placeholder="通知标题" />
          <textarea v-model="notifyForm.content" class="glass-input" rows="2" placeholder="通知内容"></textarea>
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="sendNotify">发送</button>
        </div>
      </div>
    </div>

    <!-- 内容管理 -->
    <div v-else-if="active === 'content'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">游客端首页 Banner（图片可自由配置）</div>
        <p class="tips text-secondary">参考后台可配置模式：Banner 图片支持本地上传或 URL，配置后游客端首页即时展示。</p>
        <div class="form">
          <FileUpload v-model="banner.image_url" label="Banner 背景图" />
          <input v-model="banner.badge" class="glass-input" placeholder="徽标文案（如：精选体验）" />
          <input v-model="banner.title" class="glass-input" placeholder="主标题" />
          <input v-model="banner.subtitle" class="glass-input" placeholder="副标题/宣传语" />
          <button class="glass-btn glass-btn--primary glass-btn--block" @click="saveBanner">保存配置</button>
          <p v-if="configMsg" class="tips text-accent">{{ configMsg }}</p>
        </div>
        <div class="banner-preview" v-if="banner.image_url">
          <img :src="banner.image_url" alt="Banner 预览" />
          <div class="banner-preview__mask">
            <span class="banner-preview__badge">{{ banner.badge || '精选体验' }}</span>
            <span class="banner-preview__title">{{ banner.title || '标题' }}</span>
            <span class="banner-preview__sub">{{ banner.subtitle || '副标题' }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 系统设置 -->
    <div v-else-if="active === 'settings'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">角色字典（RBAC）</div>
        <p class="tips text-secondary">一个账号可拥有多个角色，对应不同工作台：游客端为默认角色，景区/创作者/运营方为合作方用户后台，平台为系统后台。</p>
        <div class="role-grid">
          <div v-for="(label, code) in roleLabel" :key="code" class="role-chip">
            <span class="glass-badge">{{ code }}</span>
            <span>{{ label }}</span>
          </div>
        </div>
        <template v-if="roleInfo.length">
          <div v-for="r in roleInfo" :key="r.code" class="role-perm">
            <strong>{{ r.name }}（{{ r.code }}）</strong>
            <span v-for="a in r.access" :key="a" class="perm-item">{{ a }}</span>
          </div>
        </template>
      </div>
      <div class="glass-card ws-card">
        <div class="ws-card__title">当前账号权限</div>
        <div class="form">
          <div class="role-grid">
            <span v-for="r in roles" :key="r.code" class="glass-badge badge-on">{{ r.name }}（{{ r.code }}）</span>
          </div>
          <p class="tips text-secondary">账号：{{ notifyUsers[0]?.phone || '—' }} · 系统后台仅限 platform 角色访问</p>
        </div>
      </div>
      <div class="glass-card ws-card">
        <div class="ws-card__title">文件上传管理</div>
        <p class="tips text-secondary">景区认证材料、资源图片、创作者/运营方资质均支持本地上传（≤ 8MB，jpg/png/gif/webp/pdf/doc）。文件保存于后端 uploads 目录并通过 /uploads 静态托管。</p>
      </div>
    </div>

    <!-- 社区帖子管理 -->
    <div v-else-if="active === 'community-posts'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">社区帖子管理</span>
          <div class="ws-card__filters">
            <input v-model="communityPostKeyword" class="glass-input glass-input--sm" placeholder="搜索帖子标题/内容" @keyup.enter="loadCommunityPosts" />
            <button class="glass-btn glass-btn--sm glass-btn--primary" @click="loadCommunityPosts">搜索</button>
          </div>
        </div>
        <div v-if="!communityPosts.length" class="empty-inline text-secondary">暂无帖子</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>标题</th><th>作者</th><th>互动</th><th>时间</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="post in communityPosts" :key="post.id">
              <td><div class="cell-main">{{ post.title }}</div><div class="cell-sub ellipsis-2">{{ post.content?.substring(0, 60) }}</div></td>
              <td><span class="cell-sub">{{ post.author?.nickname || '—' }}</span></td>
              <td><span class="cell-sub">👍{{ post.like_count }} · 💬{{ post.comment_count }}</span></td>
              <td><span class="cell-sub">{{ post.created_at?.slice(0, 16) }}</span></td>
              <td class="row-actions">
                <button class="glass-btn glass-btn--sm glass-btn--danger" @click="deleteCommunityPost(post.id)">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="communityPosts.length" v-model:page="pageState.communityPosts" />
      </div>
    </div>

    <!-- 社交关系管理 -->
    <div v-else-if="active === 'social'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">好友关系</div>
        <div v-if="!socialFriendships.length" class="empty-inline text-secondary">暂无好友关系</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>发起人</th><th>接收人</th><th>状态</th><th>时间</th></tr>
          </thead>
          <tbody>
            <tr v-for="f in socialFriendships" :key="f.id">
              <td><span class="cell-sub">{{ f.requester_name || '用户 #' + f.requester_id }}</span></td>
              <td><span class="cell-sub">{{ f.addressee_name || '用户 #' + f.addressee_id }}</span></td>
              <td><span class="glass-badge">{{ f.status === 1 ? '好友' : f.status === 0 ? '待处理' : '已拒绝' }}</span></td>
              <td><span class="cell-sub">{{ f.created_at?.slice(0, 16) }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="glass-card ws-card">
        <div class="ws-card__head">
          <span class="ws-card__title">私信记录</span>
          <div class="ws-card__filters">
            <input v-model="socialMsgKeyword" class="glass-input glass-input--sm" placeholder="搜索消息内容" @keyup.enter="loadSocialMessages" />
            <button class="glass-btn glass-btn--sm glass-btn--primary" @click="loadSocialMessages">搜索</button>
          </div>
        </div>
        <div v-if="!socialMessages.length" class="empty-inline text-secondary">暂无消息</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>发送方</th><th>接收方</th><th>内容</th><th>时间</th></tr>
          </thead>
          <tbody>
            <tr v-for="m in socialMessages" :key="m.id">
              <td><span class="cell-sub">用户 #{{ m.from_user_id }}</span></td>
              <td><span class="cell-sub">用户 #{{ m.to_user_id }}</span></td>
              <td><span class="cell-sub ellipsis-2">{{ m.content?.substring(0, 50) }}</span></td>
              <td><span class="cell-sub">{{ m.created_at?.slice(0, 16) }}</span></td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="socialMessages.length" v-model:page="pageState.socialMessages" />
      </div>
    </div>

    <!-- 共创想法管理 -->
    <div v-else-if="active === 'admin-creations'" class="ws-body">
      <div class="glass-card ws-card">
        <div class="ws-card__title">共创想法管理</div>
        <div v-if="!creations.length" class="empty-inline text-secondary">暂无想法</div>
        <table v-else class="data-table">
          <thead>
            <tr><th>标题</th><th>内容摘要</th><th>支持数</th><th>状态</th><th class="row-actions">操作</th></tr>
          </thead>
          <tbody>
            <tr v-for="c in creations" :key="c.id" @click="openDetail('creation', c.id, '创意详情')">
              <td><div class="cell-main">{{ c.title }}</div></td>
              <td><span class="cell-sub ellipsis-2">{{ c.content?.substring(0, 80) }}</span></td>
              <td><span class="cell-num">{{ c.support_count }}</span></td>
              <td><span class="glass-badge">{{ c.status }}</span></td>
              <td class="row-actions">
                <button class="glass-btn glass-btn--sm" @click.stop="openDetail('creation', c.id, '创意详情')">详情</button>
              </td>
            </tr>
          </tbody>
        </table>
        <Pagination :total="creations.length" v-model:page="pageState.adminCreations" />
      </div>
    </div>

    <!-- 详情弹窗（真实数据） -->
    <DetailModal :visible="!!detail" :title="detail?.title || ''" width="560px" @close="detail = null">
      <template v-if="detail && detail.data">
        <div v-if="detailLoading" class="text-secondary">加载中…</div>
        <template v-else>
          <div class="d-table">
            <div v-for="row in detailViewRows" :key="row.label" class="d-row">
              <span class="d-label">{{ row.label }}</span>
              <span v-if="isImageUrl(row.value)" class="d-value">
                <img :src="row.value" class="d-img" alt="预览" @click.stop="previewImg = row.value" />
              </span>
              <span v-else class="d-value">{{ fmt(row.value) }}</span>
            </div>
          </div>
          <!-- 大图预览 -->
          <div v-if="previewImg" class="img-preview" @click="previewImg = ''">
            <img :src="previewImg" alt="大图" />
            <span class="img-preview__close">点击关闭</span>
          </div>

          <!-- 订单：购买人/项目场次/凭证/支付/退款 -->
          <template v-if="detail.kind === 'order'">
            <div class="d-block" v-if="detail.data.buyer">
              <div class="d-block__title">购买人</div>
              <div class="d-chips"><span class="glass-badge">{{ detail.data.buyer.nickname }}</span><span class="glass-badge">{{ detail.data.buyer.phone }}</span></div>
            </div>
            <div class="d-block" v-if="detail.data.project">
              <div class="d-block__title">项目 / 场次</div>
              <p class="d-text">{{ detail.data.project.title }}<span v-if="detail.data.session"> · {{ detail.data.session.session_date }} {{ detail.data.session.start_time }}-{{ detail.data.session.end_time }} · 容量 {{ detail.data.session.capacity }}</span></p>
            </div>
            <div class="d-block" v-if="detail.data.tickets?.length">
              <div class="d-block__title">电子凭证</div>
              <div v-for="t in detail.data.tickets" :key="t.ticket_no" class="d-line">
                <span class="d-code">{{ t.ticket_no }}</span>
                <span class="text-secondary">{{ t.holder_name || '—' }} · {{ TICKET_ST[t.status] }}<span v-if="t.used_at"> · {{ t.used_at.slice(0,16) }}</span></span>
              </div>
            </div>
            <div class="d-block" v-if="detail.data.payments?.length">
              <div class="d-block__title">支付记录</div>
              <div v-for="p in detail.data.payments" :key="p.transaction_no" class="d-line">
                <span>{{ p.pay_channel }} · ¥{{ p.amount }} · {{ p.transaction_no }}</span>
                <span class="text-secondary">{{ PAY_ST[p.status] }}</span>
              </div>
            </div>
            <div class="d-block" v-if="detail.data.refunds?.length">
              <div class="d-block__title">退款记录</div>
              <div v-for="r in detail.data.refunds" :key="r.refund_no" class="d-line">
                <span>{{ r.refund_no }} · ¥{{ r.amount }}</span>
                <span class="text-secondary">{{ REFUND_ST[r.status] }}<span v-if="r.refunded_at"> · {{ r.refunded_at.slice(0,16) }}</span></span>
              </div>
            </div>
            <div class="d-block" v-if="detail.data.invoice_status === 1">
              <div class="d-block__title">发票处理</div>
              <div class="d-line">
                <span class="text-secondary">抬头：{{ detail.data.invoice_title || '—' }}</span>
                <button class="glass-btn glass-btn--sm glass-btn--primary" @click="issueInvoice(detail.data.id)">开具发票</button>
              </div>
            </div>
          </template>

          <!-- 项目：阶段/场次/方案/准入 -->
          <template v-if="detail.kind === 'project'">
            <div class="d-block" v-if="detail.data.stages?.length">
              <div class="d-block__title">阶段流转</div>
              <div v-for="s in detail.data.stages" :key="s.id" class="d-line">
                <span>{{ PROJECT_STATUS_LABEL[s.from_status || ''] || s.from_status || '—' }} → {{ PROJECT_STATUS_LABEL[s.to_status] || s.to_status }}</span>
                <span class="text-secondary">{{ s.created_at?.slice(0, 16) }}{{ s.comment ? ' · ' + s.comment : '' }}</span>
              </div>
            </div>
            <div class="d-block" v-if="detail.data.sessions?.length">
              <div class="d-block__title">场次（{{ detail.data.sessions.length }}）</div>
              <div v-for="s in detail.data.sessions" :key="s.id" class="d-line">
                <span>{{ s.session_date }} {{ s.start_time }}-{{ s.end_time }} · ¥{{ s.price }}</span>
                <span class="text-secondary">剩 {{ s.remaining }}/{{ s.capacity }}</span>
              </div>
            </div>
            <div class="d-block" v-if="detail.data.plans?.length">
              <div class="d-block__title">项目方案（{{ detail.data.plans.length }}）</div>
              <div v-for="p in detail.data.plans" :key="p.id" class="d-line">
                <span>{{ p.title }}</span>
                <span class="text-secondary">{{ AUDIT_ST[p.review_status] }}<span v-if="p.review_comment"> · {{ p.review_comment }}</span></span>
              </div>
            </div>
            <div class="d-block" v-if="detail.data.admission_checklist && Object.keys(detail.data.admission_checklist).length">
              <div class="d-block__title">项目准入清单（{{ Object.values(detail.data.admission_checklist).filter(Boolean).length }}/12）</div>
              <p class="d-text">{{ JSON.stringify(detail.data.admission_checklist, null, 1) }}</p>
            </div>
            <div class="d-block" v-if="detail.data.order_stats">
              <div class="d-block__title">订单统计</div>
              <p class="d-text">订单 {{ detail.data.order_stats.count }} 笔 · 已支付金额 ¥{{ detail.data.order_stats.paid_amount }}</p>
            </div>
          </template>

          <!-- 创意：作者/讨论/支持 -->
          <template v-if="detail.kind === 'creation'">
            <div class="d-block" v-if="detail.data.author">
              <div class="d-block__title">发布人</div>
              <div class="d-chips"><span class="glass-badge">{{ detail.data.author.nickname }}</span><span class="glass-badge">{{ detail.data.author.phone }}</span></div>
            </div>
            <div class="d-block" v-if="detail.data.comments?.length">
              <div class="d-block__title">讨论（{{ detail.data.comments.length }}）</div>
              <div v-for="c in detail.data.comments" :key="c.id" class="d-line">
                <span>{{ c.content }}</span>
                <span class="text-secondary">游客 #{{ c.user_id }} · {{ AUDIT_ST[c.audit_status] }}</span>
              </div>
            </div>
            <div class="d-block" v-if="detail.data.supports?.length">
              <div class="d-block__title">支持记录（{{ detail.data.supports.length }}）</div>
              <div v-for="s in detail.data.supports" :key="s.id" class="d-line">
                <span>{{ SUPPORT_ST[s.sup_type] || s.sup_type }}{{ s.amount ? ' ¥' + s.amount : '' }}</span>
                <span class="text-secondary">用户 #{{ s.user_id }} · {{ s.status === 1 ? '有效' : '已取消' }}</span>
              </div>
            </div>
          </template>

          <!-- 日志：操作人/详情参数 -->
          <template v-if="detail.kind === 'log'">
            <div class="d-block" v-if="detail.data.operator">
              <div class="d-block__title">操作人</div>
              <div class="d-chips"><span class="glass-badge">{{ detail.data.operator.nickname }}</span><span class="glass-badge">{{ detail.data.operator.phone }}</span></div>
            </div>
            <div class="d-block" v-if="detail.data.detail && Object.keys(detail.data.detail).length">
              <div class="d-block__title">详情参数</div>
              <p class="d-text">{{ JSON.stringify(detail.data.detail, null, 2) }}</p>
            </div>
          </template>

          <!-- 合同：主体/内容 -->
          <template v-if="detail.kind === 'contract'">
            <div class="d-block" v-if="detail.data.parties?.length">
              <div class="d-block__title">合同主体</div>
              <div class="d-chips"><span v-for="p in detail.data.parties" :key="p.party || p.role" class="glass-badge">{{ p.party || p.role }}</span></div>
            </div>
            <div class="d-block" v-if="detail.data.content">
              <div class="d-block__title">合同内容</div>
              <p class="d-text">{{ detail.data.content }}</p>
            </div>
          </template>

          <!-- 审核对象完整详情（材料/图片/方案/评价） -->
          <template v-if="detail.kind === 'audit-detail'">
            <div class="d-block" v-if="detail.data.type_label">
              <div class="d-chips"><span class="glass-badge badge-on">{{ detail.data.type_label }}</span></div>
            </div>
            <div class="d-block" v-if="detail.data.scenic_name || detail.data.project_title || detail.data.org_name">
              <div class="d-block__title">主体信息</div>
              <p class="d-text">{{ detail.data.scenic_name || detail.data.project_title || detail.data.org_name }}</p>
            </div>
            <div class="d-block" v-if="detail.data.submitter || detail.data.author || detail.data.creator_name">
              <div class="d-block__title">提交人</div>
              <div class="d-chips">
                <span class="glass-badge">{{ detail.data.submitter?.nickname || detail.data.author?.nickname || detail.data.creator_name || '—' }}</span>
                <span v-if="detail.data.submitter?.phone || detail.data.author?.phone" class="glass-badge">{{ detail.data.submitter?.phone || detail.data.author?.phone }}</span>
              </div>
            </div>

            <!-- 景区认证材料：图片预览 -->
            <template v-if="detail.data.business_license_url || detail.data.qualification_url || detail.data.authorization_file_url">
              <div class="d-block">
                <div class="d-block__title">认证材料（点击查看大图）</div>
                <div class="d-attach">
                  <figure v-if="detail.data.business_license_url" class="d-attach__item" @click="previewImg = detail.data.business_license_url">
                    <img :src="detail.data.business_license_url" alt="营业执照" />
                    <figcaption>营业执照</figcaption>
                  </figure>
                  <figure v-if="detail.data.qualification_url" class="d-attach__item" @click="previewImg = detail.data.qualification_url">
                    <img :src="detail.data.qualification_url" alt="资质" />
                    <figcaption>经营/管理资质</figcaption>
                  </figure>
                  <figure v-if="detail.data.authorization_file_url" class="d-attach__item" @click="previewImg = detail.data.authorization_file_url">
                    <img v-if="isImageUrl(detail.data.authorization_file_url)" :src="detail.data.authorization_file_url" alt="授权文件" />
                    <span v-else class="d-attach__file">📄 授权文件</span>
                    <figcaption>授权文件</figcaption>
                  </figure>
                </div>
              </div>
            </template>

            <!-- 机构认证材料 -->
            <div class="d-block" v-if="detail.data.materials && Object.keys(detail.data.materials).length">
              <div class="d-block__title">机构材料</div>
              <p class="d-text">{{ JSON.stringify(detail.data.materials, null, 2) }}</p>
            </div>

            <!-- 创意详情 -->
            <template v-if="detail.data.content">
              <div class="d-block">
                <div class="d-block__title">内容</div>
                <p class="d-text">{{ detail.data.content }}</p>
              </div>
              <div class="d-block" v-if="detail.data.with_whom || detail.data.price_max || detail.data.duration_min || detail.data.expect_date">
                <div class="d-block__title">需求信息</div>
                <p class="d-text">
                  {{ detail.data.with_whom ? '和谁一起：' + detail.data.with_whom + ' · ' : '' }}{{ detail.data.price_max ? '预算 ≤ ' + detail.data.price_max + '元 · ' : '' }}{{ detail.data.duration_min ? '时长 ' + detail.data.duration_min + '分钟 · ' : '' }}{{ detail.data.expect_date ? '期望 ' + detail.data.expect_date : '' }}
                </p>
              </div>
              <div class="d-block" v-if="detail.data.comments?.length">
                <div class="d-block__title">讨论（{{ detail.data.comments.length }}）</div>
                <div v-for="(c, i) in detail.data.comments" :key="i" class="d-line"><span>{{ c.content }}</span></div>
              </div>
            </template>

            <!-- 方案详情 -->
            <template v-if="detail.data.experience_flow || detail.data.script">
              <div class="d-block" v-if="detail.data.experience_flow"><div class="d-block__title">体验流程</div><p class="d-text">{{ detail.data.experience_flow }}</p></div>
              <div class="d-block" v-if="detail.data.script"><div class="d-block__title">剧本/样稿</div><p class="d-text">{{ detail.data.script }}</p></div>
              <div class="d-block" v-if="detail.data.team_resume"><div class="d-block__title">团队履历</div><p class="d-text">{{ detail.data.team_resume }}</p></div>
              <div class="d-block" v-if="detail.data.dev_cycle || detail.data.cost_budget || detail.data.revenue_suggestion">
                <div class="d-block__title">周期与预算</div>
                <p class="d-text">周期：{{ detail.data.dev_cycle || '—' }} · 预算：{{ detail.data.cost_budget || '—' }} · 收益建议：{{ detail.data.revenue_suggestion || '—' }}</p>
              </div>
              <div class="d-block" v-if="detail.data.ip_declaration || detail.data.risk_desc">
                <div class="d-block__title">合规与风险</div>
                <p class="d-text">IP声明：{{ detail.data.ip_declaration || '—' }}<br />风险说明：{{ detail.data.risk_desc || '—' }}</p>
              </div>
            </template>

            <!-- 评价详情 -->
            <template v-if="detail.data.fun_score !== undefined">
              <div class="d-block">
                <div class="d-block__title">评分</div>
                <div class="d-chips">
                  <span class="glass-badge">趣味 {{ detail.data.fun_score ?? '—' }}</span>
                  <span class="glass-badge">服务 {{ detail.data.service_score ?? '—' }}</span>
                  <span class="glass-badge">表演 {{ detail.data.actor_score ?? '—' }}</span>
                  <span class="glass-badge">价格 {{ detail.data.price_score ?? '—' }}</span>
                  <span class="glass-badge">安全 {{ detail.data.safety_score ?? '—' }}</span>
                  <span class="glass-badge" :class="{ 'badge-on': detail.data.recommend }">{{ detail.data.recommend ? '愿意推荐' : '不推荐' }}</span>
                </div>
              </div>
              <div class="d-block" v-if="detail.data.improvement"><div class="d-block__title">改进建议</div><p class="d-text">{{ detail.data.improvement }}</p></div>
            </template>

            <div class="d-block" v-if="detail.data.review_comment">
              <div class="d-block__title">审核意见</div>
              <p class="d-text">{{ detail.data.review_comment }}</p>
            </div>
          </template>
        </template>
      </template>
    </DetailModal>
  </div>
</template>

<style scoped>
.admin-main {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
  max-width: 1180px;
  margin: 0 auto;
}
.ws-body { display: flex; flex-direction: column; gap: var(--space-5); }
.ws-card {
  padding: var(--space-6);
  border-radius: var(--radius-xl);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}
.ws-card__head { display: flex; align-items: center; justify-content: space-between; gap: var(--space-3); flex-wrap: wrap; }
.ws-card__filters { display: flex; gap: var(--space-2); flex-wrap: wrap; align-items: center; }
.ws-card__filters .glass-input { width: auto; min-width: 120px; }
.ws-card__title {
  font-size: var(--text-md);
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: var(--space-2);
}
.ws-card__title::before {
  content: '';
  width: 4px;
  height: 18px;
  border-radius: 2px;
  background: var(--color-primary);
}

.role-grid { display: flex; flex-wrap: wrap; gap: var(--space-2); }
.role-chip { display: flex; align-items: center; gap: var(--space-2); padding: 6px 12px; border-radius: var(--radius-pill); background: rgba(255, 255, 255, 0.8); font-size: var(--text-sm); box-shadow: var(--shadow-input); }
.role-perm { margin-top: var(--space-2); font-size: var(--text-sm); }
.role-perm strong { display: inline-block; margin-bottom: 4px; }
.perm-item { display: inline-block; margin-right: var(--space-2); color: var(--color-text-secondary); font-size: var(--text-xs); }
.perm-item::before { content: '· '; color: var(--color-primary); }

.bar-row { display: flex; align-items: center; gap: var(--space-3); }
.bar-label { width: 44px; font-size: var(--text-sm); color: var(--color-text-secondary); }
.bar { flex: 1; height: 14px; border-radius: var(--radius-pill); background: rgba(120, 120, 130, 0.12); overflow: hidden; }
.bar__fill {
  height: 100%; border-radius: var(--radius-pill);
  background: #0078d4;
  transition: width var(--dur-slow) var(--ease-fluent);
}
.bar__fill--blue { background: #0f6cbd; }
.bar-val { width: 52px; text-align: right; font-weight: 600; font-size: var(--text-sm); }

/* Banner 预览 */
.banner-preview {
  position: relative;
  border-radius: var(--radius-lg);
  overflow: hidden;
  height: 150px;
}
.banner-preview img { width: 100%; height: 100%; object-fit: cover; display: block; }
.banner-preview__mask {
  position: absolute; inset: 0;
  background: linear-gradient(90deg, rgba(0, 0, 0, 0.55), transparent);
  display: flex; flex-direction: column; justify-content: center; gap: 6px;
  padding: var(--space-4);
}
.banner-preview__badge {
  align-self: flex-start;
  padding: 3px 12px; border-radius: var(--radius-pill);
  background: var(--color-accent-warm); color: #fff; font-size: var(--text-xs);
}
.banner-preview__title { color: #fff; font-size: var(--text-lg); font-weight: 700; }
.banner-preview__sub { color: rgba(255, 255, 255, 0.85); font-size: var(--text-xs); }

.kpis { display: flex; gap: var(--space-2); }
.kpi { flex: 1; display: flex; flex-direction: column; align-items: center; gap: 4px; padding: var(--space-3); border-radius: var(--radius-md); background: var(--color-bg-glass); }
.kpi__v { font-size: var(--text-lg); font-weight: 700; color: var(--color-primary); }
.kpi__v--money { color: var(--color-accent); font-size: var(--text-md); }
.kpi__l { font-size: var(--text-xs); color: var(--color-text-secondary); }
.tips { font-size: var(--text-xs); }

.form { display: flex; flex-direction: column; gap: var(--space-3); max-width: 540px; }
.form__row { display: flex; gap: var(--space-3); }
.form__row > * { flex: 1; }
.form--inline { flex-direction: row; align-items: center; max-width: none; }
.glass-input--sm { width: auto; padding: 6px 10px; font-size: var(--text-xs); }

.ws-item { display: flex; align-items: center; gap: var(--space-3); padding: var(--space-3); border-radius: var(--radius-md); background: var(--color-bg-glass); }
.ws-item--click { cursor: pointer; transition: all var(--dur-fast) var(--ease-fluent); }
.ws-item--click:hover { background: rgba(255, 255, 255, 0.95); box-shadow: var(--shadow-fluent); transform: translateY(-1px); }
.ws-item--col { flex-direction: column; align-items: stretch; }
.ws-item__main { flex: 1; }
.ws-item__title { font-size: var(--text-sm); font-weight: var(--font-weight-semibold); display: flex; align-items: center; gap: var(--space-2); flex-wrap: wrap; }
.ws-item__sub { font-size: var(--text-xs); margin-top: 2px; }
.ws-item__meta { display: flex; align-items: center; gap: var(--space-2); font-size: var(--text-xs); margin-top: 6px; flex-wrap: wrap; }
.ws-item__actions { display: flex; gap: var(--space-2); margin-top: var(--space-2); flex-wrap: wrap; }

.records { display: flex; flex-direction: column; gap: 6px; }
.record { display: flex; align-items: center; gap: var(--space-2); font-size: var(--text-xs); }
.record__amount { font-weight: var(--font-weight-semibold); }

.glass-btn--sm { padding: 6px 12px; font-size: var(--text-xs); text-decoration: none; }
.glass-btn--danger { color: var(--color-danger); }
.add-user-form {
  display: flex; flex-direction: column; gap: var(--space-3);
  padding: var(--space-4);
  border: 1px dashed var(--color-border);
  border-radius: var(--radius-lg);
  background: #fafafa;
  margin: var(--space-3) 0;
}
.role-select { display: flex; flex-wrap: wrap; gap: var(--space-3); align-items: center; font-size: var(--text-sm); }
.role-select__label { font-weight: var(--font-weight-semibold); }
.role-select__item { display: flex; align-items: center; gap: 4px; cursor: pointer; }
.role-select__item input { accent-color: #0078d4; }
.empty-inline { padding: var(--space-4); text-align: center; }
.empty { padding: var(--space-8); text-align: center; color: var(--color-text-secondary); }
.toast { position: fixed; top: 70px; left: 50%; transform: translateX(-50%); z-index: 80; padding: var(--space-3) var(--space-4); font-size: var(--text-sm); color: var(--color-accent); }

/* 12 项准入核查面板 */
.admission-panel {
  margin-top: var(--space-4);
  padding: var(--space-5);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: #ffffff;
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}
.admission-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: var(--space-3);
}
.admission-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
  cursor: pointer;
  padding: var(--space-2);
  border: 1px solid var(--color-border-soft);
  border-radius: var(--radius-md);
}
.admission-item input { accent-color: #0078d4; }
.badge-on { background: rgba(47, 158, 143, 0.18); color: var(--color-accent); }

/* 详情弹窗 */
.d-table { display: flex; flex-direction: column; }
.d-row { display: flex; justify-content: space-between; gap: var(--space-4); padding: 8px 0; border-bottom: 1px dashed var(--color-border); font-size: var(--text-sm); }
.d-label { color: var(--color-text-secondary); flex-shrink: 0; }
.d-value { font-weight: 600; text-align: right; word-break: break-all; }
.d-img { max-width: 120px; max-height: 70px; border-radius: var(--radius-sm); object-fit: cover; cursor: zoom-in; border: 1px solid var(--color-border-soft); }
.img-preview {
  position: fixed; inset: 0; z-index: 300;
  display: grid; place-items: center;
  background: rgba(10, 18, 30, 0.8);
  cursor: zoom-out;
}
.img-preview img { max-width: 82vw; max-height: 82vh; border-radius: var(--radius-lg); box-shadow: var(--shadow-glass-lg); }
.img-preview__close { position: absolute; bottom: 24px; color: #fff; font-size: var(--text-sm); opacity: 0.8; }
.d-attach { display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: var(--space-3); }
.d-attach__item {
  margin: 0; border-radius: var(--radius-md); overflow: hidden;
  border: 1px solid var(--color-border-soft); cursor: zoom-in;
  background: rgba(255, 255, 255, 0.7);
}
.d-attach__item img { width: 100%; height: 80px; object-fit: cover; display: block; }
.d-attach__item figcaption { padding: 6px 8px; font-size: var(--text-xs); color: var(--color-text-secondary); text-align: center; }
.d-attach__file { display: block; height: 80px; display: grid; place-content: center; font-size: 26px; }
.d-block { display: flex; flex-direction: column; gap: 6px; padding-top: var(--space-2); }
.d-block__title { font-size: var(--text-sm); font-weight: 700; color: var(--color-text-secondary); }
.d-chips { display: flex; flex-wrap: wrap; gap: var(--space-2); }
.d-text { font-size: var(--text-sm); color: var(--color-text); background: rgba(255, 255, 255, 0.7); padding: var(--space-3); border-radius: var(--radius-md); white-space: pre-wrap; word-break: break-all; }
.d-line { display: flex; justify-content: space-between; gap: var(--space-3); font-size: var(--text-sm); padding: 6px 0; border-bottom: 1px dashed var(--color-border); }
.d-code { font-family: monospace; }
</style>
