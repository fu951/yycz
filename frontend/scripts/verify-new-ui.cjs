/* 游客端新版三大页面（社区/联系人/应用）+ 帖子详情 + 聊天 的端到端界面验证与截图 */
const { chromium } = require('playwright-core')
const fs = require('fs')
const path = require('path')

const BASE = 'http://127.0.0.1:5173'
const OUT = path.join(__dirname, 'out')
fs.mkdirSync(OUT, { recursive: true })

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
const results = []
const log = (name, ok, detail = '') => {
  results.push({ name, ok, detail })
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  -> ' + detail : ''}`)
}

;(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EDGE })
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 })

  try {
    // 1. 打开游客端 → 应跳登录
    await page.goto(BASE + '/login', { waitUntil: 'domcontentloaded', timeout: 30000 })
    await page.waitForSelector('input[placeholder="手机号"]', { timeout: 15000 })
    log('登录页渲染', true)

    await page.fill('input[placeholder="手机号"]', '13967127994')
    await page.fill('input[placeholder*="验证码"]', '123456')
    await page.click('button[type=submit]')

    // 2. 社区页
    try {
      await page.waitForSelector('.feed .post', { timeout: 30000 })
      log('社区页加载（帖子流）', true)
      await page.screenshot({ path: path.join(OUT, '01-community.png'), fullPage: true })
    } catch (e) {
      log('社区页加载（帖子流）', false, e.message)
      await page.screenshot({ path: path.join(OUT, '01-community-error.png'), fullPage: true })
    }

    // 3. 帖子详情
    try {
      await page.click('.feed .post >> nth=0')
      await page.waitForSelector('.cd__title', { timeout: 15000 })
      log('帖子详情页加载', true)
      await page.screenshot({ path: path.join(OUT, '02-community-detail.png'), fullPage: true })
    } catch (e) {
      log('帖子详情页加载', false, e.message)
    }

    // 4. 联系人页
    try {
      await page.goBack({ waitUntil: 'domcontentloaded' })
      await page.waitForSelector('.feed .post', { timeout: 15000 })
      await page.click('.tab-bar a[href="/contacts"]')
      await page.waitForSelector('.friend-item', { timeout: 15000 })
      log('联系人页加载（好友列表）', true)
      await page.screenshot({ path: path.join(OUT, '03-contacts.png'), fullPage: true })
    } catch (e) {
      log('联系人页加载（好友列表）', false, e.message)
      await page.screenshot({ path: path.join(OUT, '03-contacts-error.png'), fullPage: true })
    }

    // 5. 聊天页
    try {
      await page.click('.friend-item >> nth=0')
      await page.waitForSelector('.chat__list', { timeout: 15000 })
      log('聊天页加载', true)
      await page.screenshot({ path: path.join(OUT, '04-chat.png'), fullPage: true })
    } catch (e) {
      log('聊天页加载', false, e.message)
    }

    // 6. 应用页
    try {
      await page.goBack({ waitUntil: 'domcontentloaded' })
      await page.waitForSelector('.friend-item', { timeout: 15000 })
      await page.click('.tab-bar a[href="/apps"]')
      await page.waitForSelector('.apps__grid .apps__cell', { timeout: 15000 })
      log('应用页加载（图标网格）', true)
      await page.screenshot({ path: path.join(OUT, '05-apps.png'), fullPage: true })
    } catch (e) {
      log('应用页加载（图标网格）', false, e.message)
      await page.screenshot({ path: path.join(OUT, '05-apps-error.png'), fullPage: true })
    }

    // 7. 发布弹层
    try {
      await page.click('.tab-bar a[href="/"]')
      await page.waitForSelector('.feed .post', { timeout: 15000 })
      await page.click('.fab')
      await page.waitForSelector('.composer', { timeout: 10000 })
      log('社区发布弹层打开', true)
      await page.screenshot({ path: path.join(OUT, '06-composer.png'), fullPage: true })
    } catch (e) {
      log('社区发布弹层打开', false, e.message)
    }
  } catch (e) {
    console.error('FATAL', e)
  } finally {
    await browser.close()
  }

  const failed = results.filter((r) => !r.ok).length
  console.log(`\n==== ${results.length - failed}/${results.length} PASSED (screenshots in ${OUT}) ====`)
  process.exit(failed ? 1 : 0)
})()