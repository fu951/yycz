[根目录](../CLAUDE.md) > **backend**

# backend 模块指南

## 模块职责

`backend/` 是游愿平台的 FastAPI REST 服务，负责认证、RBAC、游客与管理端业务接口、SQLAlchemy 数据访问、文件上传及统一响应/异常处理。应用入口为 `app/main.py`，服务 API 前缀由配置指定为 `/api/v1`。

## 入口与启动

从 `backend/` 目录启动：

```bash
python -m venv venv
venv/Scripts/pip install -r requirements.txt
venv/Scripts/python -m uvicorn app.main:app --reload --port 8000
```

Linux/macOS 在激活虚拟环境后使用 `python -m uvicorn app.main:app --reload --port 8000`。健康检查为 `/health`；`DEBUG=true` 时 FastAPI 文档为 `/docs`、`/redoc`。

`app/main.py` 还负责 CORS、可选 slowapi 限流、`/uploads` 静态目录、上传文件类型/大小/魔数校验、统一参数校验错误和未处理异常响应。

## 对外接口

`app/api/v1/router.py` 聚合以下路由模块：

- `auth`：验证码注册/登录、密码登录、刷新令牌、当前用户。
- `user`：实名认证、通知、权益、个人创意和评价。
- `scenic`：景区公开信息、认证、资源、景区工作台、场次、订单和结算。
- `creation`：游客“我想玩”、支持/收藏/意向、评论。
- `project`：项目、方案、阶段、场次和更新日志。
- `trade`：订单、模拟支付、退款、发票、电子凭证核销和评价。
- `creator`/`operator`：机构认证、机会、项目和结算。
- `admin`、`admin_community`、`admin_social`：平台看板、审核、用户、订单退款、项目准入、结算、合同、存证、日志、通知、社区和社交管理。
- `site`：公开站点配置；`community`/`social`：社区帖子与评论、好友和私聊。

认证依赖在 `app/api/deps.py`：`get_current_user` 校验 Bearer JWT，`require_roles` 执行角色限制。新增私有接口必须同时明确认证依赖和角色边界。

## 关键依赖与配置

依赖锁定在 `requirements.txt`，主要包括 FastAPI/Uvicorn、SQLAlchemy 2、Alembic、Pydantic Settings、python-jose、passlib/bcrypt、pytest、httpx 和 slowapi。

`app/core/config.py` 从 `backend/.env` 读取配置，重要项为：

- `DATABASE_URL`：默认 `sqlite:///local.db`，也支持环境变量切换到 PostgreSQL。
- `SECRET_KEY`、`ALGORITHM`、access/refresh 过期时间：JWT 配置。
- `API_V1_PREFIX`：默认为 `/api/v1`。
- `DEBUG`：控制开发文档、固定验证码和开发 CORS 行为。

开发环境验证码在 `app/api/v1/auth.py` 固定为 `123456`；生产短信接入仍未实现。不要提交 `.env` 或使用其中的真实连接凭据。

## 数据模型

`app/models/__init__.py` 统一导出模型，按业务域分布在 `models/user.py`、`scenic.py`、`creation.py`、`project.py`、`trade.py`、`settlement.py`、`system.py`、`community.py`、`social.py`、`moderation.py`。核心关系覆盖用户/角色、景区资源、游客创意、项目方案与场次、订单/票/支付/退款/评价、合同/结算/分账、审核/日志/存证、通知/权益、社区和好友消息。

`db/schema.sql` 与 `db/init.sql` 是 PostgreSQL 首版 schema 脚本；`app/core/database.py` 对 SQLite 开启 WAL 和外键。`alembic.ini` 指向 `alembic/`，本次未发现 `alembic/versions/` 迁移文件。修改表结构时必须先确认实际部署数据库和迁移策略，不要只改 SQL 或只改 ORM。

`_seed_curated.py` 是面向 PostgreSQL 的幂等演示数据脚本，覆盖演示账号、景区、共创、项目、交易、结算、存证、社区和社交数据；运行前确认连接目标。

## 测试与质量

测试位于 `tests/`：`test_core_flow.py` 验证核心闭环，`test_full_flow.py` 验证更完整的功能域，`test_edge_cases.py` 验证越权、状态机、超卖、重复支付、退款和评价约束。`conftest.py` 使用 FastAPI `TestClient` 连接实际配置的开发数据库，并生成随机测试手机号。

```bash
venv/Scripts/python -m pytest tests -v
# CI 覆盖率写法
pytest tests/ -v --cov=app --cov-report=xml
```

CI 还声明运行 Ruff 和 MyPy，但项目中未发现 `pyproject.toml` 或其他对应配置；运行前应确认工具版本和规则来源。

## 常见问题（FAQ）

- **为什么规划文档写 PostgreSQL 而本地默认 SQLite？** 当前代码默认值是 SQLite，环境变量可以覆盖；SQL 脚本和种子脚本面向 PostgreSQL，三者不能混用而不检查配置。
- **测试会不会污染数据库？** 会有这种风险。fixture 明确写着使用真实开发库，测试会注册用户、下单并修改状态，运行前应使用专用测试库或备份。
- **为什么普通游客不能购票？** 订单接口有实名认证前置条件；相关行为由 `test_full_flow.py` 和边界测试覆盖。
- **为什么看不到 Service 层？** `app/services/` 当前只有初始化文件，实际业务主要在各 API 模块；重构时应以当前实现为准，避免凭规划文档引入错误的依赖方向。

## 相关文件清单

- `app/main.py`：FastAPI 应用、上传和全局中间件。
- `app/core/config.py`、`database.py`、`security.py`、`cache.py`、`idcard.py`：配置、数据库、JWT/密码、用户缓存和实名校验。
- `app/api/deps.py`、`app/api/v1/router.py`：认证依赖和 API 聚合。
- `app/models/`、`app/schemas/`：ORM 与 Pydantic 模型。
- `tests/`：集成和边界测试。
- `db/`、`alembic/`：schema 脚本和迁移配置。

## 变更记录（Changelog）

- 初始化后端模块文档：依据当前入口、路由聚合、配置、模型、测试和数据库文件整理；未执行迁移或全量测试。
