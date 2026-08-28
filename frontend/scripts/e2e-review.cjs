/** 评价流程 E2E：购票 → 支付 → 后台核销 → 移动端提交评价 */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'
const phone = '139' + String(Date.now()).slice(-9)

async function api(path, opts = {}) {
  const r = await fetch(BASE + '/api/v1' + path, opts)
  return r.json()
}

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } })
  page.on('pageerror', (e) => console.log('PAGEERROR:', e.message.slice(0, 160)))

  // 注册登录
  await page.goto(BASE + '/login', { waitUntil: 'networkidle' })
  await page.fill('.login-card__form input[type=tel]', phone)
  await page.fill('.login-card__form input[type=text]', '123456')
  await page.click('.seg__item:nth-child(2)')
  await page.click('.login-card__form button[type=submit]')
  await page.waitForURL(BASE + '/', { timeout: 15000 })
  const token = await page.evaluate(() => localStorage.getItem('yy_access_token'))
  console.log('登录 OK')

  // API：找运营项目可售场次 → 下单支付
  const projs = await api('/project')
  let pid = null, sid = null
  for (const p of projs.data.items) {
    if (p.status !== 'operating' || !p.admission_passed) continue
    const sess = await api(`/project/${p.id}/sessions`)
    const s = sess.data.find((x) => x.remaining > 0)
    if (s) { pid = p.id; sid = s.id; break }
  }
  if (!pid) { console.log('SKIP: 无运营可售场次'); await browser.close(); return }
  const H = { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token }
  const order = (await api('/trade/orders', { method: 'POST', headers: H, body: JSON.stringify({ project_id: pid, session_id: sid, quantity: 1 }) })).data
  await api(`/trade/orders/${order.id}/pay`, { method: 'POST', headers: H })
  const detail = (await api(`/trade/orders/${order.id}`, { headers: H })).data
  // 景区后台核销
  const tS = (await api('/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ phone: '13800000003', code: '123456' }) })).data.access_token
  const v = await api(`/trade/tickets/${detail.tickets[0].ticket_no}/verify`, { method: 'POST', headers: { Authorization: 'Bearer ' + tS } })
  console.log('核销:', v.data.status)

  // 移动端订单详情 → 提交评价
  await page.goto(`${BASE}/order/${order.id}`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(1200)
  const canReview = await page.evaluate(() => document.body.innerText.includes('去评价'))
  console.log('可评价入口:', canReview)
  if (canReview) {
    await page.click('button:has-text("去评价")')
    await page.waitForTimeout(500)
    await page.fill('textarea', 'E2E 评价：体验很棒，期待再来')
    await page.click('.form button:has-text("提交评价")')
    await page.waitForTimeout(1500)
    const result = await page.evaluate(() => document.body.innerText.includes('已提交') || document.body.innerText.includes('已评价'))
    console.log('评价提交:', result)
  }
  await browser.close()
  console.log('REVIEW E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
