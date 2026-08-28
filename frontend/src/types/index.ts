/** 与后端模型对齐的 TS 类型 */

export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PageResult<T = any> {
  total: number
  items: T[]
  page: number
  page_size: number
}

export interface UserInfo {
  id: number
  phone: string
  nickname: string | null
  avatar_url: string | null
  real_name_verified: boolean
  real_name: string | null
  id_card_no_masked: string | null
  status: number
  roles: string[]
  created_at: string | null
}

export interface RealNameStatus {
  verified: boolean
  real_name: string | null
  id_card_no_masked: string | null
}

export interface TokenResult {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface ScenicArea {
  id: number
  name: string
  province: string | null
  city: string | null
  district: string | null
  address: string | null
  description: string | null
  cover_url: string | null
  business_hours: string | null
  ticket_info: string | null
  lng: number | null
  lat: number | null
  cert_status: number
  status: number
}

export interface Creation {
  id: number
  user_id: number
  scenic_area_id: number | null
  title: string
  content: string
  exp_type: string | null
  with_whom: string | null
  price_min: number | null
  price_max: number | null
  duration_min: number | null
  expect_date: string | null
  internal_test_willing: boolean
  refundable_deposit_willing: boolean
  be_representative_willing?: boolean
  status: string
  support_count: number
  intention_count: number
  view_count: number
  is_confirmed: boolean
  reject_reason: string | null
  created_at: string | null
}

export interface Project {
  id: number
  creation_id: number | null
  title: string
  description: string | null
  scenic_area_id: number | null
  creator_id: number | null
  operator_id: number | null
  target_users: string | null
  price: number | null
  expected_launch?: string | null
  status: string
  admission_passed: boolean
  test_plan: string | null
  revenue_share_principle: string | null
  risk_refund_desc: string | null
  update_log: string | null
  created_at: string | null
  sessions?: ProjectSession[]
}

export interface ProjectSession {
  id: number
  project_id: number
  session_date: string
  start_time: string | null
  end_time: string | null
  capacity: number
  remaining: number
  price: number
  status: number
}

export interface Order {
  id: number
  order_no: string
  project_id: number | null
  session_id: number | null
  quantity: number
  amount: number
  payable_amount: number
  status: number
  pay_method: string | null
  paid_at: string | null
  created_at: string | null
}

/** 项目阶段中文映射 */
export const PROJECT_STATUS_LABEL: Record<string, string> = {
  idea: '想法征集',
  validating: '需求验证',
  scenic_review: '景区评估',
  design: '方案设计',
  develop: '筹备开发',
  beta: '内测试玩',
  operating: '正式运营',
  review: '复盘迭代',
  paused: '暂停',
  ended: '已结束',
}

/** 订单状态中文映射 */
export const ORDER_STATUS_LABEL: Record<number, string> = {
  0: '待支付',
  1: '已支付',
  2: '已核销',
  3: '已取消',
  4: '已退款',
}

/** 发票状态中文映射 */
export const INVOICE_STATUS_LABEL: Record<number, string> = {
  0: '未申请',
  1: '已申请',
  2: '已开票',
}

// ---------- 景区 ----------
export interface ScenicResource {
  id: number
  scenic_area_id: number
  name: string
  res_type: string
  description: string | null
  rights_owner: string | null
  usage_scope: string | null
  open_start: string | null
  open_end: string | null
  price: number | null
  capacity: number | null
  images: string[]
  status: number
}

export const RESOURCE_TYPE_LABEL: Record<string, string> = {
  venue: '场地', story: '文化故事', ip: 'IP角色', material: '素材',
  actor: '演员', merchant: '商户', prop: '道具设备', transport: '交通', event: '活动档期',
}

export interface ScenicDetail {
  area: ScenicArea
  cert_status: number
  resources: ScenicResource[]
  projects: { id: number; title: string; description: string | null; price: number | null; status: string; target_users: string | null }[]
  creations: { id: number; title: string; content: string; exp_type: string | null; support_count: number; intention_count: number; status: string }[]
  reviews: any[]
  avg_scores: Record<string, number | null>
  review_count: number
}

// ---------- 消息 ----------
export interface Notification {
  id: number
  notif_type: string
  title: string
  content: string | null
  link: string | null
  is_read: boolean
  created_at: string | null
}

export const NOTIF_TYPE_LABEL: Record<string, string> = {
  project: '项目', order: '订单', audit: '审核', system: '系统',
}

// ---------- 共创 ----------
export interface CreationComment {
  id: number
  user_id: number
  content: string
  parent_id: number | null
  created_at: string | null
}

export interface FavoriteCreation extends Creation {
  supported_at: string | null
}

export interface CreationSupportRecord {
  creation_id: number
  title: string
  status: string
  sup_type: number
  sup_type_label: string
  amount: number | null
  valid: boolean
  created_at: string | null
}

// ---------- 交易 ----------
export interface OrderTicket {
  ticket_no: string
  holder_name: string | null
  status: number
  qr_code: string | null
  used_at: string | null
}

export interface OrderDetail extends Order {
  project_title: string | null
  project_status: string | null
  session_date: string | null
  start_time: string | null
  end_time: string | null
  tickets: OrderTicket[]
  reviewed: boolean
  invoice_status: number
  invoice_no: string | null
  invoice_title: string | null
}

export interface ProjectReview {
  id: number
  fun_score: number | null
  service_score: number | null
  actor_score: number | null
  price_score: number | null
  safety_score: number | null
  recommend: boolean | null
  improvement: string | null
  created_at: string | null
}

export interface ProjectReviewsResult {
  total: number
  avg_scores: Record<string, number | null>
  recommend_rate: number | null
  items: ProjectReview[]
}

export interface ProjectStage {
  id: number
  from_status: string | null
  to_status: string
  comment: string | null
  created_at: string | null
}

// ---------- 合同与结算 ----------
export interface Contract {
  id: number
  contract_no: string
  project_id: number | null
  contract_type: string | null
  parties: any[]
  status: number
  status_label: string
  version: number
  signed_at: string | null
  expire_at: string | null
  created_at: string | null
}

export interface Settlement {
  id: number
  settlement_no: string
  project_id: number | null
  income_amount: number
  refund_amount: number
  cost_amount: number
  gross_profit: number
  status: number
  created_at: string | null
}

export const SETTLEMENT_STATUS_LABEL: Record<number, string> = {
  0: '待确认', 1: '已确认', 2: '已结算',
}

// ---------- 后台 ----------
export interface AdminStats {
  user_total: number
  user_new_7d: number
  creation_total: number
  project_total: number
  project_operating: number
  order_total: number
  order_paid_amount: number
  refund_total: number
  gross_profit_total: number
}

export interface AuditItem {
  id: number
  target_type: string
  target_id: number
  title: string
  summary: string | null
  submitter_name: string | null
  submitter_phone: string | null
  created_at: string | null
}

export const AUDIT_TYPE_LABEL: Record<string, string> = {
  scenic_auth: '景区认证', org_auth: '机构认证', creation: '创意审核',
  plan: '方案审核', review: '评价审核',
}

export interface ManagedUser {
  id: number
  phone: string
  nickname: string | null
  status: number
  real_name_verified: boolean
  real_name?: string | null
  id_card_no_masked?: string | null
  roles: string[]
  scenic_name?: string | null
  created_at: string | null
}

export interface ManagedOrder {
  id: number
  order_no: string
  user_id: number
  project_id: number | null
  quantity: number
  payable_amount: number
  status: number
  pay_method: string | null
  paid_at: string | null
  created_at: string | null
}

export interface RefundItem {
  id: number
  refund_no: string
  order_id: number
  amount: number
  reason: string | null
  status: number
  created_at: string | null
}

export const REFUND_STATUS_LABEL: Record<number, string> = {
  0: '待处理', 1: '已退款', 2: '已驳回',
}

export interface EvidenceItem {
  id: number
  evidence_no: string
  target_type: string
  target_id: number
  content_hash: string | null
  content_json: any
  created_at: string | null
}

export interface LogItem {
  id: number
  user_id: number | null
  module: string
  action: string
  target_type: string | null
  target_id: number | null
  ip: string | null
  created_at: string | null
}

// ---------- 结算明细 ----------
export interface SettlementRecord {
  id: number
  user_id: number | null
  role: string
  amount: number
  tax_amount: number
  status: number
  invoice_required: boolean
}

// ---------- 运营/创作者 ----------
export interface Opportunity {
  id: number
  title: string
  description: string | null
  target_users: string | null
  price: number | null
  status: string
  scenic_area_id: number | null
}

export interface MyProject {
  id: number
  title: string
  status: string
  description: string | null
  price: number | null
}

export interface PlanItem {
  id: number
  project_id: number
  title: string
  experience_flow: string | null
  dev_cycle: string | null
  cost_budget: string | null
  revenue_suggestion: string | null
  review_status: number
  created_at: string | null
}

export interface MySettlement {
  id: number
  settlement_no: string
  role: string | null
  amount: number
  tax_amount: number
  status: number
  created_at: string | null
}

// ---------- 社区（游客端 Tab 1） ----------
export interface UserBrief {
  id: number
  nickname: string | null
  avatar_url: string | null
}

export interface CommunityPost {
  id: number
  user_id: number
  author: UserBrief
  title: string
  content: string
  category: string | null
  image_url: string | null
  like_count: number
  comment_count: number
  is_pinned: boolean
  is_liked: boolean
  is_mine: boolean
  created_at: string | null
}

export interface CommunityComment {
  id: number
  post_id: number
  user_id: number
  author: UserBrief
  parent_id: number | null
  content: string
  like_count: number
  is_mine: boolean
  created_at: string | null
}

export const COMMUNITY_CATEGORIES = ['闲聊', '游记攻略', '组队约伴', '求助问答', '体验分享', '官方公告']

// ---------- 社交 / 聊天（游客端 Tab 2） ----------
export type FriendshipState = 'none' | 'pending_out' | 'pending_in' | 'friend'

export interface SocialUser extends UserBrief {
  phone: string
  friendship: FriendshipState
}

export interface FriendRequestItem {
  id: number
  user: UserBrief
  created_at: string | null
}

export interface FriendItem {
  user: UserBrief
  last_message: string | null
  last_time: string | null
  unread: number
}

export interface ChatMessage {
  id: number
  from_user_id: number
  content: string | null
  image_url: string | null
  is_read: boolean
  created_at: string | null
}
