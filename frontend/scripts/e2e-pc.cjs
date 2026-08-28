/** PC 端 E2E：景区后台（资源/需求/场次）+ 系统后台（看板/审核/内容配置）操作链路 */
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
async function setToken(pc, token) {
  await pc.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
  await pc.evaluate((t) => localStorage.setItem('yy_access_token', t), token)
}

;(async () => {
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const pc = await browser.newPage({ viewport: { width: 1366, height: 820 } })
  pc.on('pageerror', (e) => console.log('PAGEERROR:', e.message.slice(0, 160)))

  // ============ 景区后台 ============
  const tS = await login('13800000003')
  await setToken(pc, tS)
  await pc.goto(BASE + '/console/scenic', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1200)
  const scenic = await pc.evaluate(() => {
    const icons = [...document.querySelectorAll('.ws-bar__label')].map((e) => e.textContent.trim())
    return { hasBar: !!document.querySelector('.ws-bar'), icons, hasDashboard: document.body.innerText.includes('经营数据') }
  })
  console.log('景区后台:', JSON.stringify(scenic))

  // 资源 tab：发布一条资源
  await pc.evaluate(() => { const b = [...document.querySelectorAll('.ws-bar__item')].find((x) => x.textContent.includes('资源')); b?.click() })
  await pc.waitForTimeout(900)
  await pc.evaluate(() => { document.querySelector('.ws-card__head button')?.click() }) // + 发布
  await pc.waitForTimeout(500)
  await pc.fill('.form input[placeholder="资源名称"]', 'E2E检测·古桥夜景观赏点')
  await pc.click('.form button:has-text("发布资源")')
  await pc.waitForTimeout(1000)
  const resAdded = await pc.evaluate(() => document.body.innerText.includes('E2E检测·古桥夜景观赏点'))
  console.log('景区发布资源:', resAdded)

  // 需求 tab
  await pc.evaluate(() => { const b = [...document.querySelectorAll('.ws-bar__item')].find((x) => x.textContent.includes('需求')); b?.click() })
  await pc.waitForTimeout(900)
  const demands = await pc.evaluate(() => document.querySelectorAll('.ws-item').length)
  console.log('景区需求列表条数:', demands)

  // ============ 系统后台 ============
  const tP = await login('13800000001')
  await setToken(pc, tP)
  await pc.goto(BASE + '/system', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1000)
  const desk = await pc.evaluate(() => ({ icons: document.querySelectorAll('.sys-icon').length, taskbar: !!document.querySelector('.sys-taskbar') }))
  console.log('系统桌面:', JSON.stringify(desk))

  // 数据看板
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[0].click() })
  await pc.waitForTimeout(1400)
  const dashboard = await pc.evaluate(() => ({
    kpis: document.querySelectorAll('.kpi').length,
    bars: document.querySelectorAll('.bar-row').length,
  }))
  console.log('看板 KPI/条形图:', JSON.stringify(dashboard))

  // 内容审核（有数据或空状态）
  await pc.evaluate(() => { document.querySelector('.sys-app__desk')?.click() })
  await pc.waitForTimeout(700)
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[1].click() })
  await pc.waitForTimeout(1200)
  const audit = await pc.evaluate(() => document.body.innerText.includes('审核中心'))
  console.log('审核中心可访问:', audit)

  // 用户管理（应有用户）
  await pc.evaluate(() => { document.querySelector('.sys-app__desk')?.click() })
  await pc.waitForTimeout(700)
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[2].click() })
  await pc.waitForTimeout(1400)
  const userCount = await pc.evaluate(() => document.querySelectorAll('.ws-item').length)
  console.log('用户管理条数:', userCount)

  // 内容管理：配置 Banner
  await pc.evaluate(() => { document.querySelector('.sys-app__desk')?.click() })
  await pc.waitForTimeout(700)
  await pc.evaluate(() => { const b = [...document.querySelectorAll('.sys-icon')].find((x) => x.textContent.includes('内容管理')); b?.click() })
  await pc.waitForTimeout(1200)
  const contentLoaded = await pc.evaluate(() => !!document.querySelector('.banner-preview'))
  console.log('内容管理 Banner 预览加载:', contentLoaded)
  if (contentLoaded) {
    await pc.fill('.form input[placeholder="主标题"]', 'E2E 检测 Banner 标题')
    await pc.click('.form button:has-text("保存配置")')
    await pc.waitForTimeout(900)
    const saved = await pc.evaluate(() => document.body.innerText.includes('已更新'))
    console.log('Banner 保存:', saved)
  }

  await browser.close()
  console.log('PC E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
