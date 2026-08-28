-- ============================================================================
-- 游愿 · 智慧文旅共识平台 — 数据库首版 Schema (PostgreSQL 16)
-- 覆盖 MVP 核心域：认证/用户、景区、共创、项目、交易、合同结算、审核风控、存证、通知权益
-- 约定：BIGSERIAL 主键、timestamptz 时间戳、snake_case、关键表/字段带注释
-- ============================================================================

BEGIN;

-- ----------------------------------------------------------------------------
-- 域一：用户与角色
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS users (
    id              BIGSERIAL PRIMARY KEY,
    phone           VARCHAR(20)  NOT NULL UNIQUE,          -- 手机号（登录账号）
    password_hash   VARCHAR(255),                          -- 密码哈希（可选，首版以验证码登录为主）
    nickname        VARCHAR(64)  DEFAULT '游客',
    avatar_url      VARCHAR(512),
    real_name       VARCHAR(64),                           -- 实名（加密存储）
    id_card_no      VARCHAR(128),                          -- 身份证号（加密存储）
    real_name_verified BOOLEAN   NOT NULL DEFAULT FALSE,   -- 是否已实名认证
    status          SMALLINT     NOT NULL DEFAULT 1,       -- 1正常 0禁用
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ  NOT NULL DEFAULT now()
);
COMMENT ON TABLE users IS '平台用户（游客/景区/创作者/运营方/平台均在此表，多角色经 user_roles 区分）';

CREATE TABLE IF NOT EXISTS roles (
    id          SMALLSERIAL PRIMARY KEY,
    code        VARCHAR(32) NOT NULL UNIQUE,               -- tourist/scenic/creator/operator/platform
    name        VARCHAR(64) NOT NULL
);
COMMENT ON TABLE roles IS '角色字典';
INSERT INTO roles (code, name) VALUES
    ('tourist', '游客'), ('scenic', '景区'), ('creator', '创作者'),
    ('operator', '运营方'), ('platform', '平台管理')
ON CONFLICT (code) DO NOTHING;

CREATE TABLE IF NOT EXISTS user_roles (
    user_id     BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role_id     SMALLINT NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, role_id)
);
COMMENT ON TABLE user_roles IS '用户-角色关联（一个账号可拥有多角色工作台）';
CREATE INDEX IF NOT EXISTS idx_user_roles_role ON user_roles(role_id);

CREATE TABLE IF NOT EXISTS attachments (
    id          BIGSERIAL PRIMARY KEY,
    uploader_id BIGINT REFERENCES users(id),
    biz_type    VARCHAR(32),                                -- 业务类型（景认证/创意/方案/项目…）
    biz_id      BIGINT,
    url         VARCHAR(512) NOT NULL,
    file_name   VARCHAR(255),
    mime_type   VARCHAR(128),
    size_bytes  BIGINT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE attachments IS '附件/素材（图片、音视频、资质文件等）';
CREATE INDEX IF NOT EXISTS idx_attachments_biz ON attachments(biz_type, biz_id);

-- ----------------------------------------------------------------------------
-- 域二：景区
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS scenic_areas (
    id              BIGSERIAL PRIMARY KEY,
    admin_user_id   BIGINT REFERENCES users(id),            -- 景区管理账号
    name            VARCHAR(128) NOT NULL,
    province        VARCHAR(32), city VARCHAR(32), district VARCHAR(32),
    address         VARCHAR(255),
    description     TEXT,
    cover_url       VARCHAR(512),
    business_hours  VARCHAR(128),                            -- 开放时间
    ticket_info     TEXT,                                    -- 门票与交通
    map_url         VARCHAR(512),
    lng             NUMERIC(10,6), lat NUMERIC(10,6),        -- 定位
    cert_status     SMALLINT NOT NULL DEFAULT 0,             -- 0未认证 1审核中 2已认证 3已驳回
    status          SMALLINT NOT NULL DEFAULT 1,             -- 1上线 0下线
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE scenic_areas IS '景区（独立主页）';
CREATE INDEX IF NOT EXISTS idx_scenic_cert ON scenic_areas(cert_status);

CREATE TABLE IF NOT EXISTS scenic_auth_materials (
    id                  BIGSERIAL PRIMARY KEY,
    scenic_area_id      BIGINT NOT NULL REFERENCES scenic_areas(id) ON DELETE CASCADE,
    business_license_url VARCHAR(512),                       -- 营业执照
    qualification_url   VARCHAR(512),                        -- 经营/管理资质
    authorization_file_url VARCHAR(512),                     -- 授权文件
    bank_account        VARCHAR(128),                        -- 收款账户
    contract_subject    VARCHAR(128),                        -- 合同主体
    agent_name          VARCHAR(64),                         -- 经办人
    review_status       SMALLINT NOT NULL DEFAULT 0,         -- 0待审核 1通过 2驳回
    reviewer_id         BIGINT REFERENCES users(id),
    review_comment      VARCHAR(512),
    reviewed_at         TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE scenic_auth_materials IS '景区认证材料';

CREATE TABLE IF NOT EXISTS scenic_resources (
    id              BIGSERIAL PRIMARY KEY,
    scenic_area_id  BIGINT NOT NULL REFERENCES scenic_areas(id) ON DELETE CASCADE,
    name            VARCHAR(128) NOT NULL,
    res_type        VARCHAR(32) NOT NULL,                   -- venue场地/story文化故事/ip角色/material素材/actor演员/merchant商户/prop设备/transport交通/event档期
    description     TEXT,
    rights_owner    VARCHAR(128),                            -- 权利主体
    usage_scope     TEXT,                                    -- 使用范围
    open_start      DATE, open_end DATE,                     -- 开放期限
    price           NUMERIC(12,2),                           -- 价格或合作条件
    capacity        INT,                                     -- 容量和限制
    restrictions    VARCHAR(512),
    safety_requirements VARCHAR(512),
    images          JSONB DEFAULT '[]',
    status          SMALLINT NOT NULL DEFAULT 1,             -- 1可用 0停用
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE scenic_resources IS '景区可开放资源（场地/文化/IP/素材/演员/商户/设备等）';
CREATE INDEX IF NOT EXISTS idx_scenic_res_scenic ON scenic_resources(scenic_area_id);

-- ----------------------------------------------------------------------------
-- 域三：共创（游客想法 → 支持验证 → 景区认领 → 方案征集）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS creations (
    id              BIGSERIAL PRIMARY KEY,
    user_id         BIGINT NOT NULL REFERENCES users(id),
    scenic_area_id  BIGINT REFERENCES scenic_areas(id),      -- 期望景区
    title           VARCHAR(128) NOT NULL,
    content         TEXT NOT NULL,                           -- 想玩什么
    exp_type        VARCHAR(32),                             -- 玩法类型（亲子/夜游/NPC/沉浸演艺/研学/户外/情侣/团队/非遗/文创市集）
    with_whom       VARCHAR(32),                             -- 和谁一起
    price_min       NUMERIC(12,2), price_max NUMERIC(12,2),  -- 可接受价格区间
    duration_min    INT,                                     -- 希望体验多久（分钟）
    expect_date     DATE,                                    -- 期望参与时间
    reference_urls  JSONB DEFAULT '[]',                      -- 参考案例/图片
    internal_test_willing    BOOLEAN DEFAULT FALSE,          -- 是否愿参加内测
    refundable_deposit_willing BOOLEAN DEFAULT FALSE,        -- 是否愿支付可退款意向金
    be_representative_willing BOOLEAN DEFAULT FALSE,         -- 是否申请成为共创代表
    ai_summary      TEXT,                                    -- AI 辅助整理的标准需求（须用户确认）
    is_confirmed    BOOLEAN NOT NULL DEFAULT FALSE,          -- 用户是否已确认发布
    status          VARCHAR(32) NOT NULL DEFAULT 'idea',     -- idea想法征集/validating需求验证/scenic_review景区评估/design方案设计/develop筹备开发/beta内测试玩/operating正式运营/review复盘/paused暂停/ended结束/rejected未通过
    support_count   INT NOT NULL DEFAULT 0,
    intention_count INT NOT NULL DEFAULT 0,                  -- 意向预约人数
    deposit_count   INT NOT NULL DEFAULT 0,                  -- 意向金人数
    view_count      INT NOT NULL DEFAULT 0,
    reject_reason   VARCHAR(512),                            -- 未通过原因
    claimed_scenic_id BIGINT REFERENCES scenic_areas(id),     -- 认领景区
    audit_status    SMALLINT NOT NULL DEFAULT 0,             -- 0待审核 1通过 2驳回
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE creations IS '游客创意（发布"我想玩"）';
CREATE INDEX IF NOT EXISTS idx_creations_user ON creations(user_id);
CREATE INDEX IF NOT EXISTS idx_creations_status ON creations(status);
CREATE INDEX IF NOT EXISTS idx_creations_scenic ON creations(scenic_area_id);

CREATE TABLE IF NOT EXISTS creation_supports (
    id          BIGSERIAL PRIMARY KEY,
    creation_id BIGINT NOT NULL REFERENCES creations(id) ON DELETE CASCADE,
    user_id     BIGINT NOT NULL REFERENCES users(id),
    sup_type    SMALLINT NOT NULL DEFAULT 1,                -- 1支持 2收藏 3意向预约 4可退款意向金 5内测报名
    amount      NUMERIC(12,2),                              -- 意向金金额（type=4）
    status      SMALLINT NOT NULL DEFAULT 1,                -- 1有效 0取消
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (creation_id, user_id, sup_type)
);
COMMENT ON TABLE creation_supports IS '共创支持/意向记录（需求分级验证）';
CREATE INDEX IF NOT EXISTS idx_creation_supports_creation ON creation_supports(creation_id);

CREATE TABLE IF NOT EXISTS creation_comments (
    id          BIGSERIAL PRIMARY KEY,
    creation_id BIGINT NOT NULL REFERENCES creations(id) ON DELETE CASCADE,
    user_id     BIGINT NOT NULL REFERENCES users(id),
    parent_id   BIGINT REFERENCES creation_comments(id),
    content     TEXT NOT NULL,
    audit_status SMALLINT NOT NULL DEFAULT 0,               -- 0待审核 1通过 2驳回
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE creation_comments IS '创意评论（含补充建议）';
CREATE INDEX IF NOT EXISTS idx_creation_comments_creation ON creation_comments(creation_id);

-- ----------------------------------------------------------------------------
-- 域四：项目（方案征集 → 场次 → 准入 → 运营）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS projects (
    id              BIGSERIAL PRIMARY KEY,
    creation_id     BIGINT REFERENCES creations(id),
    title           VARCHAR(128) NOT NULL,
    description     TEXT,
    scenic_area_id  BIGINT REFERENCES scenic_areas(id),      -- 目标景区
    creator_id      BIGINT REFERENCES users(id),             -- 创作者
    operator_id     BIGINT REFERENCES users(id),             -- 运营方
    target_users    VARCHAR(255),                            -- 目标游客
    price           NUMERIC(12,2),                           -- 预计价格
    expected_launch DATE,                                    -- 预计上线
    status          VARCHAR(32) NOT NULL DEFAULT 'design',   -- 与 creations.status 对齐的阶段
    admission_checklist JSONB DEFAULT '{}',                  -- 项目准入表（12项布尔确认）
    admission_passed BOOLEAN NOT NULL DEFAULT FALSE,         -- 是否通过准入
    test_plan       TEXT,                                    -- 测试计划
    revenue_share_principle TEXT,                            -- 收益共享原则
    risk_refund_desc TEXT,                                   -- 风险与退款说明
    update_log      TEXT,                                    -- 项目更新日志
    audit_status    SMALLINT NOT NULL DEFAULT 0,             -- 0待审核 1通过 2驳回
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE projects IS '共创项目（创意落地为正式产品）';
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status);
CREATE INDEX IF NOT EXISTS idx_projects_scenic ON projects(scenic_area_id);

CREATE TABLE IF NOT EXISTS project_stages (
    id          BIGSERIAL PRIMARY KEY,
    project_id  BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    from_status VARCHAR(32),
    to_status   VARCHAR(32) NOT NULL,
    operator_id BIGINT REFERENCES users(id),
    comment     VARCHAR(512),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE project_stages IS '项目阶段流转记录';
CREATE INDEX IF NOT EXISTS idx_project_stages_project ON project_stages(project_id);

CREATE TABLE IF NOT EXISTS project_plans (
    id              BIGSERIAL PRIMARY KEY,
    project_id      BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    creator_id      BIGINT NOT NULL REFERENCES users(id),
    title           VARCHAR(128) NOT NULL,
    experience_flow TEXT,                                   -- 体验流程
    script          TEXT,                                   -- 剧本/样稿
    team_resume     TEXT,                                   -- 团队履历
    dev_cycle       VARCHAR(64),                            -- 开发周期
    cost_budget     TEXT,                                   -- 成本预算
    revenue_suggestion TEXT,                                -- 收益建议
    ip_declaration  TEXT,                                   -- 知识产权声明
    risk_desc       TEXT,                                   -- 风险说明
    review_status   SMALLINT NOT NULL DEFAULT 0,            -- 0待审核 1通过 2驳回
    review_comment  VARCHAR(512),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE project_plans IS '创作者提交的项目方案';

CREATE TABLE IF NOT EXISTS project_sessions (
    id          BIGSERIAL PRIMARY KEY,
    project_id  BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    session_date DATE NOT NULL,
    start_time  TIME NOT NULL, end_time TIME NOT NULL,
    capacity    INT NOT NULL DEFAULT 0,
    remaining   INT NOT NULL DEFAULT 0,
    price       NUMERIC(12,2) NOT NULL DEFAULT 0,
    status      SMALLINT NOT NULL DEFAULT 1,                -- 1可售 2已满 3停运
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE project_sessions IS '项目场次（可售库存）';
CREATE INDEX IF NOT EXISTS idx_sessions_project ON project_sessions(project_id, session_date);

-- ----------------------------------------------------------------------------
-- 域五：交易（预约/订单/票/支付/退款/评价）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS orders (
    id              BIGSERIAL PRIMARY KEY,
    order_no        VARCHAR(32) NOT NULL UNIQUE,
    user_id         BIGINT NOT NULL REFERENCES users(id),
    project_id      BIGINT REFERENCES projects(id),
    session_id      BIGINT REFERENCES project_sessions(id),
    quantity        INT NOT NULL DEFAULT 1,
    unit_price      NUMERIC(12,2) NOT NULL DEFAULT 0,
    amount          NUMERIC(12,2) NOT NULL DEFAULT 0,       -- 总价
    discount_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
    payable_amount  NUMERIC(12,2) NOT NULL DEFAULT 0,
    status          SMALLINT NOT NULL DEFAULT 0,            -- 0待支付 1已支付 2已核销 3已取消 4已退款 5部分退款
    pay_method      VARCHAR(32),
    paid_at         TIMESTAMPTZ,
    voucher_ids     JSONB DEFAULT '[]',
    invoice_status  SMALLINT NOT NULL DEFAULT 0,             -- 0未申请 1已申请 2已开票
    invoice_no      VARCHAR(32),
    invoice_title   VARCHAR(255),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE orders IS '订单（预约购票）';
CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);

CREATE TABLE IF NOT EXISTS order_tickets (
    id          BIGSERIAL PRIMARY KEY,
    ticket_no   VARCHAR(32) NOT NULL UNIQUE,                -- 电子凭证/核销码
    order_id    BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    user_id     BIGINT NOT NULL REFERENCES users(id),
    session_id  BIGINT REFERENCES project_sessions(id),
    holder_name VARCHAR(64),                                -- 实名信息
    status      SMALLINT NOT NULL DEFAULT 0,                -- 0未使用 1已核销 2已退款
    qr_code     VARCHAR(128),
    used_at     TIMESTAMPTZ,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE order_tickets IS '电子票/核销凭证';
CREATE INDEX IF NOT EXISTS idx_tickets_order ON order_tickets(order_id);

CREATE TABLE IF NOT EXISTS payments (
    id              BIGSERIAL PRIMARY KEY,
    order_id        BIGINT NOT NULL REFERENCES orders(id),
    pay_channel     VARCHAR(32) NOT NULL,                   -- wechat/alipay
    transaction_no  VARCHAR(64),                            -- 渠道流水号
    amount          NUMERIC(12,2) NOT NULL,
    status          SMALLINT NOT NULL DEFAULT 0,            -- 0待支付 1成功 2失败
    paid_at         TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE payments IS '支付记录（走持牌渠道）';
CREATE INDEX IF NOT EXISTS idx_payments_order ON payments(order_id);

CREATE TABLE IF NOT EXISTS refunds (
    id          BIGSERIAL PRIMARY KEY,
    refund_no   VARCHAR(32) NOT NULL UNIQUE,
    order_id    BIGINT NOT NULL REFERENCES orders(id),
    amount      NUMERIC(12,2) NOT NULL,
    reason      VARCHAR(512),
    status      SMALLINT NOT NULL DEFAULT 0,                -- 0待处理 1成功 2驳回
    handled_by  BIGINT REFERENCES users(id),
    refunded_at TIMESTAMPTZ,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE refunds IS '退款记录';

CREATE TABLE IF NOT EXISTS reviews (
    id            BIGSERIAL PRIMARY KEY,
    user_id       BIGINT NOT NULL REFERENCES users(id),
    order_id      BIGINT NOT NULL REFERENCES orders(id),    -- 关联真实订单防虚假评价
    project_id    BIGINT REFERENCES projects(id),
    fun_score     SMALLINT, service_score SMALLINT,
    actor_score   SMALLINT, price_score SMALLINT, safety_score SMALLINT,
    recommend     BOOLEAN,
    improvement   VARCHAR(512),
    audit_status  SMALLINT NOT NULL DEFAULT 0,              -- 0待审核 1通过 2驳回
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, order_id)
);
COMMENT ON TABLE reviews IS '体验评价（关联真实订单）';
CREATE INDEX IF NOT EXISTS idx_reviews_project ON reviews(project_id);

-- ----------------------------------------------------------------------------
-- 域六：合同与结算
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS contracts (
    id          BIGSERIAL PRIMARY KEY,
    contract_no VARCHAR(32) NOT NULL UNIQUE,
    project_id  BIGINT REFERENCES projects(id),
    contract_type VARCHAR(32),                              -- 项目合同/授权合同/劳务合同
    parties     JSONB NOT NULL DEFAULT '[]',                -- 合同主体
    content     TEXT,
    status      SMALLINT NOT NULL DEFAULT 0,                -- 0草拟 1签署中 2已签署 3已履约 4争议 5终止
    version     INT NOT NULL DEFAULT 1,
    signed_at   TIMESTAMPTZ,
    expire_at   DATE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE contracts IS '合同与授权（含电子签署状态）';
CREATE INDEX IF NOT EXISTS idx_contracts_project ON contracts(project_id);

CREATE TABLE IF NOT EXISTS settlements (
    id          BIGSERIAL PRIMARY KEY,
    settlement_no VARCHAR(32) NOT NULL UNIQUE,
    project_id  BIGINT REFERENCES projects(id),
    session_id  BIGINT REFERENCES project_sessions(id),
    income_amount   NUMERIC(12,2) NOT NULL DEFAULT 0,       -- 收入
    refund_amount   NUMERIC(12,2) NOT NULL DEFAULT 0,
    cost_amount     NUMERIC(12,2) NOT NULL DEFAULT 0,
    gross_profit    NUMERIC(12,2) NOT NULL DEFAULT 0,       -- 单场毛利
    status      SMALLINT NOT NULL DEFAULT 0,                -- 0待确认 1已确认 2已结算
    confirm_user_id BIGINT REFERENCES users(id),
    detail      JSONB DEFAULT '{}',                         -- 分账明细快照
    settled_at  TIMESTAMPTZ,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE settlements IS '结算单（收入/退款/成本/毛利/分账）';
CREATE INDEX IF NOT EXISTS idx_settlements_project ON settlements(project_id);

CREATE TABLE IF NOT EXISTS settlement_records (
    id          BIGSERIAL PRIMARY KEY,
    settlement_id BIGINT NOT NULL REFERENCES settlements(id) ON DELETE CASCADE,
    user_id     BIGINT REFERENCES users(id),
    role        VARCHAR(32),                                -- 游客/景区/创作者/运营方/平台
    amount      NUMERIC(12,2) NOT NULL DEFAULT 0,
    tax_amount  NUMERIC(12,2) NOT NULL DEFAULT 0,
    status      SMALLINT NOT NULL DEFAULT 0,                -- 0待结算 1已结算 2异常
    invoice_required BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE settlement_records IS '结算明细（参与方依法结算）';
CREATE INDEX IF NOT EXISTS idx_settle_records_settle ON settlement_records(settlement_id);

-- ----------------------------------------------------------------------------
-- 域七：审核、风控、操作日志、存证
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS audit_records (
    id          BIGSERIAL PRIMARY KEY,
    target_type VARCHAR(32) NOT NULL,                       -- scenic_auth/creation/project_plan/project/comment/review/contract
    target_id   BIGINT NOT NULL,
    action      VARCHAR(32) NOT NULL,                       -- submit/approve/reject
    reviewer_id BIGINT REFERENCES users(id),
    result      SMALLINT,                                   -- 1通过 2驳回
    comment     VARCHAR(512),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE audit_records IS '审核操作记录（景区认证/方案/项目/内容等）';
CREATE INDEX IF NOT EXISTS idx_audit_target ON audit_records(target_type, target_id);

CREATE TABLE IF NOT EXISTS operation_logs (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT REFERENCES users(id),
    module      VARCHAR(32) NOT NULL,
    action      VARCHAR(64) NOT NULL,
    target_type VARCHAR(32), target_id BIGINT,
    detail      JSONB DEFAULT '{}',
    ip          VARCHAR(64),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE operation_logs IS '操作日志（数据访问权限与操作留痕）';
CREATE INDEX IF NOT EXISTS idx_op_logs_user ON operation_logs(user_id, created_at);

CREATE TABLE IF NOT EXISTS evidence_records (
    id          BIGSERIAL PRIMARY KEY,
    evidence_no VARCHAR(32) NOT NULL UNIQUE,                -- 凭证编号
    target_type VARCHAR(32) NOT NULL,                       -- contract/auth/plan/settlement
    target_id   BIGINT NOT NULL,
    content_hash VARCHAR(128),                              -- 内容摘要哈希
    content_json JSONB DEFAULT '{}',                        -- 关键内容摘要
    operator_id BIGINT REFERENCES users(id),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE evidence_records IS '关键操作存证（权属/授权/合同/结算，首版数据库存证，链上存证后续演进）';
CREATE INDEX IF NOT EXISTS idx_evidence_target ON evidence_records(target_type, target_id);

-- ----------------------------------------------------------------------------
-- 域八：通知与权益
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS notifications (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    notif_type  VARCHAR(32) NOT NULL,                       -- project/order/audit/system
    title       VARCHAR(128) NOT NULL,
    content     TEXT,
    link        VARCHAR(512),
    is_read     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE notifications IS '站内消息通知（项目/订单/审核/系统）';
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, is_read);

CREATE TABLE IF NOT EXISTS user_benefits (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    benefit_type VARCHAR(32) NOT NULL,                      -- creation_adopted创意采用/beta_ticket内测资格/voucher体验券/creation_reward创意奖励/project_bonus项目奖金/honor署名荣誉
    title       VARCHAR(128) NOT NULL,
    amount      NUMERIC(12,2) NOT NULL DEFAULT 0,
    status      SMALLINT NOT NULL DEFAULT 1,                -- 1可用 2已使用 3已过期 4已发放
    valid_until DATE,
    issued_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE user_benefits IS '游客贡献权益（固定奖金/体验券/文创礼品/署名荣誉，不包装成收益权）';
CREATE INDEX IF NOT EXISTS idx_benefits_user ON user_benefits(user_id);

-- 通用 updated_at 触发器函数
CREATE OR REPLACE FUNCTION set_updated_at() RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DO $$
DECLARE t TEXT;
BEGIN
    FOREACH t IN ARRAY ARRAY['users','scenic_areas','creations','projects','orders'] LOOP
        EXECUTE format('CREATE TRIGGER trg_%s_updated BEFORE UPDATE ON %I FOR EACH ROW EXECUTE FUNCTION set_updated_at()', t, t);
    END LOOP;
END;
$$;

-- ----------------------------------------------------------------------------
-- 域九：社区（游客讨论广场）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS community_posts (
    id          BIGSERIAL PRIMARY KEY,
    user_id     BIGINT NOT NULL REFERENCES users(id),
    title       VARCHAR(128) NOT NULL,
    content     TEXT NOT NULL,
    category    VARCHAR(32),                                 -- 闲聊/游记攻略/组队约伴/求助问答/体验分享/官方公告
    image_url   VARCHAR(512),
    like_count  INT NOT NULL DEFAULT 0,
    comment_count INT NOT NULL DEFAULT 0,
    is_pinned   BOOLEAN NOT NULL DEFAULT FALSE,
    status      SMALLINT NOT NULL DEFAULT 1,                 -- 1 展示 0 隐藏
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE community_posts IS '社区讨论帖子（游客端第一个 Tab）';
CREATE INDEX IF NOT EXISTS idx_community_posts_created ON community_posts(created_at DESC);

CREATE TABLE IF NOT EXISTS community_likes (
    id          BIGSERIAL PRIMARY KEY,
    post_id     BIGINT NOT NULL REFERENCES community_posts(id) ON DELETE CASCADE,
    user_id     BIGINT NOT NULL REFERENCES users(id),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (post_id, user_id)
);
COMMENT ON TABLE community_likes IS '社区帖子点赞';

CREATE TABLE IF NOT EXISTS community_comments (
    id          BIGSERIAL PRIMARY KEY,
    post_id     BIGINT NOT NULL REFERENCES community_posts(id) ON DELETE CASCADE,
    user_id     BIGINT NOT NULL REFERENCES users(id),
    parent_id   BIGINT REFERENCES community_comments(id),
    content     TEXT NOT NULL,
    like_count  INT NOT NULL DEFAULT 0,
    status      SMALLINT NOT NULL DEFAULT 1,                 -- 1 展示 0 隐藏
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE community_comments IS '社区帖子评论';
CREATE INDEX IF NOT EXISTS idx_community_comments_post ON community_comments(post_id, id);

-- ----------------------------------------------------------------------------
-- 域十：社交与聊天（联系人 Tab）
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS friendships (
    id          BIGSERIAL PRIMARY KEY,
    requester_id BIGINT NOT NULL REFERENCES users(id),
    addressee_id BIGINT NOT NULL REFERENCES users(id),
    status      SMALLINT NOT NULL DEFAULT 0,                 -- 0 待同意 1 已是好友 2 已拒绝
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (requester_id, addressee_id)
);
COMMENT ON TABLE friendships IS '好友关系（双向申请，互为好友即建立）';
CREATE INDEX IF NOT EXISTS idx_friendships_user ON friendships(requester_id, status);
CREATE INDEX IF NOT EXISTS idx_friendships_addressee ON friendships(addressee_id, status);

CREATE TABLE IF NOT EXISTS messages (
    id          BIGSERIAL PRIMARY KEY,
    from_user_id BIGINT NOT NULL REFERENCES users(id),
    to_user_id  BIGINT NOT NULL REFERENCES users(id),
    content     TEXT,
    image_url   VARCHAR(512),
    is_read     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
COMMENT ON TABLE messages IS '用户间私聊消息（会话由双方用户推导，支持文字与图片）';
ALTER TABLE messages ADD COLUMN IF NOT EXISTS image_url VARCHAR(512);
CREATE INDEX IF NOT EXISTS idx_messages_pair ON messages(from_user_id, to_user_id, id);
CREATE INDEX IF NOT EXISTS idx_messages_unread ON messages(to_user_id, is_read);

COMMIT;
