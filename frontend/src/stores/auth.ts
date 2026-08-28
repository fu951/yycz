/** 认证状态管理 */
import { defineStore } from 'pinia'
import { authApi } from '@/api'
import type { UserInfo } from '@/types'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null as UserInfo | null,
    token: localStorage.getItem('yy_access_token') || '',
    refreshToken: localStorage.getItem('yy_refresh_token') || '',
  }),
  getters: {
    isLoggedIn: (s) => !!s.token,
    roles: (s) => s.user?.roles ?? [],
  },
  actions: {
    setToken(token: string, refreshToken?: string) {
      this.token = token
      localStorage.setItem('yy_access_token', token)
      if (refreshToken) {
        this.refreshToken = refreshToken
        localStorage.setItem('yy_refresh_token', refreshToken)
      }
    },
    async login(phone: string, code: string) {
      const r = await authApi.login(phone, code)
      this.setToken(r.access_token, r.refresh_token)
      await this.fetchMe()
    },
    async fetchMe() {
      if (!this.token) return
      this.user = await authApi.me()
    },
    logout() {
      this.user = null
      this.token = ''
      this.refreshToken = ''
      localStorage.removeItem('yy_access_token')
      localStorage.removeItem('yy_refresh_token')
    },
  },
})
