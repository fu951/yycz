/** 移动端购买闭环 E2E：发现 → 项目详情 → 下单支付 → 行程凭证 */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'
const phone = '139' + String(Date.now()).slice(-9)

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } })
  page.on('pageerror', (e) => console.log('PAGEERROR:', e.message.slice(0, 160)))

  // 登录
  await page.goto(BASE + '/login', { waitUntil: 'networkidle' })
  await page.fill('.login-card__form input[type=tel]', phone)
  await page.fill('.login-card__form input[type=text]', '123456')
  await page.click('.seg__item:nth-child(2)')
  await page.click('.login-card__form button[type=submit]')
  await page.waitForURL(BASE + '/', { timeout: 15000 })
  console.log('登录 OK')

  // 从 API 挑选含可售场次的项目
  const projs = await (await fetch(`${BASE}/api/v1/project`)).json()
  let target = null
  for (const p of projs.data.items) {
    const sess = await (await fetch(`${BASE}/api/v1/project/${p.id}/sessions`)).json()
    if (sess.data.some((s) => s.remaining > 0)) { target = { pid: p.id, title: p.title }; break }
  }
  console.log('目标项目:', target ? target.title : '无')
  if (!target) { await browser.close(); console.log('SKIP: 无有场次项目'); return }
  const projUrl = `${BASE}/project/${target.pid}`

  await page.goto(projUrl, { waitUntil: 'networkidle' })
  await page.waitForTimeout(1200)
  const hasSession = await page.evaluate(() => {
    const items = [...document.querySelectorAll('.session__item')]
    return items.length
  })
  console.log('项目详情场次数:', hasSession)

  // 选择场次 + 下单支付
  const sellable = await page.evaluate(() => {
    const items = [...document.querySelectorAll('.session__item')]
    const s = items.find((i) => !i.textContent.includes('剩 0'))
    if (s) s.click()
    return !!s
  })
  if (sellable) {
    await page.click('.session__buy .glass-btn--primary')
    await page.waitForTimeout(2500)
    const msg = await page.evaluate(() => {
      const el = document.querySelector('.session__message')
      return el ? el.textContent.trim() : document.body.innerText.slice(0, 120)
    })
    console.log('下单支付结果:', msg)

    // 行程 → 订单 → 凭证（详情页无 TabBar，直接跳转）
    await page.goto(BASE + '/trips', { waitUntil: 'networkidle' })
    await page.waitForTimeout(1200)
    const orderCount = await page.evaluate(() => document.querySelectorAll('.trips .item').length)
    console.log('行程订单数:', orderCount)
    if (orderCount) {
      await page.click('.trips .item')
      await page.waitForTimeout(1200)
      const detail = await page.evaluate(() => ({
        hasTicket: document.body.innerText.includes('电子凭证'),
        hasVoucher: document.body.innerText.includes('未使用'),
        hasProject: document.body.innerText.includes('古村夜游灯会'),
      }))
      console.log('订单详情:', JSON.stringify(detail))
    }
  } else {
    console.log('无可售场次')
  }
  await browser.close()
  console.log('BUY E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })

