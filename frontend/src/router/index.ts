/** 路由：PC 用户工作台；PC 系统后台（角色严格隔离）；游客端H5 */
import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '@/stores/auth'

const routes = [
  // ---- 首页重定向到游客端H5 ----
  { path: '/', redirect: '/h5' },

  // ============================================
  // 游客端 H5
  // ============================================
  {
    path: '/h5',
    component: () => import('@/views/h5/H5Layout.vue'),
    meta: { h5: true, title: '游愿', requiresAuth: true },
    children: [
      { path: '', name: 'h5-home', redirect: '/h5/community' },
      { path: 'community', name: 'h5-community', component: () => import('@/views/h5/Community.vue'), meta: { title: '社区', tab: 'community' } },
      { path: 'apps', name: 'h5-apps', component: () => import('@/views/h5/AppCenter.vue'), meta: { title: '游愿', tab: 'apps' } },
      { path: 'contacts', name: 'h5-contacts', component: () => import('@/views/h5/Contacts.vue'), meta: { title: '联系人', tab: 'contacts' } },
      // 子页面
      { path: 'chat/:peerId?', name: 'h5-chat', component: () => import('@/views/h5/Chat.vue'), meta: { title: '聊天' } },
      { path: 'post/:id', name: 'h5-post-detail', component: () => import('@/views/h5/PostDetail.vue'), meta: { title: '帖子详情' } },
      { path: 'scenic/:id', name: 'h5-scenic', component: () => import('@/views/h5/ScenicDetail.vue'), meta: { title: '景区详情' } },
      { path: 'discover', name: 'h5-discover', component: () => import('@/views/h5/Discover.vue'), meta: { title: '发现' } },
      { path: 'cocreate', name: 'h5-cocreate', component: () => import('@/views/h5/Cocreate.vue'), meta: { title: '共创广场' } },
      { path: 'creation/:id', name: 'h5-creation-detail', component: () => import('@/views/h5/CreationDetail.vue'), meta: { title: '想法详情' } },
      { path: 'project/:id', name: 'h5-project', component: () => import('@/views/h5/ProjectDetail.vue'), meta: { title: '项目详情' } },
      { path: 'order/:id', name: 'h5-order', component: () => import('@/views/h5/OrderDetail.vue'), meta: { title: '订单详情' } },
      { path: 'trips', name: 'h5-trips', component: () => import('@/views/h5/Trips.vue'), meta: { title: '我的行程' } },
      { path: 'messages', name: 'h5-messages', component: () => import('@/views/h5/Messages.vue'), meta: { title: '消息中心' } },
      { path: 'profile', name: 'h5-profile', component: () => import('@/views/h5/Profile.vue'), meta: { title: '我的' } },
      // 个人中心子页面
      { path: 'my-creations', name: 'h5-my-creations', component: () => import('@/views/h5/MyCreations.vue'), meta: { title: '我的创意' } },
      { path: 'favorites', name: 'h5-favorites', component: () => import('@/views/h5/Favorites.vue'), meta: { title: '收藏管理' } },
      { path: 'support-records', name: 'h5-support-records', component: () => import('@/views/h5/SupportRecords.vue'), meta: { title: '支持记录' } },
      { path: 'benefits', name: 'h5-benefits', component: () => import('@/views/h5/Benefits.vue'), meta: { title: '我的权益' } },
    ],
  },

  // ---- PC 登录页 ----
  { path: '/pc-login', name: 'pc-login', component: () => import('@/views/PcLogin.vue'), meta: { title: '管理端登录' } },

  // ---- 合规文档 ----
  { path: '/agreement', name: 'agreement', component: () => import('@/views/Agreement.vue'), meta: { title: '用户协议' } },
  { path: '/privacy', name: 'privacy', component: () => import('@/views/Privacy.vue'), meta: { title: '隐私政策' } },

  // ---- 403页面 ----
  { path: '/forbidden', name: 'forbidden', component: () => import('@/views/Forbidden.vue'), meta: { title: '无权访问' } },

  // ---- PC 用户工作台（景区/创作者/运营方，严格单角色） ----
  {
    path: '/console',
    component: () => import('@/layouts/ConsoleLayout.vue'),
    meta: { console: true, title: '用户工作台', requireRole: ['scenic', 'creator', 'operator'] },
    children: [
      { path: '', name: 'console', component: () => import('@/views/ConsoleHome.vue'), meta: { title: '工作台' } },
      { path: 'scenic', name: 'console-scenic', component: () => import('@/views/ScenicWorkbench.vue'), meta: { title: '景区端', requireRole: ['scenic'] } },
      { path: 'creator', name: 'console-creator', component: () => import('@/views/CreatorWorkbench.vue'), meta: { title: '创作者端', requireRole: ['creator'] } },
      { path: 'operator', name: 'console-operator', component: () => import('@/views/OperatorWorkbench.vue'), meta: { title: '运营方端', requireRole: ['operator'] } },
    ],
  },

  // ---- PC 系统管理后台（platform 角色专属） ----
  {
    path: '/system',
    component: () => import('@/layouts/SystemLayout.vue'),
    meta: { console: true, title: '系统管理后台', requireRole: ['platform'] },
  },

  // 旧管理端路径重定向到新路径（兼容）
  { path: '/scenic-ws', redirect: '/console/scenic' },
  { path: '/creator-ws', redirect: '/console/creator' },
  { path: '/operator-ws', redirect: '/console/operator' },
  { path: '/admin-ws', redirect: '/system' },
  { path: '/console/admin', redirect: '/system' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 登录后按账号主角色跳转对应端
export function roleHome(roles: string[]): string {
  if (roles.includes('platform')) return '/system'
  if (roles.includes('scenic')) return '/console/scenic'
  if (roles.includes('creator')) return '/console/creator'
  if (roles.includes('operator')) return '/console/operator'
  return '/pc-login'
}

// 权限守卫
router.beforeEach(async (to) => {
  const auth = useAuthStore()

  // H5 端：需要认证的路由，有 token 时预取用户信息
  if (to.matched.some((r) => r.meta.requiresAuth) && auth.isLoggedIn && !auth.user) {
    try { await auth.fetchMe() } catch { auth.logout() }
  }

  // 管理端：登录（独立 PC 登录页）+ 对应角色
  const required = to.meta.requireRole as string[] | undefined
  if (required) {
    if (!auth.isLoggedIn) return { name: 'pc-login', query: { redirect: to.fullPath } }
    if (!auth.user) {
      try { await auth.fetchMe() } catch { return { name: 'pc-login', query: { redirect: to.fullPath } } }
    }
    if (!required.some((r) => auth.roles.includes(r))) return { name: 'forbidden' }
    return true
  }

  return true
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · 游愿` : '游愿 · 智慧文旅共识平台'
})

export default router
