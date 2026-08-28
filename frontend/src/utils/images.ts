/** 本地演示数据使用的占位图片；真实业务图片由后端返回的 URL 提供。 */
function placeholder(label: string, start: string, end: string): string {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="${start}"/><stop offset="1" stop-color="${end}"/></linearGradient></defs><rect width="800" height="450" fill="url(#g)"/><text x="400" y="235" text-anchor="middle" fill="white" font-family="sans-serif" font-size="38" font-weight="700">${label}</text></svg>`
  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`
}

export function scenicCover(id: number): string {
  return placeholder(`景区 ${id}`, '#7c3aed', '#2563eb')
}

export function postImage(id: number): string {
  return placeholder(`游愿 ${id}`, '#0891b2', '#7c3aed')
}
