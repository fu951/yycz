# 技术栈：游愿 · 智慧文旅共识平台

## 项目类型（Project Type）

**响应式 H5 应用（PWA 演进）**：前后端分离的多角色 Web 应用，手机浏览器直接访问，后续演进为 Flutter 移动端原生 APP。

- 首期形态：**H5**（Vue 3 + Python 后端），验证"创意 → 项目 → 购票核销"商业闭环
- 演进形态：**Flutter 移动端**，复用 H5 阶段沉淀的 Design Tokens 与业务逻辑
- 管理后台：Vue 3 Web（与 H5 共用设计系统）

## 核心技术与架构（Core Technologies）

### 前端（H5）

| 项 | 选型 | 说明 |
|---|---|---|
| 框架 | **Vue 3**（Composition API） | 用户指定，生态成熟 |
| 构建 | **Vite** | 快、原生 ESM |
| 语言 | **TypeScript** | 类型安全，跨端复用友好 |
| 路由 | Vue Router 4 | 按角色划分路由与守卫 |
| 状态 | Pinia | 轻量、TS 友好 |
| HTTP | Axios | 统一封装、拦截器、令牌刷新 |
| 组件 | **自研 Design System**（Fluent 风格）+ Naive UI 兜底 | 玻璃拟态需要深度定制，基础组件可复用 Naive UI |
| 样式 | SCSS + **CSS 变量（Design Tokens）** | 毛玻璃 `backdrop-filter` 实现 |
| 图表 | ECharts | 经营数据、数据中心 |

### 后端

| 项 | 选型 | 说明 |
|---|---|---|
| 框架 | **Python + FastAPI** | 用户指定；异步、自动 OpenAPI 文档 |
| ORM | SQLAlchemy 2.0 + Alembic | 迁移管理 |
| 驱动 | psycopg2 | PostgreSQL |
| 认证 | JWT（access + refresh）+ 手机号验证码登录 | 多角色 RBAC |
| 校验 | Pydantic v2 | 请求/响应模型 |
| 任务 | Celery（后续） | 短信、通知、对账任务 |
| 测试 | pytest | 单元 + 集成 |

### 数据存储

- **主库**：PostgreSQL 16（已连接 `dbconn.sealosbja.site:47185`，库 `postgres`）
- **缓存**：Redis（首版可选，用于会话/验证码/热数据）
- **对象存储**：本地文件 / 后续接入 OSS（图片、音视频、素材）
- **存证**：关键操作记录写入 PostgreSQL 存证表（链上存证后续演进，首版不做区块链）

### 外部集成（External Integrations）

| 集成 | 用途 | 状态 |
|---|---|---|
| 短信服务 | 手机号登录验证码 | 首版必备（可先接入测试通道） |
| 微信支付/支付宝 | 订单支付 | 首版必备 |
| 实名认证 | 身份证/人脸核验 | 首版必备 |
| 地图服务 | 景区定位、附近玩法 | 首版必备 |

## 玻璃拟态 × 微软 Fluent 技术方案（UI 重点）

### 设计令牌（Design Tokens）

所有视觉属性统一为 CSS 变量，一套令牌同时服务于 H5 与后续 Flutter 端：

```css
:root {
  /* 颜色（Fluent 中性色板 + 文旅主题色） */
  --color-bg-base:        #f5f7fa;   /* 页面基底 */
  --color-bg-glass:       rgba(255, 255, 255, 0.65); /* 玻璃面板 */
  --color-bg-glass-strong:rgba(255, 255, 255, 0.82);
  --color-primary:        #0b6bbf;   /* Fluent 蓝 */
  --color-accent:         #2f9e8f;   /* 文旅山水青 */
  --color-accent-warm:    #f2a33c;   /* 暖阳 */
  --color-text:           #1b1b1f;
  --color-text-secondary: #5d5d63;

  /* 圆角（4px 基准） */
  --radius-sm: 4px;  --radius-md: 8px;
  --radius-lg: 12px; --radius-xl: 20px;

  /* 玻璃拟态 */
  --glass-blur: 16px;
  --glass-saturate: 1.4;
  --glass-border: rgba(255, 255, 255, 0.4); /* 光边 */
  --shadow-glass: 0 8px 32px rgba(0, 0, 0, 0.08);
  --shadow-fluent: 0 2px 8px rgba(0, 0, 0, 0.14);

  /* 间距（4px 基准）与动效 */
  --space-1: 4px; --space-2: 8px; --space-3: 12px;
  --space-4: 16px; --space-6: 24px; --space-8: 32px;
  --ease-fluent: cubic-bezier(0.33, 0, 0.2, 1);
  --dur-fast: 0.1s; --dur-normal: 0.2s; --dur-slow: 0.3s;
}
```

### 玻璃拟态核心实现

```scss
.glass {
  background: var(--color-bg-glass);
  backdrop-filter: blur(var(--glass-blur)) saturate(var(--glass-saturate));
  -webkit-backdrop-filter: blur(var(--glass-blur)) saturate(var(--glass-saturate));
  border: 1px solid var(--glass-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-glass);
}
```

- **导航栏/底部 Tab/浮层卡片**使用玻璃面板；正文区保持高对比、低透明，保证可读性
- 背景提供动态光影图层（`position: fixed` 的渐变/图片层），毛玻璃才有内容可透
- 深色主题通过 `prefers-color-scheme` + `data-theme` 切换令牌

### Fluent 交互规范

- 动效时长 0.1s–0.3s，缓动 `cubic-bezier(0.33,0,0.2,1)`
- 按压反馈、层级浮起（hover 加深阴影与透明度）
- 组件圆角、图标（Fluent 风格线性图标）统一
- 无障碍：正文对比度 ≥ 4.5:1，可聚焦元素有明确焦点环

## 应用架构（Application Architecture）

```
┌─────────────────────────────────────────────┐
│  H5 前端 (Vue 3)  ├─ 游客/景区/创作者/运营/管理 │
│  设计系统 · 角色路由 · Pinia · Axios          │
└──────────────────┬──────────────────────────┘
                   │ HTTPS / REST (JWT)
┌──────────────────▼──────────────────────────┐
│  FastAPI 后端                               │
│  ├─ 认证/用户 (auth, users)                 │
│  ├─ 景区 (scenic)                          │
│  ├─ 共创 (creation: 创意/支持/认领/方案)      │
│  ├─ 项目 (project: 阶段/排期/准入)           │
│  ├─ 交易 (order: 支付/退款/凭证)             │
│  ├─ 结算 (settlement)                      │
│  ├─ 审核/风控 (audit)                      │
│  └─ 存证 (evidence)                        │
└──────────────────┬──────────────────────────┘
                   │ SQLAlchemy
┌──────────────────▼──────────────────────────┐
│  PostgreSQL 16（已连接） · Redis(可选) · OSS   │
└─────────────────────────────────────────────┘
```

- **分层**：Router(控制器) → Service(业务) → Repository/ORM(Model)，保持单一路径
- **模块化**：按业务域划分（auth / user / scenic / creation / project / trade / settlement / audit）
- **多角色 RBAC**：角色（游客/景区/创作者/运营方/平台）+ 权限点；同一账号可在多角色间切换
- **API 规范**：RESTful，`/api/v1/*`；统一响应结构 `{code, message, data}`；OpenAPI 自动文档

## 开发环境（Development Environment）

### 构建与工具
- **前端**：Node 20+，pnpm，`vite dev` 热更新
- **后端**：Python 3.12，venv，`uvicorn app.main:app --reload`
- **迁移**：Alembic 管理数据库 schema 演进

### 代码质量
- **后端**：ruff（lint+format）、mypy（类型）、pytest（测试）
- **前端**：ESLint + Prettier + vue-tsc（类型检查）
- **提交规范**：Conventional Commits（feat/fix/docs/refactor…）

### 版本控制
- **VCS**：Git（当前未初始化，开始开发时初始化）
- **分支**：GitHub Flow（main + feature/*）
- **环境变量**：`.env`（数据库、密钥、第三方凭证），不入库，提供 `.env.example`

## 部署与分发（Deployment & Distribution）

| 阶段 | 目标 | 方式 |
|---|---|---|
| **本地开发** | 前后端联调 | Vite dev + uvicorn --reload |
| **测试环境** | 内测 | 云服务器 + Nginx 反代 + Gunicorn/Uvicorn |
| **生产（首期）** | 对外验证 | HTTPS 域名 + Nginx + 后端进程管理 + PostgreSQL 托管 |
| **移动端** | 原生体验 | Flutter 打包 iOS/Android（后续阶段） |

## 技术要求与约束（Technical Requirements & Constraints）

### 性能
- 首屏可交互 ≤ 3s（弱网 ≤ 5s）；列表首屏 ≤ 500ms 返回
- API 常规响应 ≤ 300ms；慢接口（对账/报表）异步化

### 兼容性
- H5 支持主流手机浏览器（iOS Safari ≥ 15、Android Chrome ≥ 90）；不支持 `backdrop-filter` 时降级为高透明度纯色面板
- 桌面端后台支持 Chrome/Edge 最新两版

### 安全与合规（Security & Compliance）

| 领域 | 要求 |
|---|---|
| 认证 | JWT 双令牌；手机号验证码登录；密码非明文存储 |
| 权限 | RBAC 多角色；管理员操作需二次确认 |
| 数据 | 敏感字段加密存储；传输全 HTTPS；个人数据访问留痕 |
| 合规 | 实名认证与资质审核、内容发布审核、未成年人保护、订单/退款/发票记录、投诉举报与争议处理、操作日志（对应《APP功能大纲》红线控制功能） |
| 支付 | 走持牌支付渠道，不做资金池、不承诺保本收益 |
| 存证 | 关键操作（权属、授权、合同、结算）写入存证表，生成凭证编号 |

### 可扩展性
- 首版目标：1 个景区 × 2-3 个共创项目试点；支撑数百并发即可
- 增长路径：Redis 缓存 → 读写分离 → 按业务域拆分服务

## 技术决策与理由（Technical Decisions & Rationale）

### 决策记录
1. **H5 先行（Vue 3），后续 Flutter 移动端**：用户明确要求先开发成 H5。H5 成本最低、可快速验证商业模式与多角色流程；Design Tokens 与业务 API 约定确保 Flutter 阶段复用设计语言，避免重复造轮子。
2. **后端 Python + FastAPI**：用户指定 Python。FastAPI 异步高性能、Pydantic 校验、自动生成 OpenAPI，配合 SQLAlchemy + Alembic 生态完整。
3. **玻璃拟态 + Fluent 用 CSS 变量 + 自研设计系统**：主流程组件（导航、卡片、按钮、表单、弹层）自研以精确实现玻璃拟态质感；表格、日期等复杂组件复用 Naive UI 并套用令牌定制，兼顾质量与效率。
4. **PostgreSQL 16 单一主库**：已连接托管实例。首版单库多 Schema 划分业务域，避免过早拆分成本。
5. **RBAC 多角色单账号**：一个用户可在游客/景区/创作者等身份间切换，符合《APP功能大纲》"一个平台、多个角色"定位，避免重复注册。

## 已知限制（Known Limitations）

- **H5 玻璃拟态性能**：`backdrop-filter` 在低端安卓机频繁滚动场景有性能损耗；通过减少大范围模糊层、必要时降级优化
- **首版无原生推送**：采用站内通知 + 轮询；Flutter 阶段接入 APNs/FCM
- **短信/支付为外部依赖**：需持有对应资质或使用合规服务商，影响上线节奏
- **区块链存证为后续项**：首版以数据库存证为主，链上存证、智能合约分账列为暂缓能力
