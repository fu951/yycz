# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目愿景

游愿是一个以游客需求为起点的智慧文旅共创平台，将游客提出的玩法想法连接到景区资源、创作者方案和运营执行，形成“需求验证 → 项目落地 → 购票核销 → 评价与结算”的业务闭环。当前代码库以 Vue 3 H5/桌面式管理端和 FastAPI API 为主，产品与技术规划见 `.spec-workflow/steering/`。

## 架构总览

- `frontend/`：Vue 3 + TypeScript + Vite 单页应用。游客 H5、景区/创作者/运营方工作台和平台系统后台共用一套前端工程，通过 Vue Router 和角色守卫分区。
- `backend/`：Python FastAPI 服务。应用入口为 `backend/app/main.py`，API 统一挂在 `/api/v1`，SQLAlchemy ORM 负责数据访问，JWT 负责认证，上传文件由 `/uploads` 静态托管。
- 数据库：代码默认使用 `sqlite:///local.db`；通过 `backend/.env` 的 `DATABASE_URL` 可切换到 PostgreSQL。`backend/db/schema.sql` 与 `init.sql` 是 PostgreSQL SQL 脚本，不能将规划文档中的 PostgreSQL 说明当作当前默认配置。
- `backend/app/api/v1/router.py` 聚合认证、用户、景区、共创、项目、交易、创作者、运营方、平台管理、站点配置、社区和社交路由。
- `backend/app/models/` 按用户、景区、共创、项目、交易、结算、系统、社区、社交和风控划分 ORM 模型；`backend/app/schemas/` 提供 Pydantic 请求/响应模型。当前 `backend/app/services/` 只有初始化文件，业务逻辑主要仍在 API 模块中，修改时不要凭规划文档假定已存在 Service/Repository 层。
- 前后端通过 Axios REST 调用协作：前端默认 `VITE_API_BASE=/api/v1`，Vite 开发服务器把 `/api` 和 `/uploads` 代理到 `127.0.0.1:8000`。

## 模块结构图

```mermaid
graph TD
    A["根目录 游愿"] --> B["frontend"];
    A --> C["backend"];
    A --> D[".spec-workflow"];
    click B "./frontend/CLAUDE.md" "查看 frontend 模块文档"
    click C "./backend/CLAUDE.md" "查看 backend 模块文档"
    click D "./.spec-workflow/steering/structure.md" "查看规格与结构规划"
```

## 模块索引

| 模块 | 职责 | 入口/关键边界 | 文档 |
|---|---|---|---|
| `frontend/` | 游客端 H5、三类用户工作台和平台后台 | `src/main.ts`、`src/router/index.ts`、`src/api/index.ts` | [frontend/CLAUDE.md](frontend/CLAUDE.md) |
| `backend/` | REST API、认证/RBAC、业务模型、文件上传 | `app/main.py`、`app/api/v1/router.py` | [backend/CLAUDE.md](backend/CLAUDE.md) |
| `.spec-workflow/` | 产品、技术和目录结构规划 | `steering/product.md`、`tech.md`、`structure.md` | [structure.md](.spec-workflow/steering/structure.md) |

仓库根目录下的 `dsh-market/` 有独立的 README、`package.json` 和自己的测试/构建体系，内容是 DeepSeek Harness 插件市场；本次按独立项目边界未纳入游愿应用的启动命令和架构。若它实际属于同一交付物，需要单独补扫并建立独立模块文档。

## 运行与开发

以下命令均来自 README、`package.json` 或 CI 配置；后端命令中的 `venv/Scripts/` 是 README 使用的 Windows 路径，Linux/macOS 可在激活虚拟环境后使用 `python`/`pytest`。

### 后端

```bash
cd backend
python -m venv venv
venv/Scripts/pip install -r requirements.txt
venv/Scripts/python -m uvicorn app.main:app --reload --port 8000
```

启动后可访问 `http://127.0.0.1:8000/health`、`/docs`（`DEBUG=true` 时）和 `/redoc`。测试命令：

```bash
venv/Scripts/python -m pytest tests -v
# CI 中使用：pytest tests/ -v --cov=app --cov-report=xml
```

演示库可按 README 执行幂等种子脚本：

```bash
cd backend
python _seed_curated.py
```

脚本会写入 PostgreSQL 连接（脚本内有明确连接串），执行前必须确认当前数据库和环境变量，避免把演示数据写入错误的库。

### 前端

```bash
cd frontend
npm install
npm run dev
npm run build
npm run test
npm run test:coverage
npx vue-tsc -b
```

开发服务器默认是 `http://127.0.0.1:5173`。README 还记录了按场景运行的浏览器脚本，例如 `node scripts/e2e-mobile.cjs`、`node scripts/e2e-buy.cjs`、`node scripts/e2e-pc.cjs` 和 `node scripts/screenshot-all.cjs`；这些脚本不是 `package.json` 的 npm script，运行前需先启动前后端并确认脚本所需的浏览器/服务。

`frontend/package.json` 定义了 `dev`、`build`、`preview`、`test`、`test:coverage`、`test:ui`，没有定义 `lint`。CI 虽调用 `npx eslint`，但本次未发现项目级 ESLint 配置；不要把该 CI 步骤当成本地已验证的可用命令。

## 测试策略

- 后端测试在 `backend/tests/`，包含核心链路、完整功能链路和边界/越权场景。`conftest.py` 明确使用真实开发数据库连接的 FastAPI `TestClient`，测试会注册随机手机号并可能修改数据库，不是完全隔离的内存 fixture。
- 后端测试覆盖认证、实名认证、共创、项目、下单/支付/退款/核销、评价、通知、平台审核与权限边界等流程；购票接口要求用户先完成实名认证。
- 前端 Vitest 配置在 `frontend/vitest.config.ts`：`jsdom` 环境、全局 API、测试匹配 `src/**/*.{test,spec}.{js,ts}`，当前可见的项目测试位于 `src/components/__tests__/`。覆盖率使用 V8，配置了 80% 的 statements/branches/functions/lines 阈值。
- `.github/workflows/ci.yml` 声明前端类型检查、ESLint、构建，以及后端 Ruff、MyPy、pytest 覆盖率；本次未发现对应的前端 ESLint 配置或后端 `pyproject.toml`，CI 的实际可运行性仍需单独验证。

## 关键约定

- API 响应通常使用 `{code, message, data}`；前端 `src/api/http.ts` 会在 `code === 0` 时解包 `data`，并统一注入 `Authorization: Bearer <token>`。
- 认证使用 JWT access/refresh token。开发环境验证码固定为 `123456`；生产验证码发送/校验仍是待接入能力，不能将开发固定码用于生产。
- 前端路由边界：`/h5` 需要登录；`/console/scenic`、`/console/creator`、`/console/operator` 分别要求对应角色；`/system` 只允许 `platform`。无登录管理端跳转 `/pc-login`，角色不符进入 `/forbidden`。
- 后端权限通过 `get_current_user`/`require_roles` 依赖执行；新增管理或角色接口时必须同时检查路由守卫与后端 RBAC，不能只依赖前端隐藏入口。
- 购票前需要实名认证；订单、电子凭证、退款、核销和评价存在状态约束，相关修改应优先补充或运行 `test_edge_cases.py`。
- 上传接口限制扩展名、8 MB 大小和图片/PDF 魔数，文件落在 `backend/uploads/`；不要把上传目录或环境变量中的敏感信息提交到版本库。
- 前端视觉样式集中在 `src/style/`（tokens、glass、Fluent/H5 样式）和共享组件中；新增页面应复用现有 token、路由和 API 封装，而不是在页面中复制 HTTP 配置。
- 数据库 schema 变更需同时核对 ORM 模型、`backend/db` SQL 和 Alembic 状态。当前 `backend/alembic/` 未发现版本迁移文件，迁移流程尚未被本次扫描确认。
- 命名和目录约定以 `.spec-workflow/steering/structure.md` 为参考：Vue 组件/页面使用 PascalCase，后端模块使用 snake_case，前端内部别名为 `@/`。

## 编辑器与协作规则

本次未发现根级或模块级 `.cursor/`、`.cursorrules`、Copilot instructions、`AGENTS.md` 或项目级 `.editorconfig`。如后续新增这些规则，应在修改代码前优先读取并更新本文件的相关说明。

根 `.gitignore` 忽略环境变量、Python 缓存/虚拟环境、Node 依赖、构建产物、数据库临时文件、上传文件、IDE 文件和日志；初始化扫描另合并了通用的 `node_modules`、`.git`、构建产物、锁文件和二进制/媒体文件忽略规则。不要读取或记录被忽略的依赖内容。

## 未确认事项

- 当前运行环境到底应使用默认 SQLite 还是 `.env` 指定的 PostgreSQL，需要以运行时 `DATABASE_URL` 和目标环境为准。
- `backend/db/*.sql`、ORM 模型和 Alembic 目录之间的唯一迁移来源尚未确认；没有执行数据库迁移或全量测试验证。
- CI 中的 ESLint/Ruff/MyPy 步骤与现有配置是否在目标分支可用尚未验证。
- `dsh-market/` 是否是本项目交付范围尚未由根 README 明确说明，本次将其作为独立项目排除。

## 变更记录（Changelog）

- 初始化仓库指导文档：根据 README、构建/测试配置、CI、前后端入口、API/模型/测试目录和规格文档整理架构、命令、权限边界与未确认事项。
