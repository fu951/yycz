/** 实名认证 E2E：我的页入口 → 购票前置拦截 → 表单校验 → 提交成功 → 已实名状态 → 正常购票 */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'
const phone = '139' + String(Date.now()).slice(-9)

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } })

  // 1. 注册登录新游客
  await page.goto(BASE + '/login', { waitUntil: 'networkidle' })
  await page.fill('.login-card__form input[type=tel]', phone)
  await page.fill('.login-card__form input[type=text]', '123456')
  await page.click('.seg__item:nth-child(2)') // 注册
  await page.click('.login-card__form button[type=submit]')
  await page.waitForURL(BASE + '/', { timeout: 15000 })
  await page.waitForTimeout(1500)

  // 2. 我的页 → 实名入口（未实名态）
  await page.goto(BASE + '/mine', { waitUntil: 'networkidle' })
  await page.waitForTimeout(1200)
  const entry = await page.evaluate(() => {
    const row = document.querySelector('.rn-row')
    return row ? row.innerText : '(未找到实名入口)'
  })
  console.log('2. 我的-实名入口(未实名):', JSON.stringify(entry))

  // 3. 项目详情：未实名显示"去实名认证"提示，点击购买被引导至实名页
  let rnTipsGated = false
  let buyRedirected = false
  await page.goto(BASE + '/discover', { waitUntil: 'networkidle' })
  await page.waitForTimeout(1200)
  await page.click('.seg__item:nth-child(3)') // 玩法 tab
  await page.waitForTimeout(1200)
  const projLink = await page.evaluate(() => {
    const links = [...document.querySelectorAll('a[href^="/project/"]')]
    return links.length ? links[0].href : ''
  })
  console.log('3. 发现页项目链接:', projLink || '(无)')
  if (projLink) {
    await page.goto(projLink, { waitUntil: 'networkidle' })
    await page.waitForTimeout(1500)
    rnTipsGated = await page.evaluate(() => !!document.querySelector('.session__rn-tips'))
    const hasSession = await page.evaluate(() => {
      const items = [...document.querySelectorAll('.session__item')].filter((s) => s.textContent.includes('剩') && !s.textContent.includes('剩 0'))
      return items.length > 0
    })
    if (hasSession) {
      await page.click('.session__buy button:has-text("立即购买")')
      try {
        await page.waitForURL('**/real-name', { timeout: 8000 })
        buyRedirected = true
      } catch { /* 未跳转 */ }
    }
  }
  console.log('3. 未实名购票拦截(提示/跳转实名页):', rnTipsGated, '/', buyRedirected)

  // 4. 实名表单：非法身份证号前端校验拦截
  if (!page.url().includes('/real-name')) {
    await page.goto(BASE + '/real-name', { waitUntil: 'networkidle' })
  }
  await page.waitForTimeout(1000)
  const formVisible = await page.evaluate(() => !!document.querySelector('.rn-form input'))
  await page.fill('.rn-form input[type=text]', '张三')
  await page.fill('.rn-form input[maxlength="18"]', '110101199001011234')
  await page.waitForTimeout(400)
  const badErr = await page.evaluate(() => document.querySelector('.rn-form__error')?.textContent || '(无提示)')
  console.log('4. 实名表单可见/非法身份证提示:', formVisible, '/', JSON.stringify(badErr))

  // 5. 合法身份证提交 → 已实名
  await page.fill('.rn-form input[maxlength="18"]', '110101199001011237')
  await page.click('.rn-form button[type=submit]')
  await page.waitForTimeout(3000)
  const verified = await page.evaluate(() => ({
    title: document.querySelector('.rn-card__title')?.textContent || '',
    masked: document.querySelector('.rn-info__row:last-child span:last-child')?.textContent || '',
  }))
  console.log('5. 提交后状态:', JSON.stringify(verified))

  // 6. 我的页 → 已实名入口（显示实名姓名与脱敏证件号）
  await page.goto(BASE + '/mine', { waitUntil: 'networkidle' })
  await page.waitForTimeout(1200)
  const entry2 = await page.evaluate(() => document.querySelector('.rn-row')?.innerText || '(未找到)')
  console.log('6. 我的-实名入口(已实名):', JSON.stringify(entry2))

  // 7. 项目详情：已实名提示消失，可直接购票
  if (projLink) {
    await page.goto(projLink, { waitUntil: 'networkidle' })
    await page.waitForTimeout(1500)
    const tipsGone = await page.evaluate(() => !document.querySelector('.session__rn-tips'))
    const hasSession = await page.evaluate(() => {
      const items = [...document.querySelectorAll('.session__item')].filter((s) => s.textContent.includes('剩') && !s.textContent.includes('剩 0'))
      return items.length > 0
    })
    if (hasSession) {
      await page.click('.session__buy button:has-text("立即购买")')
      await page.waitForTimeout(2500)
      const paid = await page.evaluate(() => document.body.innerText.includes('下单成功') || document.body.innerText.includes('已模拟支付'))
      console.log('7. 已实名可购票(提示消失/下单成功):', tipsGone, '/', paid)
    } else {
      console.log('7. 无可售场次（跳过购票）')
    }
  }

  await browser.close()
  console.log('E2E REALNAME DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })