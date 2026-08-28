/* 聚焦验证：底部导航中间为系统logo + 游愿，顺序 社区 | 游愿 | 联系人 */
const { chromium } = require('playwright-core')

const BASE = 'http://127.0.0.1:5173'
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'

;(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EDGE })
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } })
  try {
    const loginResp = await page.request.post(BASE + '/api/v1/auth/login', {
      data: { phone: '13967127994', code: '123456' },
    })
    const token = (await loginResp.json()).data.access_token
    await page.addInitScript((t) => localStorage.setItem('yy_access_token', t), token)

    await page.goto(BASE + '/', { waitUntil: 'domcontentloaded', timeout: 30000 })
    await page.waitForSelector('.feed .post', { timeout: 15000 })

    const labels = await page.locator('.tab-bar__item .tab-bar__label').allTextContents()
    console.log('tab labels:', JSON.stringify(labels.map((s) => s.trim())))

    const middle = page.locator('.tab-bar__item').nth(1)
    const logoImg = await middle.locator('.tab-bar__logo').count()
    const logoSrc = (await middle.locator('.tab-bar__logo').getAttribute('src').catch(() => '')) || ''
    console.log('middle logo img count:', logoImg, '| src ends with logo.svg:', logoSrc.includes('logo.svg'))
    console.log('middle label:', (await middle.locator('.tab-bar__label').textContent()).trim())

    const okOrder = JSON.stringify(labels.map((s) => s.trim())) === JSON.stringify(['社区', '游愿', '联系人'])
    const okMiddle = logoImg === 1 && logoSrc.includes('logo.svg')
    console.log(okOrder && okMiddle ? 'PASS 底部导航 = 社区 | 游愿(系统logo) | 联系人' : 'FAIL')
    await page.screenshot({ path: 'scripts/out/07-tabbar-brand.png' })
  } catch (e) {
    console.error('ERR', e)
  } finally {
    await browser.close()
  }
})()