/* 验证：《用户协议》《隐私政策》页面公开可访问 + 登录页/我的页入口 */
const { chromium } = require('playwright-core')

const BASE = 'http://127.0.0.1:5173'
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'

const results = []
const log = (name, ok, detail = '') => {
  results.push({ name, ok })
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  -> ' + detail : ''}`)
}

;(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EDGE })
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } })

  try {
    // 1. 未登录直接访问协议页（公开）
    await page.goto(BASE + '/agreement', { waitUntil: 'domcontentloaded', timeout: 30000 })
    await page.waitForSelector('.doc__title', { timeout: 15000 })
    const t1 = await page.locator('.doc__title').textContent()
    const h2count = await page.locator('.doc__body h2').count()
    log('用户协议页公开访问', t1.includes('用户协议') && h2count >= 8, `${h2count} 章节`)
    await page.screenshot({ path: 'scripts/out/20-agreement.png', fullPage: true })

    await page.goto(BASE + '/privacy', { waitUntil: 'domcontentloaded', timeout: 30000 })
    await page.waitForSelector('.doc__title', { timeout: 15000 })
    const t2 = await page.locator('.doc__title').textContent()
    const h2b = await page.locator('.doc__body h2').count()
    log('隐私政策页公开访问', t2.includes('隐私政策') && h2b >= 7, `${h2b} 章节`)
    await page.screenshot({ path: 'scripts/out/21-privacy.png', fullPage: true })

    // 2. 登录页入口链接
    await page.goto(BASE + '/login', { waitUntil: 'domcontentloaded', timeout: 30000 })
    await page.waitForSelector('.login-card__link', { timeout: 15000 })
    const links = await page.locator('.login-card__link').allTextContents()
    log('登录页协议链接', links.length === 2, links.join(' | '))
    await page.locator('.login-card__link', { hasText: '隐私政策' }).click()
    await page.waitForURL(/\/privacy/, { timeout: 15000 })
    log('登录页点击进入隐私政策', true)

    // 3. 我的页底部入口（登录后）
    const loginResp = await page.request.post(BASE + '/api/v1/auth/login', {
      data: { phone: '13967127994', code: '123456' },
    })
    const token = (await loginResp.json()).data.access_token
    await page.addInitScript((t) => localStorage.setItem('yy_access_token', t), token)
    await page.goto(BASE + '/mine', { waitUntil: 'domcontentloaded', timeout: 30000 })
    await page.waitForSelector('.mine__legal', { timeout: 15000 })
    const legalText = await page.locator('.mine__legal').textContent()
    log('我的页底部法律入口', legalText.includes('用户协议') && legalText.includes('隐私政策'), legalText.trim().slice(0, 30))
    await page.locator('.mine__legal-link', { hasText: '用户协议' }).click()
    await page.waitForURL(/\/agreement/, { timeout: 15000 })
    log('我的页点击进入用户协议', true)
  } catch (e) {
    console.error('FATAL', e.message)
  } finally {
    await browser.close()
  }

  const failed = results.filter((r) => !r.ok).length
  console.log(`\n==== ${results.length - failed}/${results.length} PASSED (${failed} FAILED) ====`)
  process.exit(failed ? 1 : 0)
})()