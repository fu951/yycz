<template>
  <div class="h5-page h5-page--active">
    <!-- ===== Top Bar ===== -->
    <div class="h5-od-header">
      <button class="h5-od-back" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M15 18l-6-6 6-6" />
        </svg>
      </button>
      <h1 class="h5-od-title">订单详情</h1>
      <div class="h5-od-header-spacer"></div>
    </div>

    <!-- ===== Loading ===== -->
    <div v-if="loading" class="h5-od-loading">
      <div class="h5-od-spinner"></div>
      <span>加载中...</span>
    </div>

    <!-- ===== Main Content ===== -->
    <template v-if="order">
      <!-- Status Banner -->
      <div :class="['h5-od-status-banner', statusClass]">
        <div class="h5-od-status-icon">
          <svg v-if="order.status === 0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10" /><path d="M12 6v6l4 2" />
          </svg>
          <svg v-else-if="order.status === 1" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" /><polyline points="22 4 12 14.01 9 11.01" />
          </svg>
          <svg v-else-if="order.status === 2" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" /><polyline points="22 4 12 14.01 9 11.01" />
          </svg>
          <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10" /><line x1="15" y1="9" x2="9" y2="15" /><line x1="9" y1="9" x2="15" y2="15" />
          </svg>
        </div>
        <div class="h5-od-status-text">
          <span class="h5-od-status-label">{{ statusLabel }}</span>
          <span v-if="order.status === 0" class="h5-od-status-hint">请在30分钟内完成支付</span>
          <span v-if="order.status === 1" class="h5-od-status-hint">凭二维码前往体验现场</span>
        </div>
      </div>

      <!-- Order Info Card -->
      <div class="h5-od-card">
        <div class="h5-od-card-row">
          <span class="h5-od-card-label">订单编号</span>
          <span class="h5-od-card-value h5-od-card-value--mono">{{ order.order_no }}</span>
        </div>
        <div class="h5-od-card-divider"></div>
        <div class="h5-od-card-row">
          <span class="h5-od-card-label">项目名称</span>
          <span class="h5-od-card-value">{{ order.project_title }}</span>
        </div>
        <div class="h5-od-card-divider"></div>
        <div class="h5-od-card-row">
          <span class="h5-od-card-label">体验日期</span>
          <span class="h5-od-card-value">{{ order.session_date }}</span>
        </div>
        <div class="h5-od-card-divider"></div>
        <div class="h5-od-card-row">
          <span class="h5-od-card-label">体验时间</span>
          <span class="h5-od-card-value">{{ order.start_time }} ~ {{ order.end_time }}</span>
        </div>
        <div class="h5-od-card-divider"></div>
        <div class="h5-od-card-row">
          <span class="h5-od-card-label">购买数量</span>
          <span class="h5-od-card-value">{{ order.quantity }} 张</span>
        </div>
        <div class="h5-od-card-divider"></div>
        <div class="h5-od-card-row">
          <span class="h5-od-card-label">订单金额</span>
          <span class="h5-od-card-value h5-od-card-value--price">¥{{ order.amount }}</span>
        </div>
        <template v-if="order.payable_amount !== order.amount">
          <div class="h5-od-card-divider"></div>
          <div class="h5-od-card-row">
            <span class="h5-od-card-label">实付金额</span>
            <span class="h5-od-card-value h5-od-card-value--price">¥{{ order.payable_amount }}</span>
          </div>
        </template>
      </div>

      <!-- Ticket Cards (status 1: 待出行 / 已核销) -->
      <div v-if="(order.status === 1 || order.status === 2) && order.tickets?.length" class="h5-od-tickets-section">
        <div class="h5-od-section-title">入园凭证</div>
        <div v-for="ticket in order.tickets" :key="ticket.ticket_no" class="h5-od-ticket">
          <div class="h5-od-ticket-inner">
            <div class="h5-od-ticket-info">
              <div class="h5-od-ticket-label">电子票</div>
              <div class="h5-od-ticket-no">{{ ticket.ticket_no }}</div>
              <div class="h5-od-ticket-holder">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="8" r="4" />
                  <path d="M4 20c0-4 3.6-8 8-8s8 4 8 8" />
                </svg>
                <span>{{ ticket.holder_name || '持票人' }}</span>
              </div>
            </div>
            <div class="h5-od-ticket-qr">
              <div class="h5-od-qr-box">
                <QrCode :text="ticket.ticket_no" :size="56" fg="#111827" bg="#ffffff" />
              </div>
            </div>
          </div>
          <div class="h5-od-ticket-tear"></div>
          <div class="h5-od-ticket-footer">
            <span :class="['h5-od-ticket-status', ticket.status === 1 ? 'used' : 'unused']">
              {{ ticket.status === 1 ? '已使用' : '待使用' }}
            </span>
          </div>
        </div>
      </div>

      <!-- Action Buttons -->
      <div class="h5-od-actions">
        <button
          v-if="order.status === 0"
          class="h5-od-btn h5-od-btn--primary"
          @click="goPay"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="1" y="4" width="22" height="16" rx="2" />
            <path d="M1 10h22" />
          </svg>
          去支付
        </button>
        <button
          v-if="order.status === 1"
          class="h5-od-btn h5-od-btn--danger"
          @click="applyRefund"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="1 4 1 10 7 10" />
            <path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10" />
          </svg>
          申请退款
        </button>
        <button
          v-if="order.status === 2 && !order.reviewed"
          class="h5-od-btn h5-od-btn--primary"
          @click="goReview"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
          </svg>
          去评价
        </button>
        <button
          v-if="order.status === 0 || order.status === 1"
          class="h5-od-btn h5-od-btn--ghost"
          @click="applyInvoice"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
            <polyline points="14 2 14 8 20 8" />
            <line x1="16" y1="13" x2="8" y2="13" />
            <line x1="16" y1="17" x2="8" y2="17" />
          </svg>
          {{ order.invoice_status === 0 ? '申请发票' : '发票' + invoiceStatusLabel }}
        </button>
      </div>
    </template>

    <!-- ===== Empty / Error State ===== -->
    <div v-if="!loading && !order" class="h5-od-empty">
      <div class="h5-od-empty-icon">
        <svg viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="16" y="28" width="88" height="72" rx="12" stroke-opacity="0.25" />
          <path d="M16 48h88" stroke-opacity="0.15" />
          <path d="M40 12v16M80 12v16" stroke-opacity="0.25" stroke-linecap="round" />
          <path d="M48 76h24M56 68h8" stroke-opacity="0.2" stroke-linecap="round" />
        </svg>
      </div>
      <p class="h5-od-empty-text">订单信息不存在</p>
      <button class="h5-od-empty-btn" @click="goBack">返回</button>
    </div>

    <!-- ===== Payment Modal ===== -->
    <Teleport to="body">
      <div v-if="showPayModal" class="h5-od-pay-overlay" @click.self="cancelPay">
        <div class="h5-od-pay-sheet">
          <!-- Header -->
          <div class="h5-pay-header">
            <button class="h5-pay-close" @click="cancelPay">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
                <path d="M18 6L6 18M6 6l12 12" />
              </svg>
            </button>
            <span class="h5-pay-title">确认支付</span>
          </div>

          <!-- Amount -->
          <div class="h5-pay-amount">
            <span class="h5-pay-currency">¥</span>
            <span class="h5-pay-num">{{ order?.payable_amount || 0 }}</span>
          </div>

          <!-- Order Info -->
          <div class="h5-pay-info">
            <div class="h5-pay-row">
              <span>订单编号</span><span>{{ order?.order_no }}</span>
            </div>
            <div class="h5-pay-row">
              <span>项目名称</span><span>{{ order?.project_title || '--' }}</span>
            </div>
            <div class="h5-pay-row">
              <span>体验日期</span><span>{{ order?.session_date || '--' }}</span>
            </div>
          </div>

          <!-- Paying State -->
          <template v-if="!paySuccess">
            <!-- Channel selection -->
            <div class="h5-pay-channels">
              <div
                v-for="ch in payChannels"
                :key="ch.key"
                :class="['h5-pay-channel', { active: payChannel === ch.key }]"
                @click="payChannel = ch.key"
              >
                <div class="h5-pay-ch-icon" v-html="ch.icon" />
                <span class="h5-pay-ch-name">{{ ch.label }}</span>
                <div class="h5-pay-ch-check">
                  <svg viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                  </svg>
                </div>
              </div>
            </div>

            <!-- Confirm Button -->
            <button
              class="h5-pay-confirm"
              :disabled="paying"
              @click="confirmPay"
            >
              <div v-if="paying" class="h5-pay-spinner" />
              <span>{{ paying ? '支付中...' : '确认支付 ¥' + (order?.payable_amount || 0) }}</span>
            </button>
          </template>

          <!-- Success State -->
          <template v-else>
            <div class="h5-pay-success">
              <div class="h5-pay-success-icon">
                <svg viewBox="0 0 64 64" fill="none">
                  <circle cx="32" cy="32" r="30" stroke="#22c55e" stroke-width="3" fill="#f0fdf4" />
                  <path d="M20 33l7 7 17-17" stroke="#22c55e" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </div>
              <div class="h5-pay-success-text">支付成功</div>
              <button class="h5-pay-success-btn" @click="afterPay">查看订单</button>
            </div>
          </template>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, inject } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { tradeApi } from '@/api'
import QrCode from '@/components/QrCode.vue'
import type { OrderDetail } from '@/types'
import { ORDER_STATUS_LABEL, INVOICE_STATUS_LABEL } from '@/types'

const toast = inject<(msg: string) => void>('toast', (m) => console.log('[toast]', m))

/* ------------------------------------------------------------------ */
/*  State                                                              */
/* ------------------------------------------------------------------ */

const router = useRouter()
const route = useRoute()
const loading = ref(true)
const order = ref<OrderDetail | null>(null)
const showPayModal = ref(false)

/* ------------------------------------------------------------------ */
/*  Mock Fallback                                                      */
/* ------------------------------------------------------------------ */

const mockOrder: OrderDetail = {
  id: 1,
  order_no: 'YW20260818001',
  project_id: null,
  session_id: null,
  project_title: '纳西东巴文体验工坊',
  session_date: '2026-08-23',
  start_time: '09:00',
  end_time: '12:00',
  quantity: 1,
  amount: 128,
  payable_amount: 128,
  status: 1,
  pay_method: 'wechat',
  paid_at: '2026-08-18T10:00:00',
  created_at: '2026-08-18T10:00:00',
  tickets: [
    { ticket_no: 'T001', holder_name: '叶水金', status: 0, qr_code: 'QR001', used_at: null },
  ],
  reviewed: false,
  invoice_status: 0,
  invoice_no: null,
  invoice_title: null,
  project_status: 'operating',
}

/* ------------------------------------------------------------------ */
/*  Computed                                                           */
/* ------------------------------------------------------------------ */

const statusLabel = computed(() => ORDER_STATUS_LABEL[order.value?.status ?? -1] ?? '未知')

const invoiceStatusLabel = computed(() => INVOICE_STATUS_LABEL[order.value?.invoice_status ?? -1] ?? '')

const statusClass = computed(() => {
  const map: Record<number, string> = {
    0: 'h5-od-status--orange',
    1: 'h5-od-status--purple',
    2: 'h5-od-status--green',
    3: 'h5-od-status--dim',
    4: 'h5-od-status--dim',
  }
  return map[order.value?.status ?? -1] ?? 'h5-od-status--dim'
})

/* ------------------------------------------------------------------ */
/*  Actions                                                            */
/* ------------------------------------------------------------------ */

function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/h5/trips')
  }
}

async function goPay() {
  if (!order.value) return
  showPayModal.value = true
  paySuccess.value = false
  paying.value = false
}

function cancelPay() {
  if (paying.value) return
  showPayModal.value = false
}

const payChannel = ref('wechat')
const paying = ref(false)
const paySuccess = ref(false)

const payChannels = [
  {
    key: 'wechat',
    label: '微信支付',
    icon: '<svg viewBox="0 0 24 24" fill="none" width="24" height="24"><path d="M8.5 11a1 1 0 100-2 1 1 0 000 2zM5.5 11a1 1 0 100-2 1 1 0 000 2z" fill="#07C160"/><path d="M12 2C6.477 2 2 6.012 2 10.94c0 2.777 1.434 5.255 3.673 6.865l-.92 2.734a.5.5 0 00.476.661h3.12a.5.5 0 00.455-.286l.72-1.49A8.19 8.19 0 0012 19.88c5.523 0 10-4.012 10-8.94C22 6.012 17.523 2 12 2z" fill="#07C160"/></svg>',
  },
  {
    key: 'alipay',
    label: '支付宝',
    icon: '<svg viewBox="0 0 24 24" fill="none" width="24" height="24"><rect width="24" height="24" rx="4" fill="#1677FF"/><path d="M14.5 15.5c-3 1.5-6.5.5-8-2s-.5-6.5 2-8 6.5-.5 8 2 .5 6.5-2 8z" stroke="#fff" stroke-width="1.2" fill="none"/><path d="M9 9.5c.8-.3 2-.1 2.5.5" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/></svg>',
  },
]

async function confirmPay() {
  if (!order.value) return
  paying.value = true
  try {
    await tradeApi.pay(order.value.id, payChannel.value)
    paySuccess.value = true
  } catch (e: any) {
    toast(e?.message || '支付失败，请重试')
  } finally {
    paying.value = false
  }
}

function afterPay() {
  showPayModal.value = false
  loadOrder()
}

async function applyRefund() {
  if (!order.value) return
  try {
    await tradeApi.applyRefund(order.value.id, '用户主动申请退款')
    toast('退款申请已提交')
    // Reload order
    await loadOrder()
  } catch {
    toast('退款申请失败，请稍后重试')
  }
}

function goReview() {
  if (!order.value) return
  if (order.value.project_id) {
    router.push(`/h5/project/${order.value.project_id}?review=1&order_id=${order.value.id}`)
  } else {
    toast('项目信息不完整')
  }
}

async function applyInvoice() {
  if (!order.value) return
  if (order.value.invoice_status !== 0) return
  try {
    await tradeApi.applyInvoice(order.value.id, '个人')
    toast('发票申请已提交')
    await loadOrder()
  } catch {
    toast('发票申请失败，请稍后重试')
  }
}

/* ------------------------------------------------------------------ */
/*  Data Loading                                                       */
/* ------------------------------------------------------------------ */

async function loadOrder() {
  loading.value = true
  const id = Number(route.params.id)
  try {
    if (id) {
      const res = await tradeApi.orderDetail(id)
      order.value = res as OrderDetail
    } else {
      order.value = mockOrder
    }
  } catch {
    order.value = mockOrder
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadOrder()
  if (route.query.autoPay === '1' && order.value?.status === 0) {
    showPayModal.value = true
    paySuccess.value = false
    paying.value = false
  }
})
</script>

<style scoped>
/* ================================================================ */
/*  Order Detail Page                                                */
/* ================================================================ */

.h5-page--active {
  position: fixed;
  inset: 0;
  z-index: 80;
  background: #f5f5f7;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 100px;
  transform: none !important;
}

.h5-page--active::-webkit-scrollbar { display: none; }

/* ---- Header ---- */
.h5-od-header {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #fff;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  position: sticky;
  top: 0;
  z-index: 10;
}

.h5-od-back {
  width: 36px;
  height: 36px;
  border: none;
  background: #f3f4f6;
  border-radius: 10px;
  display: grid;
  place-items: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: background 0.2s;
}

.h5-od-back:active { background: #e5e7eb; }

.h5-od-back svg { width: 20px; height: 20px; color: #374151; }

.h5-od-title {
  flex: 1;
  text-align: center;
  font-size: 17px;
  font-weight: 600;
  color: #111827;
  margin: 0;
}

.h5-od-header-spacer { width: 36px; flex-shrink: 0; }

/* ---- Status Banner ---- */
.h5-od-status-banner {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px 20px;
  margin: 12px 16px 0;
  border-radius: 14px;
}

.h5-od-status--orange { background: linear-gradient(135deg, #fef3c7, #fde68a); }
.h5-od-status--orange .h5-od-status-icon { color: #d97706; }
.h5-od-status--orange .h5-od-status-label { color: #92400e; }

.h5-od-status--purple { background: linear-gradient(135deg, #ede9fe, #ddd6fe); }
.h5-od-status--purple .h5-od-status-icon { color: #7c3aed; }
.h5-od-status--purple .h5-od-status-label { color: #5b21b6; }

.h5-od-status--green { background: linear-gradient(135deg, #d1fae5, #a7f3d0); }
.h5-od-status--green .h5-od-status-icon { color: #059669; }
.h5-od-status--green .h5-od-status-label { color: #065f46; }

.h5-od-status--dim { background: linear-gradient(135deg, #f3f4f6, #e5e7eb); }
.h5-od-status--dim .h5-od-status-icon { color: #9ca3af; }
.h5-od-status--dim .h5-od-status-label { color: #6b7280; }

.h5-od-status-icon svg { width: 36px; height: 36px; }

.h5-od-status-text {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.h5-od-status-label {
  font-size: 18px;
  font-weight: 700;
}

.h5-od-status-hint {
  font-size: 12px;
  color: #6b7280;
}

/* ---- Card ---- */
.h5-od-card {
  background: #fff;
  border-radius: 14px;
  margin: 12px 16px 0;
  padding: 0 16px;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.04);
}

.h5-od-card-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 0;
}

.h5-od-card-label {
  font-size: 13px;
  color: #9ca3af;
  flex-shrink: 0;
}

.h5-od-card-value {
  font-size: 14px;
  color: #111827;
  font-weight: 500;
  text-align: right;
  max-width: 60%;
  word-break: break-all;
}

.h5-od-card-value--mono {
  font-family: 'SF Mono', 'Menlo', monospace;
  font-size: 13px;
  letter-spacing: 0.3px;
}

.h5-od-card-value--price {
  color: #dc2626;
  font-weight: 700;
  font-size: 16px;
}

.h5-od-card-divider {
  height: 1px;
  background: rgba(0, 0, 0, 0.04);
}

/* ---- Tickets Section ---- */
.h5-od-tickets-section {
  margin-top: 16px;
  padding: 0 16px;
}

.h5-od-section-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 10px;
  padding-left: 2px;
}

.h5-od-ticket {
  border-radius: 14px;
  background: linear-gradient(135deg, #7c3aed 0%, #a855f7 50%, #c084fc 100%);
  overflow: hidden;
  position: relative;
  margin-bottom: 12px;
}

.h5-od-ticket::before {
  content: '';
  position: absolute;
  top: -20px;
  right: -20px;
  width: 70px;
  height: 70px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
}

.h5-od-ticket::after {
  content: '';
  position: absolute;
  bottom: -15px;
  left: 25%;
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.06);
}

.h5-od-ticket-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  position: relative;
  z-index: 1;
}

.h5-od-ticket-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.h5-od-ticket-label {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.65);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  font-weight: 500;
}

.h5-od-ticket-no {
  font-size: 16px;
  font-weight: 700;
  color: #fff;
  font-family: 'SF Mono', 'Menlo', monospace;
  letter-spacing: 0.5px;
}

.h5-od-ticket-holder {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.85);
}

.h5-od-ticket-holder svg { width: 14px; height: 14px; }

.h5-od-ticket-qr {
  width: 72px;
  height: 72px;
  background: #fff;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  z-index: 1;
}

.h5-od-qr-box { width: 64px; height: 64px; display: flex; align-items: center; justify-content: center; overflow: hidden; border-radius: 6px; }
.h5-od-qr-box canvas { display: block; }

.h5-od-ticket-tear {
  position: relative;
  height: 1px;
  margin: 0 16px;
}

.h5-od-ticket-tear::before {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  border-top: 2px dashed rgba(255, 255, 255, 0.2);
}

.h5-od-ticket-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px 12px;
  position: relative;
  z-index: 1;
}

.h5-od-ticket-status {
  font-size: 12px;
  font-weight: 500;
  padding: 3px 10px;
  border-radius: 10px;
}

.h5-od-ticket-status.used {
  background: rgba(255, 255, 255, 0.2);
  color: rgba(255, 255, 255, 0.7);
}

.h5-od-ticket-status.unused {
  background: rgba(255, 255, 255, 0.25);
  color: #fff;
}

/* ---- Actions ---- */
.h5-od-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 20px 16px 24px;
}

.h5-od-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  padding: 14px 20px;
  border-radius: 14px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  border: none;
  transition: all 0.2s ease;
}

.h5-od-btn:active { transform: scale(0.98); }

.h5-od-btn svg { width: 18px; height: 18px; }

.h5-od-btn--primary {
  background: linear-gradient(135deg, #7c3aed, #a855f7);
  color: #fff;
  box-shadow: 0 4px 14px rgba(124, 58, 237, 0.3);
}

.h5-od-btn--primary:active {
  box-shadow: 0 2px 8px rgba(124, 58, 237, 0.3);
}

.h5-od-btn--danger {
  background: linear-gradient(135deg, #ef4444, #f87171);
  color: #fff;
  box-shadow: 0 4px 14px rgba(239, 68, 68, 0.25);
}

.h5-od-btn--danger:active {
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
}

.h5-od-btn--ghost {
  background: #fff;
  color: #7c3aed;
  border: 1px solid #e5e7eb;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.h5-od-btn--ghost:active { background: #f9fafb; }

/* ---- Empty State ---- */
.h5-od-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 32px 40px;
  text-align: center;
}

.h5-od-empty-icon { width: 100px; height: 100px; color: #d1d5db; margin-bottom: 20px; }
.h5-od-empty-icon svg { width: 100%; height: 100%; }

.h5-od-empty-text {
  font-size: 16px;
  font-weight: 600;
  color: #6b7280;
  margin: 0 0 24px;
}

.h5-od-empty-btn {
  padding: 10px 32px;
  border: none;
  border-radius: 24px;
  background: linear-gradient(135deg, #7c3aed, #a855f7);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
  transition: transform 0.2s ease;
}

.h5-od-empty-btn:active { transform: scale(0.96); }

/* ---- Loading ---- */
.h5-od-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 80px 40px;
  font-size: 13px;
  color: #9ca3af;
}

.h5-od-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid #e5e7eb;
  border-top-color: #7c3aed;
  border-radius: 50%;
  animation: h5-od-spin 0.6s linear infinite;
}

@keyframes h5-od-spin {
  to { transform: rotate(360deg); }
}

/* ================================================================
   Payment Modal
   ================================================================ */
.h5-od-pay-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  animation: h5-pay-fade-in 0.2s ease;
}

.h5-od-pay-sheet {
  width: 100%;
  max-width: 480px;
  background: #fff;
  border-radius: 20px 20px 0 0;
  padding: 0 20px 34px;
  animation: h5-pay-slide-up 0.3s ease;
}

@keyframes h5-pay-fade-in { from { opacity: 0 } }
@keyframes h5-pay-slide-up { from { transform: translateY(100%) } }

.h5-pay-header {
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  padding: 18px 0;
  border-bottom: 1px solid #f3f4f6;
}

.h5-pay-close {
  position: absolute;
  left: 0;
  width: 32px;
  height: 32px;
  border: none;
  background: #f3f4f6;
  border-radius: 50%;
  display: grid;
  place-items: center;
  cursor: pointer;
  color: #6b7280;
}
.h5-pay-close:active { background: #e5e7eb; }
.h5-pay-close svg { width: 16px; height: 16px; }

.h5-pay-title {
  font-size: 16px;
  font-weight: 600;
  color: #111827;
}

.h5-pay-amount {
  display: flex;
  align-items: baseline;
  justify-content: center;
  padding: 28px 0 20px;
}

.h5-pay-currency {
  font-size: 22px;
  font-weight: 700;
  color: #111827;
  margin-right: 4px;
}

.h5-pay-num {
  font-size: 42px;
  font-weight: 800;
  color: #111827;
  letter-spacing: -1px;
}

.h5-pay-info {
  background: #f9fafb;
  border-radius: 12px;
  padding: 4px 16px;
  margin-bottom: 20px;
}

.h5-pay-row {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  font-size: 13px;
  border-bottom: 1px solid #f3f4f6;
}
.h5-pay-row:last-child { border-bottom: none; }
.h5-pay-row span:first-child { color: #9ca3af; }
.h5-pay-row span:last-child { color: #374151; font-weight: 500; max-width: 60%; text-align: right; word-break: break-all; }

.h5-pay-channels {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 24px;
}

.h5-pay-channel {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border: 1.5px solid #e5e7eb;
  border-radius: 12px;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}
.h5-pay-channel:active { background: #f9fafb; }
.h5-pay-channel.active {
  border-color: #7c3aed;
  background: #faf5ff;
}

.h5-pay-ch-icon {
  width: 24px;
  height: 24px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.h5-pay-ch-name {
  flex: 1;
  font-size: 15px;
  font-weight: 500;
  color: #111827;
}

.h5-pay-ch-check {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  color: #d1d5db;
  transition: color 0.2s;
}
.h5-pay-channel.active .h5-pay-ch-check { color: #7c3aed; }
.h5-pay-ch-check svg { width: 100%; height: 100%; }

.h5-pay-confirm {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 16px;
  border: none;
  border-radius: 14px;
  font-size: 16px;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(135deg, #22c55e, #16a34a);
  box-shadow: 0 4px 14px rgba(34, 197, 94, 0.35);
  cursor: pointer;
  transition: transform 0.15s, box-shadow 0.15s;
}
.h5-pay-confirm:active { transform: scale(0.98); }
.h5-pay-confirm:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }

.h5-pay-spinner {
  width: 20px;
  height: 20px;
  border: 2.5px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: h5-od-spin 0.6s linear infinite;
}

.h5-pay-success {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px 0 12px;
}

.h5-pay-success-icon {
  width: 64px;
  height: 64px;
  margin-bottom: 16px;
  animation: h5-pay-pop 0.35s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

@keyframes h5-pay-pop {
  from { transform: scale(0.3); opacity: 0 }
}

.h5-pay-success-text {
  font-size: 18px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 20px;
}

.h5-pay-success-btn {
  width: 100%;
  padding: 14px;
  border: none;
  border-radius: 14px;
  font-size: 15px;
  font-weight: 600;
  color: #fff;
  background: linear-gradient(135deg, #7c3aed, #a855f7);
  box-shadow: 0 4px 14px rgba(124, 58, 237, 0.3);
  cursor: pointer;
  transition: transform 0.15s;
}
.h5-pay-success-btn:active { transform: scale(0.98); }
</style>
