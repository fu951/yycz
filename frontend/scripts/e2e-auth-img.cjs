/** 验证：景区认证审核弹层图片预览 */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'

async function api(path, opts = {}) {
  const r = await fetch(BASE + '/api/v1' + path, opts)
  return r.json()
}

;(async () => {
  // 景区管理员提交带图片的认证材料（重新提交 → 待审核）
  const login = async (p) => (await api('/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ phone: p, code: '123456' }) })).data.access_token
  const tS = await login('13800000003')
  const upd = await api('/scenic/auth/submit', {
    method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + tS },
    body: JSON.stringify({ scenic_area_id: 1, business_license_url: 'http://127.0.0.1:5173/uploads/6a3b395c6a8f4b70.jpg', qualification_url: 'http://127.0.0.1:5173/uploads/6a3b395c6a8f4b70.jpg', authorization_file_url: 'http://127.0.0.1:5173/uploads/6a3b395c6a8f4b70.jpg', bank_account: '6222****8888', contract_subject: '云溪古镇景区管理委员会', agent_name: '王主任' }),
  })
  console.log('提交认证(带图):', upd.data.cert_status)

  const tP = await login('13800000001')
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const pc = await browser.newPage({ viewport: { width: 1366, height: 820 } })
  await pc.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
  await pc.evaluate((t) => localStorage.setItem('yy_access_token', t), tP)
  await pc.goto(BASE + '/system', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1000)
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[1].click() })
  await pc.waitForTimeout(1400)

  // 找景区认证审核项并点击
  const clicked = await pc.evaluate(() => {
    const items = [...document.querySelectorAll('.ws-item')]
    const target = items.find((i) => i.textContent.includes('景区认证'))
    if (target) { target.click(); return true }
    return false
  })
  console.log('找到景区认证项:', clicked)
  if (clicked) {
    await pc.waitForTimeout(1400)
    const info = await pc.evaluate(() => {
      const text = document.querySelector('.modal')?.innerText || ''
      const imgs = document.querySelectorAll('.d-attach__item img')
      return {
        hasMaterial: text.includes('认证材料') && text.includes('营业执照'),
        imgCount: imgs.length,
        hasAccount: text.includes('收款账户') && text.includes('6222'),
        hasAgent: text.includes('经办人') && text.includes('王主任'),
      }
    })
    console.log('认证弹层图片/材料:', JSON.stringify(info))
  }
  await browser.close()
  console.log('AUTH IMG E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
