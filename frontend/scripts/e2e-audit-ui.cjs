/** 验证：系统后台审核弹层完整显示（中文标签/图片/方案/评价）+ 详情中文化 */
const { chromium } = require('playwright-core')
const EXE = 'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'
const BASE = 'http://127.0.0.1:5173'

;(async () => {
  const r = await fetch(`${BASE}/api/v1/auth/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone: '13800000001', code: '123456' }),
  })
  const token = (await r.json()).data.access_token
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const pc = await browser.newPage({ viewport: { width: 1366, height: 820 } })
  pc.on('pageerror', (e) => console.log('PAGEERROR:', e.message.slice(0, 200)))
  await pc.goto(BASE + '/', { waitUntil: 'domcontentloaded' })
  await pc.evaluate((t) => localStorage.setItem('yy_access_token', t), token)
  await pc.goto(BASE + '/system', { waitUntil: 'networkidle' })
  await pc.waitForTimeout(1000)

  // 内容审核
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[1].click() })
  await pc.waitForTimeout(1400)
  const auditCount = await pc.evaluate(() => document.querySelectorAll('.ws-item').length)
  console.log('待审核条目:', auditCount)

  // 点击第一个审核项 → 弹层
  if (auditCount) {
    await pc.click('.ws-item')
    await pc.waitForTimeout(1400)
    const info = await pc.evaluate(() => {
      const modal = document.querySelector('.modal')
      const text = modal ? modal.innerText : ''
      return {
        hasModal: !!modal,
        hasChineseLabel: text.includes('审核') || text.includes('创意') || text.includes('评价'),
        hasEnglish: /(scenic|creation|review|platform|tourist|creator|operator)\b/.test(text),
        hasImgPreview: !!document.querySelector('.d-img, .d-attach__item img'),
        sample: text.replace(/\s+/g, ' ').slice(0, 220),
      }
    })
    console.log('审核弹层:', JSON.stringify(info, null, 1))
  }

  // 用户管理详情：角色中文化
  await pc.evaluate(() => { document.querySelector('.modal__close')?.click() })
  await pc.waitForTimeout(400)
  await pc.evaluate(() => { document.querySelector('.sys-app__desk')?.click() })
  await pc.waitForTimeout(700)
  await pc.evaluate(() => { document.querySelectorAll('.sys-icon')[2].click() })
  await pc.waitForTimeout(1400)
  await pc.click('.ws-item')
  await pc.waitForTimeout(1000)
  const userDetail = await pc.evaluate(() => {
    const text = document.querySelector('.modal')?.innerText || ''
    return { hasRoleLabel: text.includes('游客') || text.includes('平台'), hasEnglishRole: /(tourist|platform|scenic)\b/.test(text) }
  })
  console.log('用户详情中文化:', JSON.stringify(userDetail))

  await browser.close()
  console.log('AUDIT UI E2E DONE')
})().catch((e) => { console.error('FATAL', e.message); process.exit(1) })
