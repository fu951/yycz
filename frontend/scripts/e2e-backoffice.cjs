/** 验证：景区工作台新增「订单」「结算」tab + 系统后台开票操作 */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'

async function login(phone) {
  const r = await fetch(`${BASE}/api/v1/auth/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone, code: '123456' }),
  })
  return (await r.json()).data.access_token
}

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const pc = await browser.newPage({ viewport: { width: 1366, height: 820 } })
  pc.on('pageerror', (e) => console.log('PAGEERROR:', e.message.slice(0, 160)))

  // 景区工作台：订单 + 结算 tab
  const tS = await login('13800000003')
  await pc.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
  await pc.evaluate((t) => localStorage.setItem('yy_access_token', t), tS)
  await pc.goto(BASE + '/console/scenic', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1300)
  const icons = await pc.evaluate(() => [...document.querySelectorAll('.ws-bar__label')].map((e) => e.textContent.trim()))
  console.log('景区功能:', JSON.stringify(icons))

  // 订单 tab
  await pc.evaluate(() => { const b = [...document.querySelectorAll('.ws-bar__item')].find((x) => x.textContent.includes('订单')); b?.click() })
  await pc.waitForTimeout(1200)
  const orders = await pc.evaluate(() => ({
    title: document.body.innerText.includes('订单查看'),
    count: document.querySelectorAll('.ws-item').length,
  }))
  console.log('景区订单:', JSON.stringify(orders))

  // 结算 tab
  await pc.evaluate(() => { const b = [...document.querySelectorAll('.ws-bar__item')].find((x) => x.textContent.includes('结算')); b?.click() })
  await pc.waitForTimeout(1200)
  const settle = await pc.evaluate(() => ({
    title: document.body.innerText.includes('对账与结算确认'),
    count: document.querySelectorAll('.ws-item').length,
    hasConfirm: document.body.innerText.includes('确认结算'),
  }))
  console.log('景区结算:', JSON.stringify(settle))

  // 系统后台：订单详情开票
  const tP = await login('13800000001')
  await pc.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
  await pc.evaluate((t) => localStorage.setItem('yy_access_token', t), tP)
  await pc.goto(BASE + '/system', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1000)
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[3].click() }) // 交易管理
  await pc.waitForTimeout(1400)
  const orderItems = await pc.evaluate(() => document.querySelectorAll('.ws-item').length)
  console.log('系统后台订单数:', orderItems)
  if (orderItems) {
    await pc.click('.ws-item')
    await pc.waitForTimeout(1200)
    const hasInvoice = await pc.evaluate(() => document.body.innerText.includes('发票处理') || document.body.innerText.includes('发票状态'))
    console.log('订单详情含发票信息:', hasInvoice)
  }

  await browser.close()
  console.log('BACKOFFICE E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
