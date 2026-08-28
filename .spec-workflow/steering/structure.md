# 项目结构：游愿 · 智慧文旅共识平台

## 目录组织（Directory Organization）

```
游愿成真/
├── frontend/                    # H5 前端 (Vue 3 + Vite + TS)
│   ├── src/
│   │   ├── api/                 # 接口层（按业务域拆分，Axios 封装）
│   │   ├── assets/              # 静态资源（图片、图标）
│   │   ├── components/          # 通用组件
│   │   │   ├── common/          # 基础组件（GlassButton、GlassCard…）
│   │   │   └── business/        # 业务组件（创意卡片、项目卡片…）
│   │   ├── design-system/       # 玻璃拟态设计系统
│   │   │   ├── tokens.css       # Design Tokens（CSS 变量）
│   │   │   ├── glass.css        # 毛玻璃原子类
│   │   │   └── theme-dark.css   # 深色主题令牌
│   │   ├── layouts/             # 布局（游客端布局、后台布局…）
│   │   ├── router/              # 路由（含角色守卫）
│   │   ├── stores/              # Pinia（auth、user、project…）
│   │   ├── types/               # TS 类型定义（与后端模型对齐）
│   │   ├── utils/               # 工具函数
│   │   └── views/               # 页面（按角色分目录）
│   │       ├── tourist/         # 游客端页面
│   │       ├── scenic/          # 景区端页面
│   │       ├── creator/         # 创作者端页面
│   │       ├── operator/        # 运营方端页面
│   │       └── admin/           # 平台管理后台
│   ├── public/                  # 静态资源（index.html 引用）
│   ├── .env.development         # 开发环境变量
│   ├── .env.production          # 生产环境变量
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
│
├── backend/                     # 后端 (Python 3.12 + FastAPI)
│   ├── app/
│   │   ├── api/                 # 路由层（REST 控制器）
│   │   │   ├── v1/
│   │   │   │   ├── auth.py
│   │   │   │   ├── users.py
│   │   │   │   ├── scenic.py
│   │   │   │   ├── creation.py
│   │   │   │   ├── project.py
│   │   │   │   ├── trade.py
│   │   │   │   ├── settlement.py
│   │   │   │   ├── audit.py
│   │   │   │   └── evidence.py
│   │   │   └── deps.py          # 依赖注入（当前用户、权限）
│   │   ├── core/                # 核心配置
│   │   │   ├── config.py        # 配置（Pydantic Settings）
│   │   │   ├── security.py      # JWT、密码、验证码
│   │   │   └── database.py      # SQLAlchemy 引擎/会话
│   │   ├── models/              # ORM 模型（SQLAlchemy）
│   │   │   ├── user.py
│   │   │   ├── scenic.py
│   │   │   ├── creation.py
│   │   │   ├── project.py
│   │   │   ├── trade.py
│   │   │   ├── settlement.py
│   │   │   └── evidence.py
│   │   ├── schemas/             # Pydantic 模型
│   │   ├── services/            # 业务逻辑层
│   │   ├── utils/               # 工具函数
│   │   └── main.py              # 应用入口
│   ├── alembic/                 # 数据库迁移
│   │   └── versions/
│   ├── tests/                   # pytest 测试
│   ├── .env.example
│   ├── requirements.txt
│   └── pyproject.toml
│
├── docs/                        # 项目文档（PRD、接口文档、运维）
├── .spec-workflow/              # 规格工作流（steering/specs/templates）
└── README.md
```

## 命名规范（Naming Conventions）

### 文件
| 类型 | 规范 | 示例 |
|---|---|---|
| Vue 组件 | PascalCase | `GlassCard.vue` |
| 页面 | PascalCase（对应路由名） | `ProjectDetail.vue` |
| 前端非组件模块 | camelCase | `useAuth.ts`、`httpClient.ts` |
| 后端模块 | snake_case | `auth.py`、`creation.py` |
| 后端类 | PascalCase | `UserService`、`OrderRepo` |
| 后端函数 | snake_case | `create_order()` |
| 测试 | 与源文件同名 + `_test` | `test_trade.py` |
| 数据库表/字段 | snake_case | `project_stage`、`created_at` |

### 代码
| 类型 | 规范 | 示例 |
|---|---|---|
| TS 类/类型/接口 | PascalCase | `interface Project` |
| TS 函数/变量 | camelCase | `fetchProjects()` |
| CSS 变量（令牌） | `--kebab-case` | `--glass-blur` |
| CSS 类 | kebab-case | `.glass-card` |
| 环境变量 | UPPER_SNAKE_CASE | `DATABASE_URL` |

## 导入模式（Import Patterns）

### 导入顺序
1. 外部依赖（vue、pinia、axios…）
2. 项目内部模块（`@/api`、`@/stores`…）
3. 相对导入（`../components/...`）
4. 样式导入（`.scss`、`.css`）

### 路径别名
- 前端：`@/` → `frontend/src/`；`@design/` → `frontend/src/design-system/`
- 后端：包内相对导入；`app.*` 风格绝对导入

## 代码结构模式（Code Structure Patterns）

### Vue 组件组织（`<script setup>`）
```
1. imports
2. props / emits（defineProps、defineEmits）
3. composables / store 引用
4. 响应式状态
5. 计算属性
6. 生命周期与监听
7. 方法
```

### 后端 Service 组织
```
1. 输入校验（由 Pydantic 完成，Service 内防御性校验）
2. 权限/业务规则检查
3. 核心逻辑（尽量无副作用）
4. 持久化与事务提交
5. 统一错误抛出自定义异常（由全局异常处理转响应）
```

### 原则
- **单一职责**：一个文件一个清晰目的；Service 不写 SQL 细节，Repository 不写业务规则
- **依赖方向**：Router → Service → Repository；禁止反向
- **可测试性**：Service 依赖注入，便于 mock Repository

## 模块边界（Module Boundaries）

```
frontend (Vue H5)  ──HTTP/REST──▶  backend (FastAPI)
                                     │ SQLAlchemy
                                     ▼
                              PostgreSQL 16
```

- **前端角色边界**：游客/景区/创作者/运营/管理 各自视图目录与路由守卫隔离；共享组件与设计系统放公共层
- **后端业务域边界**：auth/user 为公共域；scenic/creation/project/trade/settlement/audit 按域隔离，域间通过 Service 调用，禁止跨域直查表
- **存证边界**：所有关键写操作经 `evidence` 域记录，业务域不直接写存证表
- **平台规则边界**：审核/风控规则收敛在 `audit` 域，其他域只发起审核请求

## 代码大小指南（Code Size Guidelines）

- **单文件**：≤ 500 行；超过则拆组件/模块
- **函数/方法**：≤ 60 行；超过拆分子函数
- **Vue 组件**：模板+逻辑超 400 行时拆分
- **嵌套深度**：≤ 3 层；深逻辑提取为方法

## 文档标准（Documentation Standards）

- 公开 API 必须有类型与用途说明（FastAPI 自动生成 OpenAPI 文档）
- 复杂业务逻辑需行内注释说明"为什么"，而非描述"做什么"
- 每个业务域 `service` 有 docstring；关键表字段有 COMMENT
- 环境变量变更同步更新 `.env.example`
- 数据库 schema 变更一律通过 Alembic 迁移并写注释
- 主要模块（design-system、api 封装、支付、结算）提供 README
