/**
 * 全页面截图验证：登录多角色账号后截取游客端 + 4 个工作台页面。
 * 用法: node scripts/screenshot-all.cjs
 */
const { chromium } = require('playwright-core')
const fs = require('node:fs')
const path = require('node:path')

const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'
const OUT_DIR = path.join(__dirname, '..', 'screenshots')

async function loginToken(phone) {
  const res = await fetch(`${BASE}/api/v1/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone, code: '123456' }),
  })
  const body = await res.json()
  return body.data.access_token
}

;(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true })
  const token1 = await loginToken('13800000001') // scenic + platform
  const token2 = await loginToken('13800000002') // creator + operator
  const token4 = await loginToken('13967127994') // tourist
  console.log('tokens ok')

  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const mobile = await browser.newPage({ viewport: { width: 390, height: 780 } })
  const desktop = await browser.newPage({ viewport: { width: 1280, height: 820 } })
  const page = mobile

  const shots = [
    { url: '/', token: token4, name: '10-home-logged' },
    { url: '/scenic/1', token: token4, name: '11-scenic-detail' },
    { url: '/project/1', token: token4, name: '12-project-detail' },
    { url: '/creation/1', token: token4, name: '13-creation-detail' },
    { url: '/message', token: token4, name: '14-message' },
    { url: '/order/1', token: token4, name: '15-order-detail' },
    { url: '/mine', token: token4, name: '16-mine' },
    { url: '/console', token: token1, name: '30-console-home', pc: true },
    { url: '/console/scenic', token: token1, name: '17-scenic-ws', pc: true },
    { url: '/system', token: token1, name: '18-admin-ws', pc: true },
    { url: '/console/creator', token: token2, name: '19-creator-ws', pc: true },
    { url: '/console/operator', token: token2, name: '20-operator-ws', pc: true },
    { url: '/trips', token: token4, name: '21-trips' },
  ]

  for (const s of shots) {
    try {
      const active = s.pc ? desktop : mobile
      await active.goto(BASE + '/', { waitUntil: 'domcontentloaded', timeout: 15000 })
      await active.evaluate((t) => localStorage.setItem('yy_access_token', t), s.token)
      await active.goto(BASE + s.url, { waitUntil: 'networkidle', timeout: 20000 })
      await active.waitForTimeout(1200)
      const file = path.join(OUT_DIR, s.name + '.jpg')
      await active.screenshot({ path: file, type: 'jpeg', quality: 80 })
      console.log('OK', s.url, '->', file)
    } catch (e) {
      console.log('FAIL', s.url, e.message.slice(0, 140))
    }
  }
  await browser.close()
})().catch((e) => { console.error('FATAL', e); process.exit(1) })
