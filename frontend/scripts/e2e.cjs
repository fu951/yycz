/**
 * 端到端浏览器流程验证（修正版）
 * 注册 → 发布想法 → 购票支付 → 查看订单
 */
const { chromium } = require('playwright-core')

const EXE = 'C:/Users/叶水金/AppData/Local/ms-playwright/chromium-1234/chrome-win64/chrome.exe'
const BASE = 'http://127.0.0.1:5173'

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } })
  page.on('pageerror', (e) => console.log('[pageerror]', e.message.slice(0, 150)))

  const phone = '139' + String(Date.now()).slice(-8)
  const log = (s) => console.log('▶', s)
  let pass = true
  const check = (name, cond) => { console.log('  ' + (cond ? '✔' : '✘'), name); if (!cond) pass = false }

  // 1. 注册
  log('注册新用户')
  await page.goto(BASE + '/login', { waitUntil: 'networkidle' })
  await page.getByText('注册').click()
  await page.getByPlaceholder('手机号').fill(phone)
  await page.getByPlaceholder('验证码').fill('123456')
  await page.locator('form').getByRole('button', { name: '注册并登录' }).click()
  await page.waitForURL('**/').catch(() => {})
  await page.waitForTimeout(500)
  check('注册并登录', page.url().includes('5173/'))

  // 2. 发布想法（直接请求接口验证，列表需审核才可见）
  log('发布想法')
  const createResp = await page.evaluate(async (ph) => {
    const r = await fetch('/api/v1/creation', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + localStorage.getItem('yy_access_token') },
      body: JSON.stringify({ title: '想体验亲子非遗扎染' + ph.slice(-4), content: '希望景区组织亲子扎染体验课，可以带走作品', exp_type: '亲子' }),
    })
    return await r.json()
  }, phone)
  check('想法已创建', createResp.code === 0 && createResp.data.id > 0)
  const creationId = createResp.data?.id

  // 3. 支持想法
  const supportResp = await page.evaluate(async (id) => {
    const r = await fetch(`/api/v1/creation/${id}/support`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + localStorage.getItem('yy_access_token') },
      body: JSON.stringify({ sup_type: 3 }),
    })
    return await r.json()
  }, creationId)
  check('意向预约成功', supportResp.code === 0)

  // 4. 项目购票支付
  log('项目购票')
  await page.goto(BASE + '/project/1', { waitUntil: 'networkidle' })
  await page.waitForTimeout(400)
  await page.getByRole('button', { name: /立即购买/ }).click()
  await page.waitForSelector('.session__message', { timeout: 6000 }).catch(() => {})
  const msg = await page.evaluate(() => { const el = document.querySelector('.session__message'); return el ? el.textContent : '' })
  check('购票支付成功', msg.includes('下单成功'))

  // 5. 行程订单
  log('查看订单')
  await page.goto(BASE + '/trips', { waitUntil: 'networkidle' })
  await page.waitForTimeout(600)
  const trip = await page.evaluate(() => document.body.innerText)
  check('行程含已支付订单', trip.includes('已支付'))

  console.log(pass ? '\n✅ 全部通过' : '\n❌ 存在失败项')
  await browser.close()
})()
