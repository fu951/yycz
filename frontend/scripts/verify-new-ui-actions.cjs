/* 游客端新版交互验证 v2：点赞 / 发帖 / 加好友 / 发消息（产生测试数据，跑完需清理） */
const { chromium } = require('playwright-core')
const path = require('path')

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
    await page.goto(BASE + '/login', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('input[placeholder="手机号"]', { timeout: 15000 })
    await page.fill('input[placeholder="手机号"]', '13967127994')
    await page.fill('input[placeholder*="验证码"]', '123456')
    await page.click('button[type=submit]')
    await page.waitForSelector('.feed .post', { timeout: 30000 })
    log('登录进入社区', true)

    // 1. 点赞（正确 locator 链式写法）
    try {
      const firstPost = page.locator('.feed .post').first()
      const likeBtn = firstPost.locator('.post__action').first()
      const before = (await likeBtn.textContent()).trim()
      await likeBtn.click()
      await page.waitForTimeout(900)
      const after = (await likeBtn.textContent()).trim()
      log('帖子点赞切换', before !== after, `${before} -> ${after}`)
    } catch (e) {
      log('帖子点赞切换', false, e.message)
    }

    // 2. 发帖
    try {
      await page.click('.fab')
      await page.waitForSelector('.composer', { timeout: 10000 })
      await page.fill('.composer input', 'E2E界面测试帖（自动化验证）')
      await page.fill('.composer textarea', '这是一条由自动化测试发布的帖子，验证完成后会被清理。')
      await page.click('.composer__cats .chip >> text=闲聊')
      await page.click('.composer button[type=submit]')
      await page.waitForSelector('.community .notice', { timeout: 8000 })
      await page.waitForTimeout(1500)
      const visible = await page.locator('.feed .post__title', { hasText: 'E2E界面测试帖' }).count()
      log('发布帖子并出现在社区流', visible > 0, `found=${visible}`)
    } catch (e) {
      log('发布帖子并出现在社区流', false, e.message)
    }

    // 3. 加好友
    try {
      await page.click('.tab-bar a[href="/contacts"]')
      await page.waitForSelector('.search-bar input', { timeout: 15000 })
      await page.fill('.search-bar input', '13917931625')
      await page.click('.search-bar__go')
      await page.waitForSelector('.search-result__item', { timeout: 10000 })
      await page.locator('.search-result__item .glass-btn--primary').first().click()
      await page.waitForTimeout(1200)
      const pending = await page.locator('.search-result__item .glass-badge', { hasText: '等待验证' }).count()
      log('搜索用户并发送好友申请', pending > 0, `pending=${pending}`)
    } catch (e) {
      log('搜索用户并发送好友申请', false, e.message)
    }

    // 4. 发消息（调试：发送前后 dump 气泡数量）
    try {
      await page.locator('.friend-item').first().click()
      await page.waitForSelector('.chat__input', { timeout: 15000 })
      await page.waitForSelector('.chat__bubble', { timeout: 15000 }).catch(() => {})
      const beforeCount = await page.locator('.chat__bubble').count()
      await page.fill('.chat__input', '在吗？E2E 测试消息，稍后会清理。')
      await page.click('.chat__send')
      await page.waitForTimeout(1500)
      const afterCount = await page.locator('.chat__bubble').count()
      const mine = await page.locator('.chat__row--mine .chat__bubble', { hasText: 'E2E 测试消息' }).count()
      log('发送私聊消息并显示气泡', mine > 0, `bubbles ${beforeCount}->${afterCount}, mine=${mine}`)
    } catch (e) {
      log('发送私聊消息并显示气泡', false, e.message)
    }

    // 5. 图片消息
    try {
      const tinyPng = Buffer.from(
        'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==',
        'base64',
      )
      const tmpPng = path.join(require('os').tmpdir(), 'yy-e2e-tiny.png')
      require('fs').writeFileSync(tmpPng, tinyPng)
      await page.setInputFiles('.chat__file', tmpPng)
      let imgCount = 0
      for (let i = 0; i < 6; i++) {
        await page.waitForTimeout(1000)
        imgCount = await page.locator('.chat__row--mine .chat__bubble img').count()
        if (imgCount > 0) break
      }
      log('发送图片消息并显示图片气泡', imgCount > 0, `img bubbles=${imgCount}`)
    } catch (e) {
      log('发送图片消息并显示图片气泡', false, e.message)
    }
  } catch (e) {
    console.error('FATAL', e)
  } finally {
    await browser.close()
  }

  const failed = results.filter((r) => !r.ok).length
  console.log(`\n==== ${results.length - failed}/${results.length} PASSED ====`)
  process.exit(failed ? 1 : 0)
})()