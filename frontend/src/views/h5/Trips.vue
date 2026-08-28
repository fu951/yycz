<template>
  <div class="h5-trips">
    <!-- ===== Page Header ===== -->
    <div class="h5-trips-header">
      <button class="h5-trips-back" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M15 18l-6-6 6-6" />
        </svg>
      </button>
      <h1 class="h5-trips-title">我的行程</h1>
      <div class="h5-trips-header-spacer"></div>
    </div>

    <!-- ===== Tab Bar ===== -->
    <div class="h5-trips-tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        :class="['h5-trips-tab', { active: activeTab === tab.key }]"
        @click="activeTab = tab.key"
      >
        {{ tab.label }}
        <span v-if="getTabCount(tab.key) > 0" class="h5-trips-tab-badge">{{ getTabCount(tab.key) }}</span>
      </button>
    </div>

    <!-- ===== Order List ===== -->
    <div class="h5-trips-list" v-if="filteredOrders.length > 0">
      <div
        v-for="order in filteredOrders"
        :key="order.id"
        class="h5-trips-card"
        @click="viewOrder(order)"
      >
        <!-- Card Header -->
        <div class="h5-trips-card-header">
          <span :class="['h5-trips-status-badge', getStatusClass(order.status)]">
            {{ getStatusLabel(order.status) }}
          </span>
          <span class="h5-trips-order-no">{{ order.order_no }}</span>
        </div>

        <!-- Card Body -->
        <div class="h5-trips-card-body">
          <div class="h5-trips-card-cover">
            <svg viewBox="0 0 80 80" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="8" y="8" width="64" height="64" rx="8" stroke-opacity="0.3" />
              <path d="M24 52l12-16 8 10 8-6 8 12" stroke-opacity="0.5" stroke-linecap="round" stroke-linejoin="round" />
              <circle cx="30" cy="30" r="6" stroke-opacity="0.4" />
            </svg>
          </div>
          <div class="h5-trips-card-info">
            <h3 class="h5-trips-card-name">{{ order.project_title || '体验项目' }}</h3>
            <div class="h5-trips-card-meta">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="4" width="18" height="18" rx="2" />
                <path d="M16 2v4M8 2v4M3 10h18" />
              </svg>
              <span>{{ order.session_date || '--' }} {{ order.start_time || '' }}</span>
            </div>
            <div class="h5-trips-card-price">
              <span class="h5-trips-qty">×{{ order.quantity }}</span>
              <span class="h5-trips-amount">¥{{ order.payable_amount || order.amount }}</span>
            </div>
          </div>
        </div>

        <!-- Ticket Card (for paid orders with status 1) -->
        <div v-if="order.status === 1" class="h5-trips-ticket" @click.stop="viewOrder(order)">
          <div class="h5-trips-ticket-inner">
            <div class="h5-trips-ticket-left">
              <div class="h5-trips-ticket-label">入园凭证</div>
              <div class="h5-trips-ticket-no">{{ order.order_no }}</div>
              <div class="h5-trips-ticket-user">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="8" r="4" />
                  <path d="M4 20c0-4 3.6-8 8-8s8 4 8 8" />
                </svg>
                <span>持票人</span>
              </div>
            </div>
            <div class="h5-trips-ticket-qr">
              <div class="h5-trips-qr-placeholder">
                <svg viewBox="0 0 48 48" fill="currentColor">
                  <rect x="4" y="4" width="16" height="16" rx="2" />
                  <rect x="28" y="4" width="16" height="16" rx="2" />
                  <rect x="4" y="28" width="16" height="16" rx="2" />
                  <rect x="28" y="28" width="6" height="6" rx="1" fill-opacity="0.6" />
                  <rect x="38" y="28" width="6" height="6" rx="1" fill-opacity="0.4" />
                  <rect x="28" y="38" width="6" height="6" rx="1" fill-opacity="0.5" />
                  <rect x="38" y="38" width="6" height="6" rx="1" fill-opacity="0.3" />
                  <rect x="8" y="8" width="8" height="8" rx="1" fill="white" />
                  <rect x="32" y="8" width="8" height="8" rx="1" fill="white" />
                  <rect x="8" y="32" width="8" height="8" rx="1" fill="white" />
                  <rect x="10" y="10" width="4" height="4" rx="0.5" />
                  <rect x="34" y="10" width="4" height="4" rx="0.5" />
                  <rect x="10" y="34" width="4" height="4" rx="0.5" />
                </svg>
              </div>
            </div>
          </div>
          <div class="h5-trips-ticket-tear"></div>
        </div>

        <!-- Card Actions -->
        <div class="h5-trips-card-actions" @click.stop>
          <!-- 待支付：去支付 + 取消 -->
          <template v-if="order.status === 0">
            <button class="h5-trips-btn h5-trips-btn-ghost" @click="cancelOrder(order)">取消订单</button>
            <button class="h5-trips-btn h5-trips-btn-primary h5-trips-btn-pay" @click="payOrder(order)">去支付 ¥{{ order.payable_amount }}</button>
          </template>
          <!-- 待出行：申请退款 -->
          <template v-else-if="order.status === 1">
            <button class="h5-trips-btn h5-trips-btn-ghost" @click="applyRefund(order)">申请退款</button>
            <button class="h5-trips-btn h5-trips-btn-primary" @click="viewOrder(order)">查看凭证</button>
          </template>
          <!-- 已完成：去评价 + 申请发票 -->
          <template v-else-if="order.status === 2">
            <button class="h5-trips-btn h5-trips-btn-ghost" @click="applyInvoice(order)">申请发票</button>
            <button class="h5-trips-btn h5-trips-btn-primary" @click="goReview(order)">{{ order.reviewed ? '查看评价' : '去评价' }}</button>
          </template>
          <!-- 已取消/已退款 -->
          <template v-else>
            <button class="h5-trips-btn h5-trips-btn-ghost" @click="viewOrder(order)">查看详情</button>
          </template>
        </div>
      </div>
    </div>

    <!-- ===== Empty State ===== -->
    <div v-else-if="!loading" class="h5-trips-empty">
      <div class="h5-trips-empty-icon">
        <svg viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="16" y="28" width="88" height="72" rx="12" stroke-opacity="0.25" />
          <path d="M16 48h88" stroke-opacity="0.15" />
          <path d="M40 12v16M80 12v16" stroke-opacity="0.25" stroke-linecap="round" />
          <path d="M48 76h24M56 68h8" stroke-opacity="0.2" stroke-linecap="round" />
        </svg>
      </div>
      <p class="h5-trips-empty-text">暂无行程记录</p>
      <p class="h5-trips-empty-sub">快去探索有趣的体验项目吧</p>
      <button class="h5-trips-empty-btn" @click="goExplore">去发现</button>
    </div>

    <!-- ===== Loading ===== -->
    <div v-if="loading" class="h5-trips-loading">
      <div class="h5-trips-spinner"></div>
      <span>加载中...</span>
    </div>

    <!-- ===== Refund Modal ===== -->
    <div v-if="showRefundModal" class="h5-trips-modal-mask" @click="showRefundModal = false">
      <div class="h5-trips-modal" @click.stop>
        <div class="h5-trips-modal-title">申请退款</div>
        <div class="h5-trips-modal-field">
          <label>退款原因</label>
          <textarea v-model="refundReason" placeholder="请填写退款原因..." rows="3"></textarea>
        </div>
        <div class="h5-trips-modal-actions">
          <button class="h5-trips-btn h5-trips-btn-ghost" @click="showRefundModal = false">取消</button>
          <button class="h5-trips-btn h5-trips-btn-primary" @click="confirmRefund" :disabled="!refundReason.trim()">确认退款</button>
        </div>
      </div>
    </div>

    <!-- ===== Invoice Modal ===== -->
    <div v-if="showInvoiceModal" class="h5-trips-modal-mask" @click="showInvoiceModal = false">
      <div class="h5-trips-modal" @click.stop>
        <div class="h5-trips-modal-title">申请发票</div>
        <div class="h5-trips-modal-field">
          <label>发票抬头</label>
          <input v-model="invoiceTitle" type="text" placeholder="请输入发票抬头（个人/公司名称）" />
        </div>
        <div class="h5-trips-modal-actions">
          <button class="h5-trips-btn h5-trips-btn-ghost" @click="showInvoiceModal = false">取消</button>
          <button class="h5-trips-btn h5-trips-btn-primary" @click="confirmInvoice" :disabled="!invoiceTitle.trim()">确认申请</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { tradeApi } from '@/api'
import type { Order } from '@/types'

const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))

/* ------------------------------------------------------------------ */
/*  Types & Constants                                                  */
/* ------------------------------------------------------------------ */

interface TripOrder extends Order {
  project_title?: string
  session_date?: string
  start_time?: string
  end_time?: string
  reviewed?: boolean
}

type TabKey = 'all' | 'pending' | 'completed' | 'refunded'

const tabs: { key: TabKey; label: string; statuses: number[] }[] = [
  { key: 'all',       label: '全部',   statuses: [] },
  { key: 'pending',   label: '待出行', statuses: [0, 1] },
  { key: 'completed', label: '已完成', statuses: [2] },
  { key: 'refunded',  label: '已退款', statuses: [3, 4] },
]

const STATUS_MAP: Record<number, { label: string; color: string; bg: string }> = {
  0: { label: '待支付', color: '#f59e0b', bg: '#fef3c7' },
  1: { label: '待出行', color: '#7c3aed', bg: '#ede9fe' },
  2: { label: '已完成', color: '#10b981', bg: '#d1fae5' },
  3: { label: '已取消', color: '#9ca3af', bg: '#f3f4f6' },
  4: { label: '已退款', color: '#9ca3af', bg: '#f3f4f6' },
}

const mockOrders: TripOrder[] = [
  { id: 1, order_no: 'YW20260818001', project_id: 1, session_id: 1, project_title: '纳西东巴文体验工坊', session_date: '2026-08-23', start_time: '09:00', end_time: '12:00', quantity: 1, amount: 128, payable_amount: 128, status: 1, pay_method: 'wechat', paid_at: '2026-08-18T10:00:00', created_at: '2026-08-18T10:00:00', reviewed: false },
  { id: 2, order_no: 'YW20260810003', project_id: 2, session_id: 2, project_title: '白族扎染体验', session_date: '2026-08-10', start_time: '14:00', end_time: '17:00', quantity: 1, amount: 88, payable_amount: 88, status: 2, pay_method: 'wechat', paid_at: '2026-08-10T09:30:00', created_at: '2026-08-10T09:30:00', reviewed: false },
  { id: 3, order_no: 'YW20260805001', project_id: 3, session_id: 3, project_title: '虎跳峡高路徒步', session_date: '2026-08-05', start_time: '08:00', end_time: '18:00', quantity: 2, amount: 536, payable_amount: 536, status: 2, pay_method: 'wechat', paid_at: '2026-08-01T15:00:00', created_at: '2026-08-01T15:00:00', reviewed: true },
]

/* ------------------------------------------------------------------ */
/*  State                                                              */
/* ------------------------------------------------------------------ */

const router = useRouter()
const loading = ref(true)
const orders = ref<TripOrder[]>([])
const activeTab = ref<TabKey>('all')

// Modal state
const showRefundModal = ref(false)
const showInvoiceModal = ref(false)
const refundReason = ref('')
const invoiceTitle = ref('')
const currentOrder = ref<TripOrder | null>(null)

/* ------------------------------------------------------------------ */
/*  Computed                                                           */
/* ------------------------------------------------------------------ */

const filteredOrders = computed(() => {
  if (activeTab.value === 'all') return orders.value
  const tab = tabs.find(t => t.key === activeTab.value)
  if (!tab || tab.statuses.length === 0) return orders.value
  return orders.value.filter(o => tab.statuses.includes(o.status))
})

function getTabCount(key: TabKey): number {
  if (key === 'all') return orders.value.length
  const tab = tabs.find(t => t.key === key)
  if (!tab || tab.statuses.length === 0) return 0
  return orders.value.filter(o => tab.statuses.includes(o.status)).length
}

/* ------------------------------------------------------------------ */
/*  Helpers                                                            */
/* ------------------------------------------------------------------ */

function getStatusLabel(status: number): string {
  return STATUS_MAP[status]?.label ?? '未知'
}

function getStatusClass(status: number): string {
  const map: Record<number, string> = {
    0: 'status-orange',
    1: 'status-purple',
    2: 'status-green',
    3: 'status-dim',
    4: 'status-dim',
  }
  return map[status] ?? 'status-dim'
}

/* ------------------------------------------------------------------ */
/*  Actions                                                            */
/* ------------------------------------------------------------------ */

function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/h5/apps')
  }
}

function goExplore() {
  router.push('/h5/discover')
}

function viewOrder(order: TripOrder) {
  router.push(`/h5/order/${order.id}`)
}

async function payOrder(order: TripOrder) {
  try {
    await tradeApi.pay(order.id)
    toast('支付成功 ✅')
    await loadOrders()
  } catch (e: any) {
    toast(e?.message || '支付失败')
  }
}

async function cancelOrder(order: TripOrder) {
  try {
    await tradeApi.cancelOrder(order.id)
    toast('订单已取消')
    await loadOrders()
  } catch (e: any) {
    toast(e?.message || '取消失败')
  }
}

function applyRefund(order: TripOrder) {
  currentOrder.value = order
  refundReason.value = ''
  showRefundModal.value = true
}

async function confirmRefund() {
  if (!currentOrder.value || !refundReason.value.trim()) return
  try {
    await tradeApi.applyRefund(currentOrder.value.id, refundReason.value)
    toast('退款申请已提交')
    currentOrder.value.status = 4
    showRefundModal.value = false
  } catch (e: any) {
    toast(e?.message || '退款申请失败')
  }
}

function applyInvoice(order: TripOrder) {
  currentOrder.value = order
  invoiceTitle.value = ''
  showInvoiceModal.value = true
}

async function confirmInvoice() {
  if (!currentOrder.value || !invoiceTitle.value.trim()) return
  try {
    await tradeApi.applyInvoice(currentOrder.value.id, invoiceTitle.value)
    toast('发票申请已提交 ✅')
    showInvoiceModal.value = false
  } catch (e: any) {
    toast(e?.message || '发票申请失败')
  }
}

function goReview(order: TripOrder) {
  if (order.reviewed) {
    toast('您已评价过此项目')
    return
  }
  // Navigate to project detail with review mode
  if (order.project_id) {
    router.push(`/h5/project/${order.project_id}?review=1&order_id=${order.id}`)
  } else {
    toast('项目信息不完整，无法评价')
  }
}

/* ------------------------------------------------------------------ */
/*  Data Loading                                                       */
/* ------------------------------------------------------------------ */

onMounted(async () => {
  loading.value = true
  try {
    const res = await tradeApi.myOrders({ page: 1, page_size: 50 })
    if (res && res.items && res.items.length > 0) {
      orders.value = res.items as TripOrder[]
    } else {
      orders.value = mockOrders
    }
  } catch {
    orders.value = mockOrders
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
/* ================================================================ */
/*  Trips Page                                                       */
/* ================================================================ */

.h5-trips {
  position: fixed;
  inset: 0;
  z-index: 80;
  background: #f5f5f7;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 16px;
}
.h5-trips::-webkit-scrollbar { display: none; }

/* ---- Header ---- */
.h5-trips-header {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #fff;
  border-bottom: 1px solid rgba(0,0,0,.05);
}
.h5-trips-back {
  width: 36px; height: 36px; border-radius: 50%; border: none;
  background: #f0f0f0; display: grid; place-items: center; cursor: pointer;
}
.h5-trips-back svg { width: 18px; height: 18px; }
.h5-trips-title { flex: 1; text-align: center; font-size: 17px; font-weight: 700; }
.h5-trips-header-spacer { width: 36px; }

/* ---- Tabs ---- */
.h5-trips-tabs {
  display: flex; gap: 0; padding: 10px 16px; background: #fff;
  border-bottom: 1px solid rgba(0,0,0,.05); overflow-x: auto;
}
.h5-trips-tab {
  flex: 1; padding: 8px 4px; border: none; background: none;
  font-size: 13px; font-weight: 600; color: #999; cursor: pointer;
  border-bottom: 2px solid transparent; transition: all .2s;
  white-space: nowrap; display: flex; align-items: center; justify-content: center; gap: 4px;
}
.h5-trips-tab.active { color: #7c3aed; border-bottom-color: #7c3aed; }
.h5-trips-tab-badge {
  font-size: 10px; min-width: 16px; height: 16px; padding: 0 4px;
  border-radius: 8px; background: #ede9fe; color: #7c3aed;
  display: inline-flex; align-items: center; justify-content: center;
}

/* ---- List ---- */
.h5-trips-list { padding: 12px 16px; }

/* ---- Card ---- */
.h5-trips-card {
  background: #fff; border-radius: 12px; margin-bottom: 12px;
  overflow: hidden; border: 1px solid rgba(0,0,0,.05); cursor: pointer;
}
.h5-trips-card-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 14px; border-bottom: 1px solid #f0f0f0;
}
.h5-trips-status-badge {
  font-size: 12px; font-weight: 600; padding: 2px 8px; border-radius: 6px;
}
.status-orange { color: #f59e0b; background: #fef3c7; }
.status-purple { color: #7c3aed; background: #ede9fe; }
.status-green { color: #10b981; background: #d1fae5; }
.status-dim { color: #9ca3af; background: #f3f4f6; }
.h5-trips-order-no { font-size: 11px; color: #999; font-family: monospace; }

.h5-trips-card-body { display: flex; gap: 12px; padding: 14px; }
.h5-trips-card-cover {
  width: 60px; height: 60px; border-radius: 8px; flex-shrink: 0;
  background: linear-gradient(135deg, #ede9fe, #fce7f3);
  display: grid; place-items: center; color: #7c3aed;
}
.h5-trips-card-cover svg { width: 32px; height: 32px; }
.h5-trips-card-info { flex: 1; min-width: 0; }
.h5-trips-card-name { font-size: 14px; font-weight: 700; margin-bottom: 4px; }
.h5-trips-card-meta {
  display: flex; align-items: center; gap: 4px;
  font-size: 12px; color: #999; margin-bottom: 4px;
}
.h5-trips-card-meta svg { width: 14px; height: 14px; flex-shrink: 0; }
.h5-trips-card-price {
  display: flex; align-items: center; gap: 8px;
}
.h5-trips-qty { font-size: 12px; color: #999; }
.h5-trips-amount { font-size: 16px; font-weight: 800; color: #ec4899; }

/* ---- Ticket ---- */
.h5-trips-ticket {
  margin: 0 14px 10px; border-radius: 10px; overflow: hidden;
  background: linear-gradient(135deg, #7c3aed, #9333ea); color: #fff;
}
.h5-trips-ticket-inner { display: flex; padding: 14px; gap: 12px; }
.h5-trips-ticket-left { flex: 1; }
.h5-trips-ticket-label { font-size: 11px; opacity: .7; margin-bottom: 4px; }
.h5-trips-ticket-no { font-size: 13px; font-weight: 600; font-family: monospace; margin-bottom: 8px; }
.h5-trips-ticket-user {
  display: flex; align-items: center; gap: 4px; font-size: 12px; opacity: .8;
}
.h5-trips-ticket-user svg { width: 14px; height: 14px; }
.h5-trips-ticket-qr { display: grid; place-items: center; }
.h5-trips-qr-placeholder {
  width: 56px; height: 56px; background: #fff; border-radius: 6px;
  display: grid; place-items: center; color: #7c3aed; padding: 6px;
}
.h5-trips-qr-placeholder svg { width: 100%; height: 100%; }
.h5-trips-ticket-tear {
  height: 1px; border-top: 2px dashed rgba(255,255,255,.3);
  margin: 0 14px;
}

/* ---- Actions ---- */
.h5-trips-card-actions {
  display: flex; gap: 8px; padding: 10px 14px; justify-content: flex-end;
  border-top: 1px solid #f0f0f0;
}
.h5-trips-btn {
  padding: 7px 14px; border-radius: 999px; font-size: 12px;
  font-weight: 600; border: none; cursor: pointer; transition: opacity .2s;
}
.h5-trips-btn:active { opacity: .7; }
.h5-trips-btn-ghost { background: #f3f4f6; color: #666; }
.h5-trips-btn-primary { background: #7c3aed; color: #fff; }
.h5-trips-btn-pay {
  background: linear-gradient(135deg, #f59e0b, #f97316); color: #fff;
  font-weight: 700;
}

/* ---- Empty ---- */
.h5-trips-empty {
  display: flex; flex-direction: column; align-items: center;
  padding: 80px 20px 40px; text-align: center;
}
.h5-trips-empty-icon { width: 120px; height: 120px; color: #ccc; margin-bottom: 16px; }
.h5-trips-empty-text { font-size: 16px; font-weight: 700; color: #333; margin-bottom: 4px; }
.h5-trips-empty-sub { font-size: 13px; color: #999; margin-bottom: 20px; }
.h5-trips-empty-btn {
  padding: 10px 24px; border-radius: 999px; border: none;
  background: #7c3aed; color: #fff; font-size: 14px; font-weight: 600; cursor: pointer;
}

/* ---- Loading ---- */
.h5-trips-loading {
  display: flex; flex-direction: column; align-items: center;
  padding: 60px 0; gap: 12px; color: #999; font-size: 13px;
}
.h5-trips-spinner {
  width: 28px; height: 28px; border: 3px solid #ede9fe;
  border-top-color: #7c3aed; border-radius: 50%;
  animation: spin .8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ---- Modal ---- */
.h5-trips-modal-mask {
  position: fixed; inset: 0; z-index: 200;
  background: rgba(0,0,0,.4); display: grid; place-items: center;
  padding: 20px;
}
.h5-trips-modal {
  background: #fff; border-radius: 16px; padding: 20px;
  width: 100%; max-width: 340px;
}
.h5-trips-modal-title {
  font-size: 17px; font-weight: 700; margin-bottom: 16px; text-align: center;
}
.h5-trips-modal-field { margin-bottom: 16px; }
.h5-trips-modal-field label {
  display: block; font-size: 13px; font-weight: 600; color: #666; margin-bottom: 6px;
}
.h5-trips-modal-field textarea,
.h5-trips-modal-field input {
  width: 100%; border: 1px solid #e5e7eb; border-radius: 10px;
  padding: 10px 14px; font-size: 14px; font-family: inherit;
  outline: none; resize: none; box-sizing: border-box;
}
.h5-trips-modal-field textarea:focus,
.h5-trips-modal-field input:focus { border-color: #7c3aed; }
.h5-trips-modal-actions { display: flex; gap: 10px; justify-content: flex-end; }
</style>
