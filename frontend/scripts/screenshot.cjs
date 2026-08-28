/**
 * UI 截图验证脚本：驱动本地 Chromium 截取核心页面，用于玻璃拟态 UI 审查。
 * 用法: node scripts/screenshot.cjs [页面...]
 * 页面: home / discover / creation / project / login / mine
 */
const { chromium } = require('playwright-core')
const fs = require('node:fs')
const path = require('node:path')

const EXE = process.env.CHROMIUM_EXE ||
  'C:\\Users\\叶水金\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe'

const BASE = 'http://127.0.0.1:5173'
const OUT_DIR = path.join(__dirname, '..', 'screenshots')

const PAGES = {
  home: { url: '/', name: '01-home' },
  discover: { url: '/discover', name: '02-discover' },
  creation: { url: '/creation/1', name: '03-creation-detail' },
  project: { url: '/project/1', name: '04-project-detail' },
  login: { url: '/login', name: '05-login' },
  mine: { url: '/mine', name: '06-mine' },
}

;(async () => {
  fs.mkdirSync(OUT_DIR, { recursive: true })
  const browser = await chromium.launch({ executablePath: EXE, headless: true })
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } })

  const targets = process.argv.slice(2)
  const keys = targets.length ? targets.filter((t) => PAGES[t]) : Object.keys(PAGES)

  for (const key of keys) {
    const p = PAGES[key]
    try {
      await page.goto(BASE + p.url, { waitUntil: 'networkidle', timeout: 20000 })
      await page.waitForTimeout(800)
      const file = path.join(OUT_DIR, p.name + '.jpg')
      await page.screenshot({ path: file, type: 'jpeg', quality: 78 })
      console.log('OK', p.url, '->', file)
    } catch (e) {
      console.log('FAIL', p.url, e.message.slice(0, 120))
    }
  }
  await browser.close()
})()
