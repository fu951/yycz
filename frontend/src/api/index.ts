/** 业务 API 定义 */
import { del, get, post, put } from '@/api/http'
import type {
  AdminStats, AuditItem, ChatMessage, CommunityComment, CommunityPost, Contract, Creation, CreationComment, CreationSupportRecord,
  EvidenceItem, FavoriteCreation, FriendItem, FriendRequestItem, LogItem, ManagedOrder, ManagedUser, MyProject, MySettlement,
  Notification, Opportunity, Order, OrderDetail, PlanItem, Project, ProjectReview,
  ProjectReviewsResult, ProjectSession, ProjectStage, RealNameStatus, RefundItem, ScenicArea,
  ScenicDetail, ScenicResource, Settlement, SettlementRecord, SocialUser, TokenResult, UserInfo,
} from '@/types'

// ---------- 认证 ----------
export const authApi = {
  sendCode: (phone: string) => post('/auth/send-code', { phone }),
  register: (data: { phone: string; code: string; nickname?: string }) => post('/auth/register', data),
  login: (phone: string, code: string) => post<TokenResult>('/auth/login', { phone, code }),
  me: () => get<UserInfo>('/auth/me'),
  updateMe: (data: { nickname?: string; avatar_url?: string }) => put('/auth/me', data),
}

// ---------- 景区 ----------
export const scenicApi = {
  list: (params?: { keyword?: string; page?: number; page_size?: number }) =>
    get<{ total: number; items: ScenicArea[] }>('/scenic/areas', params),
  detail: (id: number) => get<ScenicArea>(`/scenic/areas/${id}`),
  detailFull: (id: number) => get<ScenicDetail>(`/scenic/areas/${id}/detail`),
  resources: (areaId: number) => get<ScenicResource[]>(`/scenic/areas/${areaId}/resources`),
  createArea: (data: Partial<ScenicArea>) => post<ScenicArea>('/scenic/areas', data),
  submitAuth: (data: Record<string, any>) => post('/scenic/auth/submit', data),
  // 景区工作台
  workbench: () => get<any>('/scenic/me'),
  myCreations: (status?: string) => get<any[]>('/scenic/me/creations', { status }),
  claimCreation: (id: number) => post(`/scenic/me/creations/${id}/claim`),
  rejectCreation: (id: number, reason: string) => post(`/scenic/me/creations/${id}/reject`, null, { params: { reason } }),
  myPlans: () => get<any[]>('/scenic/me/plans'),
  reviewPlan: (planId: number, result: number, comment?: string) =>
    post(`/scenic/me/plans/${planId}/review`, null, { params: { result, comment } }),
  createSession: (projectId: number, data: { session_date: string; start_time: string; end_time: string; capacity: number; price: number }) =>
    post(`/scenic/me/projects/${projectId}/sessions`, null, { params: data }),
  myStats: () => get<any>('/scenic/me/stats'),
  myResources: () => get<ScenicResource[]>('/scenic/me/resources'),
  mySessions: () => get<any[]>('/scenic/me/sessions'),
  myOrders: () => get<{ total: number; items: any[] }>('/scenic/me/orders'),
  mySettlements: () => get<any[]>('/scenic/me/settlements'),
  confirmSettlement: (settlementId: number) => post(`/scenic/me/settlements/${settlementId}/confirm`),
  createResource: (data: Record<string, any>) => post<ScenicResource>('/scenic/resources', data),
  updateResource: (id: number, data: Record<string, any>) => put<ScenicResource>(`/scenic/resources/${id}`, data),
  deleteResource: (id: number) => del(`/scenic/resources/${id}`),
}

// ---------- 共创 ----------
export const creationApi = {
  list: (params?: { exp_type?: string; sort?: string; status?: string; page?: number; page_size?: number }) =>
    get<{ total: number; items: Creation[] }>('/creation', params),
  detail: (id: number) => get<Creation>(`/creation/${id}`),
  create: (data: Partial<Creation>) => post<Creation>('/creation', data),
  support: (id: number, sup_type: number, amount?: number) =>
    post(`/creation/${id}/support`, { sup_type, amount }),
  comments: (id: number) => get<CreationComment[]>(`/creation/${id}/comments`),
  addComment: (id: number, content: string, parent_id?: number) =>
    post(`/creation/${id}/comments`, { content, parent_id }),
  favorites: () => get<FavoriteCreation[]>('/creation/favorites'),
  mySupports: () => get<CreationSupportRecord[]>('/creation/mine/supports'),
}

// ---------- 项目 ----------
export const projectApi = {
  list: (params?: { status?: string; page?: number; page_size?: number }) =>
    get<{ total: number; items: Project[] }>('/project', params),
  detail: (id: number) =>
    get<Project & { sessions: ProjectSession[] }>(`/project/${id}`),
  sessions: (id: number) => get<ProjectSession[]>(`/project/${id}/sessions`),
  stages: (id: number) => get<ProjectStage[]>(`/project/${id}/stages`),
  advanceStage: (id: number, to_status: string, comment?: string) =>
    post(`/project/${id}/stage`, null, { params: { to_status, comment } }),
  updateLog: (id: number, content: string) => post(`/project/${id}/update-log`, null, { params: { content } }),
  submitPlan: (data: Record<string, any>) => post<PlanItem>('/project/plans', data),
  plans: (id: number) => get<PlanItem[]>(`/project/${id}/plans`),
}

// ---------- 交易 ----------
export const tradeApi = {
  createOrder: (data: { project_id: number; session_id: number; quantity: number; holder_names?: string[] }) =>
    post<Order>('/trade/orders', data),
  pay: (orderId: number, channel = 'wechat') => post(`/trade/orders/${orderId}/pay`, null, { params: { channel } }),
  myOrders: (params?: { page?: number; page_size?: number }) =>
    get<{ total: number; items: Order[] }>('/trade/orders', params),
  orderDetail: (orderId: number) => get<OrderDetail>(`/trade/orders/${orderId}`),
  applyInvoice: (orderId: number, title: string) => post(`/trade/orders/${orderId}/invoice`, null, { params: { title } }),
  applyRefund: (orderId: number, reason: string) => post(`/trade/orders/${orderId}/refund`, null, { params: { reason } }),
  cancelOrder: (orderId: number) => post(`/trade/orders/${orderId}/cancel`),
  submitReview: (data: { order_id: number; fun_score: number; service_score: number; actor_score?: number; price_score: number; safety_score: number; recommend: boolean; improvement?: string }) =>
    post('/trade/reviews', data),
  verifyTicket: (ticketNo: string) => post(`/trade/tickets/${ticketNo}/verify`),
  projectReviews: (projectId: number) => get<ProjectReviewsResult>(`/trade/projects/${projectId}/reviews`),
}

// ---------- 个人中心 ----------
export const userApi = {
  realName: (data: { real_name: string; id_card_no: string }) => post<RealNameStatus>('/user/real-name', data),
  realNameStatus: () => get<RealNameStatus>('/user/real-name'),
  benefits: () => get<any[]>('/user/benefits'),
  notifications: (unreadOnly = false) => get<Notification[]>('/user/notifications', { unread_only: unreadOnly }),
  unreadCount: () => get<{ unread: number }>('/user/notifications/unread-count'),
  readNotification: (id: number) => post(`/user/notifications/${id}/read`),
  readAll: () => post('/user/notifications/read-all'),
  myReviews: () => get<any[]>('/user/reviews'),
  myCreations: () => get<any[]>('/user/creations'),
}

// ---------- 创作者 ----------
export const creatorApi = {
  auth: () => get<any>('/creator/auth'),
  submitAuth: (data: Record<string, any>) => post('/creator/auth', data),
  opportunities: () => get<Opportunity[]>('/creator/opportunities'),
  myProjects: () => get<MyProject[]>('/creator/me/projects'),
  myPlans: () => get<PlanItem[]>('/creator/me/plans'),
  mySettlements: () => get<MySettlement[]>('/creator/me/settlements'),
}

// ---------- 运营方 ----------
export const operatorApi = {
  auth: () => get<any>('/operator/auth'),
  submitAuth: (data: Record<string, any>) => post('/operator/auth', data),
  opportunities: () => get<Opportunity[]>('/operator/opportunities'),
  takeProject: (projectId: number) => post(`/operator/projects/${projectId}/take`),
  myProjects: () => get<MyProject[]>('/operator/me/projects'),
  mySettlements: () => get<MySettlement[]>('/operator/me/settlements'),
}

// ---------- 平台后台 ----------
export const adminApi = {
  stats: () => get<AdminStats>('/admin/stats'),
  audits: (targetType?: string) => get<AuditItem[]>('/admin/audits', { target_type: targetType }),
  auditDetail: (targetType: string, targetId: number) => get<any>('/admin/audits/detail', { target_type: targetType, target_id: targetId }),
  decide: (data: { target_type: string; target_id: number; result: number; comment?: string }) =>
    post('/admin/audits/decide', data),
  users: (params?: { keyword?: string; role?: string; page?: number; page_size?: number }) =>
    get<{ total: number; items: ManagedUser[] }>('/admin/users', params),
  createUser: (data: { phone: string; nickname?: string; role_codes: string[]; real_name?: string; id_card_no?: string }) =>
    post('/admin/users', data),
  setUserStatus: (userId: number, status: number) => put(`/admin/users/${userId}/status`, { status }),
  orders: (params?: { status?: number }) => get<{ total: number; items: ManagedOrder[] }>('/admin/orders', params),
  orderDetail: (orderId: number) => get<any>(`/admin/orders/${orderId}`),
  issueInvoice: (orderId: number) => post(`/admin/orders/${orderId}/invoice`),
  projectDetail: (projectId: number) => get<any>(`/admin/projects/${projectId}`),
  creationDetail: (creationId: number) => get<any>(`/admin/creations/${creationId}`),
  logDetail: (logId: number) => get<any>(`/admin/logs/${logId}`),
  refunds: (status?: number) => get<RefundItem[]>('/admin/refunds', { status }),
  handleRefund: (refundId: number, result: number, reason?: string) =>
    post(`/admin/refunds/${refundId}/handle`, { result, reason }),
  adminRefund: (orderId: number, reason?: string) =>
    post(`/admin/orders/${orderId}/refund`, null, { params: { reason } }),
  projects: (status?: string) => get<Project[]>('/admin/projects', { status }),
  createProject: (data: Record<string, any>) => post<Project>('/admin/projects', data),
  passAdmission: (projectId: number, checklist?: Record<string, boolean>) =>
    post(`/admin/projects/${projectId}/admission`, checklist ? { checklist } : undefined),
  settlements: () => get<Settlement[]>('/admin/settlements'),
  createSettlement: (projectId: number, costAmount = 0) =>
    post('/admin/settlements', null, { params: { project_id: projectId, cost_amount: costAmount } }),
  confirmSettlement: (settlementId: number) => post(`/admin/settlements/${settlementId}/confirm`),
  settlementRecords: (settlementId: number) => get<SettlementRecord[]>(`/admin/settlements/${settlementId}/records`),
  contracts: () => get<Contract[]>('/admin/contracts'),
  createContract: (data: { project_id: number; contract_type: string; parties: any[]; content?: string; expire_at?: string }) =>
    post('/admin/contracts', data),
  signContract: (contractId: number) => post(`/admin/contracts/${contractId}/sign`),
  updateContractStatus: (contractId: number, status: number) =>
    post(`/admin/contracts/${contractId}/status`, null, { params: { status } }),
  logs: () => get<LogItem[]>('/admin/logs'),
  evidence: () => get<EvidenceItem[]>('/admin/evidence'),
  notify: (userId: number, title: string, content?: string) =>
    post('/admin/notify', null, { params: { user_id: userId, title, content } }),
  // 社区管理
  communityPosts: (params?: { keyword?: string; page?: number; page_size?: number }) =>
    get<{ total: number; items: any[] }>('/admin/community/posts', params),
  deleteCommunityPost: (postId: number) => post(`/admin/community/posts/${postId}/delete`),
  communityComments: (postId: number) => get<any[]>(`/admin/community/posts/${postId}/comments`),
  deleteCommunityComment: (postId: number, commentId: number) => post(`/admin/community/posts/${postId}/comments/${commentId}/delete`),
  // 社交管理
  friendships: () => get<any[]>('/admin/social/friendships'),
  socialMessages: (params?: { keyword?: string; page?: number }) =>
    get<{ total: number; items: any[] }>('/admin/social/messages', params),
  // 创意管理（列表）
  creations: (params?: { status?: string; page?: number; page_size?: number }) =>
    get<{ total: number; items: any[] }>('/admin/creations', params),
  configs: () => get<any[]>('/admin/configs'),
  updateConfig: (key: string, value: Record<string, any>) => put(`/admin/configs/${key}`, value),
  roles: () => get<any[]>('/admin/roles'),
  reports: (status?: number) => get<any[]>('/admin/reports', { status }),
  handleReport: (reportId: number, result: number) => post(`/admin/reports/${reportId}/handle?result=${result}`),
}

// ---------- 站点配置（公开读取） ----------
export const siteApi = {
  config: (key: string) => get<any>(`/site/config/${key}`),
}

// ---------- 社区（游客端 Tab 1） ----------
export const communityApi = {
  list: (params?: { category?: string; sort?: 'hot' | 'new'; page?: number; page_size?: number }) =>
    get<{ total: number; items: CommunityPost[]; page: number; page_size: number }>('/community/posts', params),
  detail: (id: number) => get<CommunityPost>(`/community/posts/${id}`),
  create: (data: { title: string; content: string; category?: string; image_url?: string }) =>
    post<CommunityPost>('/community/posts', data),
  toggleLike: (id: number) =>
    post<{ post_id: number; liked: boolean; like_count: number }>(`/community/posts/${id}/like`),
  comments: (id: number) => get<CommunityComment[]>(`/community/posts/${id}/comments`),
  addComment: (id: number, content: string, parent_id?: number) =>
    post(`/community/posts/${id}/comments`, { content, parent_id }),
  reportPost: (id: number, reason: string) => post(`/community/posts/${id}/report`, { reason }),
  reportComment: (postId: number, commentId: number, reason: string) =>
    post(`/community/posts/${postId}/comments/${commentId}/report`, { reason }),
}

// ---------- 社交 / 聊天（游客端 Tab 2） ----------
export const socialApi = {
  searchUsers: (params: { phone?: string; nickname?: string }) =>
    get<{ items: SocialUser[] }>('/social/users/search', params),
  recommend: (limit = 6) =>
    get<{ items: Array<SocialUser & { phone_masked: string }> }>('/social/users/recommend', { limit }),
  sendFriendRequest: (userId: number) =>
    post<{ friendship: string; auto_accepted: boolean }>('/social/friends/requests', { user_id: userId }),
  friendRequests: () =>
    get<{ incoming: FriendRequestItem[]; outgoing: FriendRequestItem[] }>('/social/friends/requests'),
  acceptFriend: (reqId: number) => post(`/social/friends/requests/${reqId}/accept`),
  rejectFriend: (reqId: number) => post(`/social/friends/requests/${reqId}/reject`),
  friends: () => get<{ items: FriendItem[] }>('/social/friends'),
  messages: (peerId: number, afterId = 0) =>
    get<{ peer: { id: number; nickname: string | null; avatar_url: string | null }; messages: ChatMessage[] }>(
      `/social/conversations/${peerId}/messages`,
      { after_id: afterId, limit: 200 },
    ),
  sendMessage: (peerId: number, data: { content?: string; image_url?: string }) =>
    post<ChatMessage>(`/social/conversations/${peerId}/messages`, data),
  markRead: (peerId: number) => post(`/social/conversations/${peerId}/read`),
  unreadCount: () =>
    get<{ unread_messages: number; friend_requests: number; unread: number }>('/social/unread-count'),
  reportUser: (userId: number, reason: string) => post(`/social/users/${userId}/report`, null, { params: { reason } }),
  blockUser: (userId: number) => post(`/social/users/${userId}/block`),
}
