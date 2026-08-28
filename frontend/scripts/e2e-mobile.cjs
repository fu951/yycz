/** 移动端 E2E：游客登录 → 首页 → 发布想法 → 项目下单支付 → 凭证 → 消息 → 我的 */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'
const phone = '139' + String(Date.now()).slice(-9)

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } })

  // 1. 登录（注册新游客）
  await page.goto(BASE + '/login', { waitUntil: 'networkidle' })
  await page.fill('.login-card__form input[type=tel]', phone)
  await page.fill('.login-card__form input[type=text]', '123456')
  await page.click('.seg__item:nth-child(2)') // 注册
  await page.click('.login-card__form button[type=submit]')
  await page.waitForURL(BASE + '/', { timeout: 15000 })
  console.log('1. 注册登录 -> 首页 OK')

  // 2. 首页内容
  await page.waitForTimeout(1500)
  const home = await page.evaluate(() => ({
    banner: !!document.querySelector('.home-banner'),
    area: !!document.querySelector('.area-card'),
    creation: !!document.querySelector('.creation-card'),
  }))
  console.log('2. 首页 banner/景区/共创:', JSON.stringify(home))

  // 3. 发布想法
  await page.click('.tab-bar__item:nth-child(2)') // 共创
  await page.waitForTimeout(800)
  await page.click('button:has-text("发布「我想玩」")')
  await page.fill('.form input[placeholder*="标题"]', 'E2E检测·想玩古镇夜游寻宝')
  await page.fill('.form textarea', '希望组队体验古镇夜游寻宝，适合朋友4人')
  await page.click('.form button:has-text("确认发布")')
  await page.waitForTimeout(1200)
  const created = await page.evaluate(() => document.body.innerText.includes('E2E检测·想玩古镇夜游寻宝'))
  console.log('3. 发布想法:', created)

  // 4. 项目详情 → 下单支付
  await page.click('.tab-bar__item:nth-child(1)') // 首页
  await page.waitForTimeout(900)
  const projLink = await page.evaluate(() => {
    const links = [...document.querySelectorAll('a[href^="/project/"]')]
    return links.length ? links[0].href : ''
  })
  if (projLink) {
    await page.goto(projLink, { waitUntil: 'networkidle' })
    await page.waitForTimeout(1200)
    const session = await page.evaluate(() => {
      const items = [...document.querySelectorAll('.session__item')].filter((s) => s.textContent.includes('剩') && !s.textContent.includes('剩 0'))
      return items.length ? items[0] : null
    })
    if (session) {
      await session.click()
      await page.click('.session__buy button')
      await page.waitForTimeout(2000)
      const paid = await page.evaluate(() => document.body.innerText.includes('下单成功') || document.body.innerText.includes('已模拟支付'))
      console.log('4. 下单支付:', paid)
      // 5. 行程凭证
      await page.click('.tab-bar__item:nth-child(3)') // 行程
      await page.waitForTimeout(1200)
      const order = await page.evaluate(() => !!document.querySelector('.trips .item'))
      console.log('5. 行程订单:', order)
      const orderLink = await page.evaluate(() => document.querySelector('.trips .item')?.getAttribute('data-href') || '')
      await page.click('.trips .item')
      await page.waitForTimeout(1200)
      const ticket = await page.evaluate(() => document.body.innerText.includes('电子凭证') && document.body.innerText.includes('未使用'))
      console.log('5b. 订单详情凭证:', ticket)
    } else {
      console.log('4. 无可售场次（跳过）')
    }
  } else {
    console.log('4. 无项目链接（跳过）')
  }

  // 6. 消息
  await page.goto(BASE + '/message', { waitUntil: 'networkidle' })
  await page.waitForTimeout(900)
  console.log('6. 消息页可访问:', await page.evaluate(() => !!document.querySelector('.msg')))

  // 7. 我的
  await page.goto(BASE + '/mine', { waitUntil: 'networkidle' })
  await page.waitForTimeout(900)
  const mine = await page.evaluate(() => ({
    userCard: !!document.querySelector('.user-card'),
    hasAdminEntry: document.body.innerText.includes('工作台') || document.body.innerText.includes('后台'),
  }))
  console.log('7. 我的:', JSON.stringify(mine))

  await browser.close()
  console.log('E2E MOBILE DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
