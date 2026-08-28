/* 移动端适配检查：多视口宽度下验证 无横向溢出 / FAB 可见 / 表情面板适配 / 底栏贴合 / 弹层适配 */
const { chromium } = require('playwright-core')

const BASE = 'http://127.0.0.1:5173'
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
const WIDTHS = [320, 360, 390, 430, 480, 768]

const results = []
const log = (name, ok, detail = '') => {
  results.push({ name, ok })
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  -> ' + detail : ''}`)
}

;(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EDGE })

  const loginResp = await (await fetch(BASE + '/api/v1/auth/login', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone: '13967127994', code: '123456' }),
  })).json()
  const token = loginResp.data.access_token

  for (const width of WIDTHS) {
    const page = await browser.newPage({ viewport: { width, height: 844 } })
    await page.addInitScript((t) => localStorage.setItem('yy_access_token', t), token)
    const tag = `${width}px`

    try {
      // 1. 社区页：无横向溢出 + FAB 可见
      await page.goto(BASE + '/', { waitUntil: 'domcontentloaded', timeout: 30000 })
      await page.waitForSelector('.feed .post', { timeout: 20000 })
      const hOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
      log(`[${tag}] 社区页无横向溢出`, !hOverflow)
      const fab = await page.locator('.fab').boundingBox()
      const fabOk = fab && fab.x >= 0 && fab.x + fab.width <= width && fab.y + fab.height <= 844
      log(`[${tag}] 发布按钮完全可见`, !!fabOk, fab ? `x=${Math.round(fab.x)} w=${Math.round(fab.width)}` : 'no box')

      // 2. 联系人页
      await page.click('.tab-bar a[href="/contacts"]')
      await page.waitForSelector('.friend-item', { timeout: 20000 })
      const cOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
      log(`[${tag}] 联系人页无横向溢出`, !cOverflow)

      // 3. 聊天页：输入栏贴底
      await page.locator('.friend-item').first().click()
      await page.waitForSelector('.chat__input', { timeout: 20000 })
      await page.waitForSelector('.chat__bubble', { timeout: 20000 })
      const inputBox = await page.locator('.chat__inputbar').boundingBox()
      const inputOk = inputBox && Math.abs(inputBox.y + inputBox.height - 844) <= 2 && inputBox.x >= 0 && inputBox.x + inputBox.width <= width
      log(`[${tag}] 聊天输入栏贴底且不出界`, !!inputOk, inputBox ? `y=${Math.round(inputBox.y)} h=${Math.round(inputBox.height)}` : 'no box')
      const chOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
      log(`[${tag}] 聊天页无横向溢出`, !chOverflow)

      // 4. 表情面板在视口内
      await page.locator('.chat__tool').first().click()
      await page.waitForSelector('.chat__emoji', { timeout: 8000 })
      const emoji = await page.locator('.chat__emoji').boundingBox()
      const emojiOk = emoji && emoji.x >= 0 && emoji.x + emoji.width <= width && emoji.y + emoji.height <= 844
      log(`[${tag}] 表情面板在视口内`, !!emojiOk, emoji ? `x=${Math.round(emoji.x)} w=${Math.round(emoji.width)}` : 'no box')

      // 5. 应用页 + 发布弹层
      await page.goto(BASE + '/apps', { waitUntil: 'domcontentloaded' })
      await page.waitForSelector('.apps__grid .apps__cell', { timeout: 20000 })
      const aOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
      log(`[${tag}] 应用页无横向溢出`, !aOverflow)
      await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
      await page.waitForSelector('.fab', { timeout: 20000 })
      await page.click('.fab')
      await page.waitForSelector('.composer', { timeout: 10000 })
      await page.waitForTimeout(700) // 等待入场动画结束再测量
      const composer = await page.locator('.composer').boundingBox()
      const composerOk = composer && composer.x >= 0 && composer.x + composer.width <= width && composer.y + composer.height <= 844
      log(`[${tag}] 发布弹层在视口内`, !!composerOk, composer ? `x=${Math.round(composer.x)} w=${Math.round(composer.width)} h=${Math.round(composer.height)}` : 'no box')
    } catch (e) {
      log(`[${tag}] 流程异常`, false, e.message.slice(0, 80))
    } finally {
      await page.close()
    }
  }

  await browser.close()
  const failed = results.filter((r) => !r.ok).length
  console.log(`\n==== ${results.length - failed}/${results.length} PASSED (${failed} FAILED) ====`)
  process.exit(failed ? 1 : 0)
})()