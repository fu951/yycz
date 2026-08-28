<script setup lang="ts">
/**
 * QR Code 组件 — 基于 canvas 纯前端生成，零外部依赖
 * 输入 text → 输出真实二维码
 */
import { ref, watch, onMounted, nextTick } from 'vue'

const props = withDefaults(defineProps<{
  text: string
  size?: number
  fg?: string
  bg?: string
}>(), {
  size: 160,
  fg: '#000000',
  bg: '#ffffff',
})

const canvasRef = ref<HTMLCanvasElement>()

// ── QR Code 生成器（纯 JS，byte mode，版本 1-10，纠错 M）──
const EXP = new Uint8Array(512)
const LOG = new Uint8Array(256)
;(() => {
  let x = 1
  for (let i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x = (x << 1) ^ (x & 0x80 ? 0x11d : 0) }
  for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255]
})()

function gfMul(a: number, b: number) { return a && b ? EXP[LOG[a] + LOG[b]] : 0 }

function rsPoly(nsym: number) {
  let g = [1]
  for (let i = 0; i < nsym; i++) {
    const ng = new Array(g.length + 1).fill(0)
    for (let j = 0; j < g.length; j++) { ng[j] ^= g[j]; ng[j + 1] ^= gfMul(g[j], EXP[i]) }
    g = ng
  }
  return g
}

function rsEncode(data: number[], nsym: number) {
  const gen = rsPoly(nsym)
  const msg = new Array(nsym).fill(0)
  for (const byte of data) {
    const coef = byte ^ msg[0]
    msg.shift(); msg.push(0)
    for (let i = 0; i < nsym; i++) msg[i] ^= gfMul(gen[i + 1], coef)
  }
  return msg
}

// 版本参数 (version → [totalCW, ecCWPerBlock, blockCount])
const VERSIONS: Record<number, [number, number, number]> = {
  1: [26, 10, 1], 2: [44, 16, 1], 3: [70, 26, 1], 4: [100, 18, 2],
  5: [134, 24, 2], 6: [172, 16, 4], 7: [196, 18, 4], 8: [242, 22, 2],
  9: [292, 22, 3], 10: [346, 26, 4],
}
const CAP = [0, 14, 26, 42, 62, 84, 106, 122, 152, 180, 213]

function toBytes(text: string) {
  const b: number[] = []
  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i)
    if (c < 0x80) b.push(c)
    else if (c < 0x800) { b.push(0xc0 | c >> 6, 0x80 | (c & 63)) }
    else b.push(0xe0 | c >> 12, 0x80 | ((c >> 6) & 63), 0x80 | (c & 63))
  }
  return b
}

function encode(text: string): boolean[][] {
  const data = toBytes(text)
  let ver = 1
  for (let v = 1; v <= 10; v++) { if (data.length <= CAP[v]) { ver = v; break } }
  if (data.length > CAP[10]) ver = 10

  const S = ver * 4 + 17
  const [totalCW, ecPerBlock, blockCount] = VERSIONS[ver]
  const dataPerBlock = Math.floor((totalCW - ecPerBlock * blockCount) / blockCount)

  // Bit stream
  const bits: number[] = []
  const pushBits = (val: number, len: number) => { for (let i = len - 1; i >= 0; i--) bits.push((val >> i) & 1) }
  pushBits(0b0100, 4) // byte mode
  pushBits(data.length, ver <= 9 ? 8 : 16)
  for (const d of data) pushBits(d, 8)
  const totalBits = totalCW * 8
  while (bits.length < totalBits && bits.length < totalBits) { pushBits(0, Math.min(4, totalBits - bits.length)) }
  while (bits.length % 8) bits.push(0)
  const pad = [0xec, 0x11]; let pi = 0
  while (bits.length < totalBits) { pushBits(pad[pi & 1], 8); pi++ }

  // To codewords
  const cw: number[] = []
  for (let i = 0; i < bits.length; i += 8) {
    let b = 0; for (let j = 0; j < 8; j++) b = (b << 1) | (bits[i + j] || 0); cw.push(b)
  }

  // Split + EC
  const dataBlocks: number[][] = []; const ecBlocks: number[][] = []
  let off = 0
  for (let b = 0; b < blockCount; b++) {
    const blk = cw.slice(off, off + dataPerBlock); off += dataPerBlock
    dataBlocks.push(blk); ecBlocks.push(rsEncode(blk, ecPerBlock))
  }

  // Interleave
  const inter: number[] = []
  for (let i = 0; i < dataPerBlock; i++) for (let b = 0; b < blockCount; b++) inter.push(dataBlocks[b][i])
  for (let i = 0; i < ecPerBlock; i++) for (let b = 0; b < blockCount; b++) inter.push(ecBlocks[b][i])

  // ── Place modules ──
  const mod = Array.from({ length: S }, () => new Uint8Array(S))
  const fix = Array.from({ length: S }, () => new Uint8Array(S))
  const setM = (r: number, c: number, v: number, f = true) => {
    if (r >= 0 && r < S && c >= 0 && c < S) { mod[r][c] = v; if (f) fix[r][c] = 1 }
  }

  // Finder
  const drawFinder = (or: number, oc: number) => {
    for (let r = -1; r <= 7; r++) for (let c = -1; c <= 7; c++) {
      const o = r >= 0 && r <= 6 && c >= 0 && c <= 6
      const inner = r >= 2 && r <= 4 && c >= 2 && c <= 4
      const border = r === 0 || r === 6 || c === 0 || c === 6
      if (o) setM(or + r, oc + c, inner || border ? 1 : 0)
      else if (r >= 0 && r <= 7 && c >= 0 && c <= 7) setM(or + r, oc + c, 0)
    }
  }
  drawFinder(0, 0); drawFinder(0, S - 7); drawFinder(S - 7, 0)

  // Timing
  for (let i = 8; i < S - 8; i++) { setM(6, i, i & 1 ? 0 : 1); setM(i, 6, i & 1 ? 0 : 1) }

  // Alignment
  if (ver >= 2) {
    const last = S - 7; const pts = [6]
    const cnt = Math.floor(ver / 7) + 2
    const step = Math.round((last - 6) / (cnt - 1))
    for (let i = 1; i < cnt - 1; i++) pts.push(6 + step * i)
    pts.push(last)
    for (const ay of pts) for (const ax of pts) {
      if (fix[ay][ax]) continue
      for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
        const v = (dy === 0 && dx === 0) || Math.abs(dy) === 2 || Math.abs(dx) === 2 ? 1 : 0
        setM(ay + dy, ax + dx, v)
      }
    }
  }

  // Dark module + reserve format areas
  setM(4 * ver + 9, 8, 1)
  for (let i = 0; i <= 8; i++) { fix[8][i] = 1; fix[i][8] = 1 }
  for (let i = 0; i < 7; i++) { fix[8][S - 1 - i] = 1; fix[S - 1 - i][8] = 1 }
  if (ver >= 7) for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) {
    fix[i][S - 11 + j] = 1; fix[S - 11 + j][i] = 1
  }

  // Place data bits
  let bi = 0
  for (let right = S - 1; right >= 1; right -= 2) {
    if (right === 6) right = 5
    for (let v = 0; v < S; v++) {
      for (let j = 0; j < 2; j++) {
        const c = right - j
        const up = ((right + 1) & 2) === 0
        const row = up ? S - 1 - v : v
        if (fix[row][c]) continue
        if (bi < inter.length * 8) {
          const byteI = bi >> 3; const bitI = 7 - (bi & 7)
          mod[row][c] = (inter[byteI] >> bitI) & 1
        }
        bi++
      }
    }
  }

  // Format info helper
  function writeFormat(grid: Uint8Array[][], mask: number) {
    const fmt = (1 << 3) | mask // EC-M = 01
    let rem = fmt
    for (let i = 0; i < 10; i++) rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    const fb = ((fmt << 10) | rem) ^ 0x5412
    for (let i = 0; i < 15; i++) {
      const b = (fb >> (14 - i)) & 1
      if (i < 6) grid[8][i] = b
      else if (i === 6) grid[8][7] = b
      else if (i === 7) grid[8][8] = b
      else if (i === 8) grid[7][8] = b
      else grid[14 - i][8] = b
      grid[8][S - 1 - i] = b
      grid[S - 1 - i][8] = b
    }
  }

  // Mask functions
  const masks = [
    (r: number, c: number) => (r + c) % 2 === 0,
    (r: number) => r % 2 === 0,
    (_: number, c: number) => c % 3 === 0,
    (r: number, c: number) => (r + c) % 3 === 0,
    (r: number, c: number) => (Math.floor(r / 2) + Math.floor(c / 3)) % 2 === 0,
    (r: number, c: number) => (r * c) % 2 + (r * c) % 3 === 0,
    (r: number, c: number) => ((r * c) % 2 + (r * c) % 3) % 2 === 0,
    (r: number, c: number) => ((r + c) % 2 + (r * c) % 3) % 2 === 0,
  ]

  // Try all masks, pick best
  let bestMask = 0, bestScore = Infinity
  for (let m = 0; m < 8; m++) {
    const t = mod.map(r => new Uint8Array(r))
    for (let r = 0; r < S; r++) for (let c = 0; c < S; c++) if (!fix[r][c] && masks[m](r, c)) t[r][c] ^= 1
    writeFormat(t, m)
    let pen = 0
    for (let r = 0; r < S; r++) { let cnt = 1; for (let c = 1; c < S; c++) { if (t[r][c] === t[r][c - 1]) { cnt++; if (cnt === 5) pen += 3; else if (cnt > 5) pen++ } else cnt = 1 } }
    for (let c = 0; c < S; c++) { let cnt = 1; for (let r = 1; r < S; r++) { if (t[r][c] === t[r - 1][c]) { cnt++; if (cnt === 5) pen += 3; else if (cnt > 5) pen++ } else cnt = 1 } }
    for (let r = 0; r < S - 1; r++) for (let c = 0; c < S - 1; c++) if (t[r][c] === t[r][c + 1] && t[r][c] === t[r + 1][c] && t[r][c] === t[r + 1][c + 1]) pen += 3
    if (pen < bestScore) { bestScore = pen; bestMask = m }
  }

  // Apply best mask
  for (let r = 0; r < S; r++) for (let c = 0; c < S; c++) if (!fix[r][c] && masks[bestMask](r, c)) mod[r][c] ^= 1
  writeFormat(mod, bestMask)

  return mod.map(r => Array.from(r).map(v => v === 1))
}

// ── Canvas 绘制 ──
function draw() {
  const canvas = canvasRef.value
  if (!canvas || !props.text) return
  const matrix = encode(props.text)
  const S = matrix.length
  const cellSize = props.size / S
  const quiet = 4 // quiet zone modules
  const total = (S + quiet * 2) * cellSize

  canvas.width = total
  canvas.height = total
  const ctx = canvas.getContext('2d')!
  ctx.fillStyle = props.bg
  ctx.fillRect(0, 0, total, total)
  ctx.fillStyle = props.fg
  for (let r = 0; r < S; r++)
    for (let c = 0; c < S; c++)
      if (matrix[r][c])
        ctx.fillRect((quiet + c) * cellSize, (quiet + r) * cellSize, cellSize, cellSize)
}

onMounted(() => nextTick(draw))
watch(() => [props.text, props.size], () => nextTick(draw))
</script>

<template>
  <canvas ref="canvasRef" :width="size" :height="size" style="display:block" />
</template>
