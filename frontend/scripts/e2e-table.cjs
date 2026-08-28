/** 验证：后台数据表格化（一屏多行）+ 行点击弹详情 */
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

  const checks = [
    { idx: 1, name: '内容审核' },
    { idx: 2, name: '用户管理' },
    { idx: 3, name: '交易管理' },
    { idx: 4, name: '项目管理' },
    { idx: 5, name: '财务结算' },
    { idx: 6, name: '合同与授权' },
    { idx: 7, name: '存证与日志' },
  ]
  for (const c of checks) {
    await pc.evaluate(() => { document.querySelector('.sys-app__desk')?.click() })
    await pc.waitForTimeout(600)
    await pc.evaluate((i) => { document.querySelectorAll('.sys-icon')[i].click() }, c.idx)
    await pc.waitForTimeout(1300)
    const info = await pc.evaluate(() => {
      const tables = document.querySelectorAll('.data-table')
      const rows = tables.length ? tables[0].querySelectorAll('tbody tr').length : 0
      const headers = tables.length ? [...tables[0].querySelectorAll('th')].map((t) => t.textContent.trim()).join('|') : ''
      return { tableCount: tables.length, rows, headers }
    })
    console.log(c.name, JSON.stringify(info))
  }

  // 行点击 → 详情弹窗
  await pc.evaluate(() => { document.querySelector('.sys-app__desk')?.click() })
  await pc.waitForTimeout(600)
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[2].click() }) // 用户管理
  await pc.waitForTimeout(1300)
  await pc.click('.data-table tbody tr')
  await pc.waitForTimeout(1000)
  const modal = await pc.evaluate(() => ({ hasModal: !!document.querySelector('.modal'), title: document.querySelector('.modal__title')?.textContent }))
  console.log('行点击弹窗:', JSON.stringify(modal))

  // 景区工作台订单表格
  const tS = await login('13800000003')
  await pc.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
  await pc.evaluate((t) => localStorage.setItem('yy_access_token', t), tS)
  await pc.goto(BASE + '/console/scenic', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1300)
  await pc.evaluate(() => { const b = [...document.querySelectorAll('.ws-bar__item')].find((x) => x.textContent.includes('订单')); b?.click() })
  await pc.waitForTimeout(1300)
  const scenic = await pc.evaluate(() => {
    const t = document.querySelector('.data-table')
    return { hasTable: !!t, rows: t ? t.querySelectorAll('tbody tr').length : 0, headers: t ? [...t.querySelectorAll('th')].map((h) => h.textContent.trim()).join('|') : '' }
  })
  console.log('景区订单表格:', JSON.stringify(scenic))

  await browser.close()
  console.log('TABLE E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
