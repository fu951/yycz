[根目录](../CLAUDE.md) > **frontend**

# frontend 模块指南

## 模块职责

`frontend/` 是游愿的 Vue 3 单页应用，使用同一套 Vite 工程承载游客 H5、景区/创作者/运营方工作台和 platform 专属系统后台。构建产物由 Vite 生成，开发服务器负责把 API 和上传请求代理到后端。

## 入口与启动

应用入口为 `src/main.ts`：创建 Vue 应用，注册 Pinia 和 Vue Router，并加载 `src/style/` 下的 tokens、玻璃拟态、全局、Fluent 和 H5 样式。

```bash
cd frontend
npm install
npm run dev
npm run build
```

开发服务器默认监听 `0.0.0.0:5173`，浏览器访问 `http://127.0.0.1:5173`。`vite.config.js` 将 `/api`、`/uploads` 代理到 `http://127.0.0.1:8000`；`VITE_API_BASE` 默认在 `.env.development` 中为 `/api/v1`。

## 路由与权限

`src/router/index.ts` 使用懒加载和导航守卫划分入口：

- `/h5`：游客端，父路由要求登录，包含社区、应用中心、联系人、聊天、景区/创意/项目/订单详情、行程、消息和个人中心。
- `/pc-login`：管理端独立登录页。
- `/console/scenic`、`/console/creator`、`/console/operator`：分别要求 `scenic`、`creator`、`operator` 角色。
- `/system`：要求 `platform` 角色的平台系统后台。
- `/agreement`、`/privacy` 和 `/forbidden`：公开合规文档及无权访问页。

`src/stores/auth.ts` 将 access/refresh token 存在 localStorage 的 `yy_access_token`/`yy_refresh_token`；管理端守卫会调用 `/auth/me` 获取角色，后端仍是最终权限边界。修改路由时要同步检查前端守卫、后端 `require_roles` 和登录后的角色跳转。

## API 与状态

- `src/api/http.ts` 创建 Axios 实例，统一 base URL、超时、Bearer token 注入、`{code, message, data}` 解包和 401 跳转/登录提示。
- `src/api/index.ts` 按认证、景区、共创、项目、交易、个人中心、创作者、运营方、平台、站点、社区和社交导出业务 API。
- `src/types/index.ts` 保存前后端共享的 TypeScript 数据形状；新增接口优先补充类型和 API 封装，页面不要自行创建第二套 Axios 配置。
- Pinia 当前明确可见的全局认证状态在 `stores/auth.ts`；页面局部数据通常由各视图直接调用业务 API。

## 关键依赖与配置

`package.json` 的主要依赖是 Vue 3、Vue Router 4、Pinia、Axios、ECharts/vue-echarts 和 DOMPurify；开发依赖包括 Vite、TypeScript、vue-tsc、Vitest、Vue Test Utils、jsdom、Playwright Core 和 Sass。`@` 别名指向 `src/`。

有效 npm scripts：

- `npm run dev`：Vite 开发服务。
- `npm run build`：先 `vue-tsc -b`，再 Vite 生产构建。
- `npm run preview`：预览构建产物。
- `npm run test`、`npm run test:coverage`、`npm run test:ui`：Vitest 普通、覆盖率和 UI 模式。

本次未发现项目级 ESLint、Prettier、Cursor 或 Copilot 规则文件；CI 中的 ESLint 命令不等同于已有本地 npm script。

## 页面与样式边界

共享交互组件在 `src/components/`，布局在 `src/layouts/`，页面在 `src/views/`，游客页面集中在 `src/views/h5/`。后台页面包括景区、创作者、运营方工作台和系统管理页。视觉 token 与主题样式位于 `src/style/`；新增 UI 应优先复用现有玻璃/Fluent 组件和 CSS 变量，并保持游客端与桌面端的角色边界。

## 测试与质量

Vitest 配置位于 `vitest.config.ts`：

- `jsdom` 环境和全局测试 API。
- 测试匹配 `src/**/*.{test,spec}.{js,ts}`。
- V8 覆盖率输出 text/json/html/lcov 到 `coverage/`。
- statements、branches、functions、lines 阈值均为 80%。

当前已发现的单元测试位于 `src/components/__tests__/GlassModal.test.ts`。浏览器验证脚本放在 `scripts/`，README 记录了 `node scripts/e2e-mobile.cjs`、`e2e-buy.cjs`、`e2e-pc.cjs`、`e2e-real-name.cjs` 及截图脚本；这些脚本依赖运行中的服务和本地浏览器环境，不能替代 Vitest。

## 常见问题（FAQ）

- **API 请求发到哪里？** 开发环境通过 Vite 代理转发 `/api` 和 `/uploads`；生产地址由 `VITE_API_BASE` 或部署反向代理决定。
- **为什么 H5 和后台登录跳转不同？** Axios 401 处理对 `/h5` 触发 H5 登录遮罩，对其他路径跳转 `/pc-login`，这是有意的端隔离。
- **为什么构建比 `vite build` 多一步？** `npm run build` 明确先运行 `vue-tsc -b`，类型错误会阻止生产构建。
- **为什么不能只在前端隐藏按钮来做权限？** 路由守卫只是体验层；后端 API 也执行 JWT/RBAC，任何敏感操作都必须由后端拒绝越权。

## 相关文件清单

- `src/main.ts`、`src/App.vue`：应用装配。
- `src/router/index.ts`、`src/stores/auth.ts`：路由与认证状态。
- `src/api/http.ts`、`src/api/index.ts`、`src/types/index.ts`：HTTP、业务接口和类型。
- `src/layouts/`、`src/views/`、`src/components/`：布局、页面和共享组件。
- `src/style/`：设计 token 与主题样式。
- `vite.config.js`、`vitest.config.ts`、`tsconfig.json`、`package.json`：构建、测试、类型和依赖配置。

## 变更记录（Changelog）

- 初始化前端模块文档：依据入口、路由守卫、API 封装、构建/测试配置和开发脚本整理；未执行构建、测试或浏览器 E2E。
