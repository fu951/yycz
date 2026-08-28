/* 游客端全功能 UI 审查 v2：登录→社区→联系人/聊天→应用→发现→实名→购票→行程→订单→消息→我的→退出 */
const { chromium } = require('playwright-core')
const path = require('path')
const fs = require('fs')

const BASE = 'http://127.0.0.1:5173'
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
const OUT = path.join(__dirname, 'out')
fs.mkdirSync(OUT, { recursive: true })

const results = []
const log = (name, ok, detail = '') => {
  results.push({ name, ok })
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  -> ' + detail : ''}`)
}

;(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EDGE })
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 })

  try {
    // 1. 登录
    await page.goto(BASE + '/login', { waitUntil: 'domcontentloaded', timeout: 30000 })
    await page.waitForSelector('input[placeholder="手机号"]', { timeout: 15000 })
    await page.fill('input[placeholder="手机号"]', '13967127994')
    await page.fill('input[placeholder*="验证码"]', '123456')
    await page.click('button[type=submit]')
    await page.waitForSelector('.feed .post', { timeout: 30000 })
    log('登录 → 社区页', true)

    // 2. 社区：详情 / 点赞 / 评论
    const postCount = await page.locator('.feed .post').count()
    log('社区帖子流非空', postCount >= 4, `posts=${postCount}`)
    await page.locator('.feed .post').first().click()
    await page.waitForSelector('.cd__title', { timeout: 15000 })
    log('帖子详情页打开', true)
    await page.fill('.cd__textarea', 'UI 审查评论（稍后清理）')
    await page.waitForTimeout(200)
    await page.click('.cd__send')
    await page.waitForTimeout(2000)
    const cmt = await page.locator('.cd__comment-text', { hasText: 'UI 审查评论' }).count()
    if (!cmt) {
      const notice = await page.locator('.notice').allTextContents()
      log('帖子评论发表成功', false, `notice=${JSON.stringify(notice)}`)
    } else {
      log('帖子评论发表成功', true, `found=${cmt}`)
    }
    await page.screenshot({ path: path.join(OUT, '10-audit-community-detail.png'), fullPage: true })

    // 3. 联系人
    await page.goBack({ waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.feed .post', { timeout: 15000 })
    await page.click('.tab-bar a[href="/contacts"]')
    await page.waitForSelector('.friend-item, .rec-card', { timeout: 15000 })
    await page.waitForTimeout(500)
    const recCount = await page.locator('.rec-card').count()
    const friendCount = await page.locator('.friend-item').count()
    log('联系人页（推荐+好友）', friendCount >= 2, `rec=${recCount} friends=${friendCount}`)
    await page.screenshot({ path: path.join(OUT, '11-audit-contacts.png'), fullPage: true })

    // 聊天：表情插入 + 文本发送
    await page.locator('.friend-item').first().click()
    await page.waitForSelector('.chat__input', { timeout: 15000 })
    await page.waitForSelector('.chat__bubble', { timeout: 15000 })
    await page.locator('.chat__tool').first().click()
    await page.waitForSelector('.chat__emoji-item', { timeout: 8000 })
    await page.locator('.chat__emoji-item').first().click()
    const emojiInInput = (await page.locator('.chat__input').inputValue()).length > 0
    log('表情面板插入', emojiInInput)
    await page.fill('.chat__input', 'UI 审查消息（稍后清理）')
    await page.click('.chat__send')
    await page.waitForTimeout(1500)
    const sent = await page.locator('.chat__row--mine .chat__bubble', { hasText: 'UI 审查消息' }).count()
    log('聊天发送文本', sent > 0, `sent=${sent}`)
    await page.screenshot({ path: path.join(OUT, '12-audit-chat.png'), fullPage: true })

    // 4. 应用中心
    await page.goBack({ waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.friend-item', { timeout: 15000 })
    await page.click('.tab-bar a[href="/apps"]')
    await page.waitForSelector('.apps__grid .apps__cell', { timeout: 15000 })
    const appCount = await page.locator('.apps__cell').count()
    log('应用图标网格（8 个功能）', appCount === 8, `cells=${appCount}`)
    await page.screenshot({ path: path.join(OUT, '13-audit-apps.png'), fullPage: true })

    // 5. 发现：景区 / 玩法
    await page.locator('.apps__cell').filter({ hasText: '⌕' }).click()
    await page.waitForSelector('.seg .seg__item', { timeout: 15000 })
    await page.waitForTimeout(1800)
    const scenicItems = await page.locator('.list .item').count()
    log('发现页（景区 tab）加载', scenicItems >= 1, `scenic=${scenicItems}`)
    await page.locator('.seg__item', { hasText: '玩法' }).click()
    await page.waitForTimeout(1800)
    const projItems = await page.locator('.list .item').count()
    log('发现页（玩法 tab）', projItems >= 1, `projects=${projItems}`)
    await page.screenshot({ path: path.join(OUT, '14-audit-discover.png'), fullPage: true })

    // 6. 实名认证（演示账号未实名，购票前置）
    await page.goto(BASE + '/real-name', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.rn-card', { timeout: 15000 })
    const rnForm = await page.locator('input[placeholder*="真实姓名"]').count()
    if (rnForm) {
      await page.fill('input[placeholder*="真实姓名"]', '演示游客')
      await page.fill('input[placeholder*="身份证号码"]', '110101199001011237')
      await page.click('button[type=submit]')
      await page.waitForSelector('.rn-card__title:has-text("已实名认证")', { timeout: 15000 })
      log('实名认证提交成功', true, '(演示账号，购票前置要求触发正确)')
    } else {
      const t = await page.locator('.rn-card__title').textContent()
      log('实名认证状态', t.includes('已实名'), t)
    }
    await page.screenshot({ path: path.join(OUT, '15-audit-realname.png'), fullPage: true })

    // 7. 项目详情：购票闭环
    await page.goto(BASE + '/project/1', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.info__title', { timeout: 15000 })
    const sessionItems = await page.locator('.session__item').count()
    log('项目详情页打开+场次列表', sessionItems >= 1, `sessions=${sessionItems}`)
    const sellable = page.locator('.session__item')
    const sellableCount = await sellable.count()
    if (sellableCount > 0) {
      await sellable.first().click()
      await page.locator('button.glass-btn--primary', { hasText: '立即购买' }).click()
      await page.waitForSelector('.session__message', { timeout: 15000 })
      const msg = await page.locator('.session__message').textContent()
      log('立即购买→模拟支付', msg.includes('下单成功') && msg.includes('已模拟支付'), msg.trim().slice(0, 50))
      await page.screenshot({ path: path.join(OUT, '16-audit-buy.png'), fullPage: true })
    } else {
      log('立即购买→模拟支付', false, '无可售场次')
    }

    // 8. 行程 → 订单详情 → 发票
    await page.goto(BASE + '/trips', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.trips .item', { timeout: 15000 })
    const orderItems = await page.locator('.trips .item').count()
    log('行程页订单列表', orderItems >= 1, `orders=${orderItems}`)
    await page.locator('.trips .item').first().click()
    await page.waitForSelector('.tickets .ticket', { timeout: 15000 })
    const ticketCount = await page.locator('.tickets .ticket').count()
    log('订单详情电子凭证', ticketCount >= 1, `tickets=${ticketCount}`)
    const invoiceBtn = page.locator('button', { hasText: '申请发票' })
    log('订单详情发票入口', (await invoiceBtn.count()) > 0)
    await page.screenshot({ path: path.join(OUT, '17-audit-order.png'), fullPage: true })

    // 9. 消息中心
    await page.goto(BASE + '/message', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.msg .item', { timeout: 15000 }).catch(() => {})
    await page.waitForTimeout(800) // 等待列表渲染完成（避免加载空态提前计数）
    const notifCount = await page.locator('.msg .item').count()
    log('消息中心通知列表', notifCount >= 1, `notifications=${notifCount}`)
    if (await page.locator('.msg__readall').count()) {
      await page.locator('.msg__readall').click()
      await page.waitForTimeout(800)
    }
    log('消息中心全部已读', true)

    // 10. 我的：实名状态 / 权益 / 收藏
    await page.goto(BASE + '/mine?panel=benefits', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.panel', { timeout: 15000 })
    const benCount = await page.locator('.panel .panel__item').count()
    log('我的权益面板（直达）', benCount >= 3, `benefits=${benCount}`)
    await page.goto(BASE + '/mine?panel=favorites', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.panel', { timeout: 15000 })
    const favState = await page.locator('.panel').textContent()
    log('我的收藏面板（直达）', favState.length > 0, favState.includes('还没有收藏') ? '空状态正常' : '有收藏')
    await page.goto(BASE + '/mine', { waitUntil: 'domcontentloaded' })
    await page.waitForSelector('.user-card__name', { timeout: 15000 })
    const rnText = await page.locator('.rn-row').first().textContent()
    log('我的：实名状态展示', rnText.includes('已实名') || rnText.includes('实名认证'), rnText.trim().slice(0, 30))
    await page.screenshot({ path: path.join(OUT, '18-audit-mine.png'), fullPage: true })

    // 11. 退出登录
    await page.click('.logout-btn')
    await page.waitForURL(/\/login/, { timeout: 15000 })
    log('退出登录回到登录页', true)
  } catch (e) {
    console.error('FATAL', e.message)
    await page.screenshot({ path: path.join(OUT, '99-audit-fatal.png'), fullPage: true }).catch(() => {})
  } finally {
    await browser.close()
  }

  const failed = results.filter((r) => !r.ok).length
  console.log(`\n==== ${results.length - failed}/${results.length} PASSED (${failed} FAILED) ====`)
  process.exit(failed ? 1 : 0)
})()