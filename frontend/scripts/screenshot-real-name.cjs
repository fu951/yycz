/** 实名认证 UI 截图：我的页入口(未实名) → 实名表单 → 已实名状态 → 我的页入口(已实名) */
const { chromium } = require('playwright-core')
const fs = require('node:fs')
const path = require('node:path')

const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'
const OUT_DIR = path.join(__dirname, '..', 'screenshots')
const phone = '139' + String(Date.now()).slice(-9)

;(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true })
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } })

  // 注册登录
  await page.goto(BASE + '/login', { waitUntil: 'networkidle' })
  await page.fill('.login-card__form input[type=tel]', phone)
  await page.fill('.login-card__form input[type=text]', '123456')
  await page.click('.seg__item:nth-child(2)')
  await page.click('.login-card__form button[type=submit]')
  await page.waitForURL(BASE + '/', { timeout: 15000 })
  await page.waitForTimeout(1200)

  // 1. 我的页（未实名入口）
  await page.goto(BASE + '/mine', { waitUntil: 'networkidle' })
  await page.waitForTimeout(1200)
  await page.screenshot({ path: path.join(OUT_DIR, 'rn-01-mine-unverified.jpg'), type: 'jpeg', quality: 78 })

  // 2. 实名表单
  await page.goto(BASE + '/real-name', { waitUntil: 'networkidle' })
  await page.waitForTimeout(1000)
  await page.screenshot({ path: path.join(OUT_DIR, 'rn-02-real-name-form.jpg'), type: 'jpeg', quality: 78 })

  // 3. 提交合法实名
  await page.fill('.rn-form input[type=text]', '张三')
  await page.fill('.rn-form input[maxlength="18"]', '110101199001011237')
  await page.click('.rn-form button[type=submit]')
  await page.waitForTimeout(3000)
  await page.screenshot({ path: path.join(OUT_DIR, 'rn-03-verified.jpg'), type: 'jpeg', quality: 78 })

  // 4. 我的页（已实名入口）
  await page.goto(BASE + '/mine', { waitUntil: 'networkidle' })
  await page.waitForTimeout(1200)
  await page.screenshot({ path: path.join(OUT_DIR, 'rn-04-mine-verified.jpg'), type: 'jpeg', quality: 78 })

  await browser.close()
  console.log('REALNAME SCREENSHOTS DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })