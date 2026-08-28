/** Axios 封装：统一前缀、令牌注入、统一响应/错误处理 */
import axios, { type AxiosRequestConfig } from 'axios'
import router from '@/router'

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '/api/v1',
  timeout: 15000,
})

// 令牌注入
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('yy_access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// 统一响应处理：code != 0 抛错；401 跳登录
http.interceptors.response.use(
  (resp) => {
    const body = resp.data
    if (body && typeof body === 'object' && 'code' in body) {
      if (body.code === 0) return body.data
      return Promise.reject(new Error(body.message || '请求失败'))
    }
    return body
  },
  (error) => {
    const status = error.response?.status
    if (status === 401) {
      localStorage.removeItem('yy_access_token')
      const currentPath = router.currentRoute.value.fullPath
      const isH5 = currentPath.startsWith('/h5')
      if (!isH5) {
        // PC端：跳转到PC登录页
        if (router.currentRoute.value.name !== 'pc-login') {
          router.push({ name: 'pc-login', query: { redirect: currentPath } })
        }
      } else {
        // H5端：触发自定义事件，通知 H5Layout 弹出登录遮罩
        window.dispatchEvent(new Event('h5-require-login'))
      }
    }
    // 后端有两种错误格式：业务层 {code, message} / FastAPI 异常 {detail: string | [{msg}]}
    const data = error.response?.data
    let msg: string
    if (typeof data?.detail === 'string') msg = data.detail
    else if (Array.isArray(data?.detail)) msg = data.detail.map((d: any) => d.msg || JSON.stringify(d)).join('；')
    else if (data?.detail) msg = typeof data.detail === 'object' ? JSON.stringify(data.detail) : String(data.detail)
    else msg = data?.message || error.message || '网络错误'
    return Promise.reject(new Error(msg))
  },
)

export function get<T = any>(url: string, params?: Record<string, any>, config?: AxiosRequestConfig): Promise<T> {
  return http.get(url, { params, ...config }) as unknown as Promise<T>
}

export function post<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
  return http.post(url, data, config) as unknown as Promise<T>
}

export function put<T = any>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
  return http.put(url, data, config) as unknown as Promise<T>
}

export function del<T = any>(url: string, config?: AxiosRequestConfig): Promise<T> {
  return http.delete(url, config) as unknown as Promise<T>
}
