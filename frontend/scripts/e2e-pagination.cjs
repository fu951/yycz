/** 验证：表格分页（每页 10 条、翻页、总数正确、行点击弹窗） */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'

async function login(phone) {
  const r = await fetch(`${BASE}/api/v1/auth/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone, code: '123456' }),
  })
  return (await r.json()).data.access_token
}

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const pc = await browser.newPage({ viewport: { width: 1366, height: 900 } })
  pc.on('pageerror', (e) => console.log('PAGEERROR:', e.message.slice(0, 160)))

  const tP = await login('13800000001')
  await pc.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
  await pc.evaluate((t) => localStorage.setItem('yy_access_token', t), tP)
  await pc.goto(BASE + '/system', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1000)

  // 用户管理：分页验证
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[2].click() })
  await pc.waitForTimeout(1400)
  const page1 = await pc.evaluate(() => {
    const rows = document.querySelectorAll('.data-table tbody tr').length
    const info = document.querySelector('.pagination__info')?.textContent
    const page = document.querySelector('.pagination__page')?.textContent
    return { rows, info, page }
  })
  console.log('用户第1页:', JSON.stringify(page1))

  // 下一页
  await pc.click('.pagination__ctrl button:has-text("下一页")')
  await pc.waitForTimeout(800)
  const page2 = await pc.evaluate(() => ({
    rows: document.querySelectorAll('.data-table tbody tr').length,
    page: document.querySelector('.pagination__page')?.textContent,
    firstUser: document.querySelector('.data-table tbody tr td:nth-child(2)')?.textContent.trim().slice(0, 30),
  }))
  console.log('用户第2页:', JSON.stringify(page2))

  // 行点击弹窗
  await pc.click('.data-table tbody tr')
  await pc.waitForTimeout(1000)
  console.log('行点击弹窗:', await pc.evaluate(() => !!document.querySelector('.modal')))

  // 订单表格分页
  await pc.evaluate(() => { document.querySelector('.modal__close')?.click() })
  await pc.waitForTimeout(400)
  await pc.evaluate(() => { document.querySelector('.sys-app__desk')?.click() })
  await pc.waitForTimeout(600)
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[3].click() })
  await pc.waitForTimeout(1400)
  const orders = await pc.evaluate(() => ({
    rows: document.querySelectorAll('.data-table tbody tr').length,
    info: document.querySelector('.pagination__info')?.textContent,
    page: document.querySelector('.pagination__page')?.textContent,
  }))
  console.log('订单分页:', JSON.stringify(orders))

  await browser.close()
  console.log('PAGINATION E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
