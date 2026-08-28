# -*- coding: utf-8 -*-
"""精修演示数据种子脚本（幂等）——在全新清空的库上重建一整套端到端可用的演示数据。

覆盖规划文档完整链路：账号与角色 → 景区认证 → 资源 → 共创（想法/评论/支持）→ 方案 →
项目（准入/场次）→ 订单/支付/核销/评价 → 退款 → 合同 → 结算/分账 → 存证 → 日志 →
通知 → 权益 → 社区 → 社交。

幂等策略：每个关键记录写入前用 `SELECT 1 FROM <表> WHERE <唯一键>` 探测，已存在则跳过；
显式指定主键 id 以匹配测试期望（scenic_area=1 / creation=1 / project=1 / sessions=1..n /
orders=1..n），并在写入后用 setval 修复各表自增序列，避免与后续应用插入冲突。

时间/日期列一律传入 Python 的 datetime/date/time 对象。JSONB 列传入 JSON 字符串。
"""
import sys
import json
from datetime import date, datetime, time, timedelta

sys.stdout.reconfigure(encoding="utf-8")
from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql+psycopg2://postgres:97rdg759@dbconn.sealosbja.site:47185/postgres",
    connect_args={"connect_timeout": 8},
)
now = datetime.now()
TODAY = date.today()


def exists(conn, sql, **kw):
    return conn.execute(text(sql), kw).scalar()


def fix_sequences(conn, tables):
    """将各表自增序列推进到当前 MAX(id) 之上，避免显式 id 写入后与应用自增冲突。"""
    for t in tables:
        try:
            conn.execute(text(
                "SELECT setval(pg_get_serial_sequence(:t, 'id'), "
                "GREATEST((SELECT COALESCE(MAX(id), 1) FROM %s), 1))" % t
            ), {"t": t})
        except Exception:
            pass  # 无自增序列或表不存在时忽略


with engine.begin() as conn:
    # 确保举报/屏蔽表存在（幂等；全新库也自动建表）
    for ddl in [
        "CREATE TABLE IF NOT EXISTS reports (id BIGSERIAL PRIMARY KEY, reporter_id BIGINT NOT NULL REFERENCES users(id), target_type VARCHAR(32) NOT NULL, target_id BIGINT NOT NULL, target_owner_id BIGINT REFERENCES users(id), reason VARCHAR(500) NOT NULL, status SMALLINT DEFAULT 0, handled_by BIGINT REFERENCES users(id), created_at TIMESTAMPTZ DEFAULT now())",
        "CREATE TABLE IF NOT EXISTS blocked_users (id BIGSERIAL PRIMARY KEY, blocker_id BIGINT NOT NULL REFERENCES users(id), blocked_id BIGINT NOT NULL REFERENCES users(id), created_at TIMESTAMPTZ DEFAULT now())",
    ]:
        conn.execute(text(ddl))

    # ============================================================
    # 1. 用户与角色（显式 id：2..7；id=1 为既有系统管理员，不动）
    #    角色映射：1=tourist 2=scenic 3=creator 4=operator 5=platform
    # ============================================================
    demo_users = [
        # (id, phone, nickname, roles, real_name, id_card_no, real_name_verified)
        (2, "13800000002", "梦回云溪·创作者", [1, 3, 4], "陈默", "110101199001011235", False),  # 创作者 + 运营方
        (3, "13800000003", "云溪景区管理员", [1, 2], "王立", "110101198505151238", True),        # 景区管理员
        (4, "13967127994", "灯影旅人",     [1], "林晓", "330101199203101237", True),             # 游客（主演示账号，已实名购票）
        (5, "13967294469", "古镇探索者",   [1], None, None, False),                              # 游客
        (6, "13967354648", "夜游爱好者",   [1], None, None, False),                              # 游客
        (7, "13800000001", "平台运营·游愿", [1, 5], "系统", None, False),                        # 平台管理员
    ]
    for uid, phone, nick, role_ids, rn, idcard, rv in demo_users:
        if exists(conn, "SELECT 1 FROM users WHERE phone=:p", p=phone):
            continue
        conn.execute(text(
            "INSERT INTO users (id, phone, password_hash, nickname, avatar_url, "
            "real_name_verified, real_name, id_card_no, status, created_at, updated_at) "
            "VALUES (:id, :p, NULL, :n, '', :rv, :rn, :ic, 1, :now, :now)"),
            {"id": uid, "p": phone, "n": nick, "rv": rv, "rn": rn, "ic": idcard, "now": now})
        for rid in role_ids:
            if not exists(conn, "SELECT 1 FROM user_roles WHERE user_id=:u AND role_id=:r",
                          u=uid, r=rid):
                conn.execute(text(
                    "INSERT INTO user_roles (user_id, role_id) VALUES (:u, :r)"),
                    {"u": uid, "r": rid})
        print("+ user", uid, phone)

    # 保证 id=1 系统管理员保持 platform 角色（幂等）
    if not exists(conn, "SELECT 1 FROM user_roles WHERE user_id=1 AND role_id=5"):
        conn.execute(text("INSERT INTO user_roles (user_id, role_id) VALUES (1, 5)"))

    # ============================================================
    # 2. 景区（云溪古村，id=1，已认证 cert_status=2）
    # ============================================================
    if not exists(conn, "SELECT 1 FROM scenic_areas WHERE id=1"):
        conn.execute(text(
            "INSERT INTO scenic_areas (id, admin_user_id, name, province, city, district, address, "
            "description, cover_url, business_hours, ticket_info, lng, lat, cert_status, status) "
            "VALUES (1, 3, '云溪古村', '浙江省', '丽水市', '云溪区', '云溪古村景区管委会', "
            "'千年古镇·沉浸式夜游目的地，古街、古戏台与河畔灯会闻名。', "
            "'', '全天开放，夜游 19:00-22:00', "
            "'古镇门票 50 元/人，夜游灯会单场 128 元/人', 120.12, 28.45, 2, 1)"))
        print("+ scenic_area 云溪古村")

    # ============================================================
    # 3. 景区认证材料（已审核通过 review_status=1）
    # ============================================================
    if not exists(conn, "SELECT 1 FROM scenic_auth_materials WHERE scenic_area_id=1"):
        conn.execute(text(
            "INSERT INTO scenic_auth_materials (scenic_area_id, business_license_url, qualification_url, "
            "authorization_file_url, bank_account, contract_subject, agent_name, review_status, "
            "reviewer_id, review_comment, reviewed_at) "
            "VALUES (1, '', '', "
            "'', '6222****1234', '云溪古镇景区管理委员会', '王主任', "
            "1, 1, '材料齐全，予以通过', :now)"), {"now": now})
        print("+ scenic_auth_materials")

    # ============================================================
    # 4. 景区资源
    # ============================================================
    resources = [
        ("云溪古街夜游路段", "venue", "贯穿古镇核心区的夜间开放街区，含灯笼廊道与河畔步道",
         "云溪古镇景区管理委员会", "项目夜游时段使用", 2000, 500),
        ("古戏台舞台", "venue", "明清风格古戏台，可承载沉浸式演艺",
         "云溪古镇景区管理委员会", "演艺类项目使用", 800, 150),
        ("NPC 演员池", "actor", "本地演艺团队 12 人，含书生/商贩/更夫等角色",
         "云溪演艺合作社", "按项目排班使用", 200, 12),
        ("夜游灯会档期", "event", "每周三/五/六 19:00-21:30 夜间档期",
         "云溪古镇景区管理委员会", "共创项目优先排期", 3000, 1),
        ("古镇文化故事素材", "story", "『云溪灯仙』传说及历史人物故事素材包",
         "云溪古镇景区管理委员会", "创作素材授权使用", 500, None),
    ]
    for name, rtype, desc, owner, scope, price, cap in resources:
        if not exists(conn, "SELECT 1 FROM scenic_resources WHERE scenic_area_id=1 AND name=:n", n=name):
            conn.execute(text(
                "INSERT INTO scenic_resources (scenic_area_id, name, res_type, description, rights_owner, "
                "usage_scope, open_start, open_end, price, capacity, images, status) "
                "VALUES (1, :n, :t, :d, :o, :s, :st, :en, :p, :c, :img, 1)"),
                {"n": name, "t": rtype, "d": desc, "o": owner, "s": scope,
                 "st": date(2026, 8, 1), "en": date(2026, 12, 31), "p": price, "c": cap,
                 "img": json.dumps([], ensure_ascii=False)})
            print("+ resource", name)

    # ============================================================
    # 5. 共创：想法（id=1，游客发布，已确认/已审核/已认领）
    # ============================================================
    if not exists(conn, "SELECT 1 FROM creations WHERE id=1"):
        conn.execute(text(
            "INSERT INTO creations (id, user_id, scenic_area_id, title, content, exp_type, with_whom, "
            "price_min, price_max, duration_min, expect_date, reference_urls, internal_test_willing, "
            "refundable_deposit_willing, be_representative_willing, is_confirmed, status, support_count, "
            "intention_count, deposit_count, view_count, claimed_scenic_id, audit_status, created_at, updated_at) "
            "VALUES (1, 4, 1, '想体验夜游灯会·沉浸式寻宝', '希望和小伙伴在云溪古镇夜游，边逛古街边寻宝', "
            "'夜游', '朋友', 80, 128, 90, :ed, :ref, TRUE, TRUE, TRUE, TRUE, 'validating', 6, 3, 1, 120, 1, 1, :now, :now)"),
            {"ed": date(2026, 9, 20), "ref": json.dumps([], ensure_ascii=False), "now": now})
        print("+ creation 1")

    # 想法评论（用户 4/5/2）
    creation_comments = [
        (4, "希望加亲子专属时段，避开人流高峰"),
        (5, "支持！夜游灯会最适合情侣打卡了，建议加个许愿环节"),
        (2, "可以把云溪灯仙的传说做成寻宝任务线，更有沉浸感"),
        (5, "组个 4 人小队一起吧，门票可以拼"),
    ]
    for uid, content in creation_comments:
        if not exists(conn, "SELECT 1 FROM creation_comments WHERE creation_id=1 AND content=:c", c=content):
            conn.execute(text(
                "INSERT INTO creation_comments (creation_id, user_id, content, audit_status) "
                "VALUES (1, :u, :c, 1)"), {"u": uid, "c": content})
            print("+ creation_comment", content[:10])

    # 想法支持（意向金/意向/收藏/支持/内测）
    creation_supports = [
        (4, 1, None), (4, 2, None), (4, 3, None), (4, 4, 20), (4, 5, None),
        (5, 1, None), (5, 2, None), (5, 3, None),
        (6, 1, None), (6, 3, None),
    ]
    for uid, stype, amt in creation_supports:
        if not exists(conn, "SELECT 1 FROM creation_supports WHERE creation_id=1 AND user_id=:u AND sup_type=:t",
                      u=uid, t=stype):
            conn.execute(text(
                "INSERT INTO creation_supports (creation_id, user_id, sup_type, amount, status) "
                "VALUES (1, :u, :t, :a, 1)"), {"u": uid, "t": stype, "a": amt})
            # 同步计数器
            field = {1: "support_count", 2: "support_count", 3: "intention_count", 4: "deposit_count"}.get(stype)
            if field:
                conn.execute(text(f"UPDATE creations SET {field} = {field} + 1 WHERE id=1"))
            print("+ creation_support", uid, stype)

    # ============================================================
    # 6. 项目（id=1，运营中，已准入 admission_passed=True, audit_status=1）
    # ============================================================
    if not exists(conn, "SELECT 1 FROM projects WHERE id=1"):
        conn.execute(text(
            "INSERT INTO projects (id, creation_id, title, description, scenic_area_id, creator_id, "
            "operator_id, target_users, price, expected_launch, status, admission_checklist, admission_passed, "
            "test_plan, revenue_share_principle, risk_refund_desc, update_log, audit_status, created_at, updated_at) "
            "VALUES (1, 1, '云溪灯仙·沉浸式夜游灯会', '以云溪灯仙传说为线索的沉浸式夜游：换装入场、灯仙传说、"
            "组队寻宝、河灯许愿、灯会市集。', 1, 2, 2, '亲子家庭/情侣/年轻游客', 128, :la, 'operating', "
            ":chk, TRUE, '小规模内测 3 场后全量开放，含应急照明与医疗点', "
            "'门票分成 20% + 基础创作费 5000，按收益共享比例分账', '未核销可全额退款，开场前 24h 内可改期', "
            "'[2026-08-20 10:00] 项目正式通过准入并开始运营', 1, :now, :now)"),
            {"la": date(2026, 8, 20),
             "chk": json.dumps({
                 "scenic_confirmed": True, "resource_confirmed": True, "target_confirmed": True,
                 "price_tested": True, "team_confirmed": True, "budget_reviewed": True,
                 "breakeven_calculated": True, "capacity_confirmed": True, "safety_submitted": True,
                 "refund_clear": True, "settlement_confirmed": True, "contract_signed": True,
             }, ensure_ascii=False), "now": now})
        print("+ project 1")

    # 项目阶段流转（直至 operating）
    stages = [
        ("idea", "validating", "游客需求发布并被景区认领"),
        ("validating", "scenic_review", "景区确认需求合理"),
        ("scenic_review", "design", "方案征集完成，进入设计"),
        ("design", "develop", "开发完成"),
        ("develop", "beta", "内测通过"),
        ("beta", "operating", "正式运营"),
    ]
    for fr, to, cmt in stages:
        if not exists(conn, "SELECT 1 FROM project_stages WHERE project_id=1 AND from_status=:f AND to_status=:t",
                      f=fr, t=to):
            conn.execute(text(
                "INSERT INTO project_stages (project_id, from_status, to_status, operator_id, comment, created_at) "
                "VALUES (1, :f, :t, 2, :c, :now)"), {"f": fr, "t": to, "c": cmt, "now": now})
            print("+ stage", fr, "->", to)

    # 创作者方案（已通过 review_status=1）
    if not exists(conn, "SELECT 1 FROM project_plans WHERE project_id=1"):
        conn.execute(text(
            "INSERT INTO project_plans (project_id, creator_id, title, experience_flow, script, team_resume, "
            "dev_cycle, cost_budget, revenue_suggestion, ip_declaration, risk_desc, review_status, review_comment) "
            "VALUES (1, 2, '云溪灯仙·沉浸式夜游方案', '换装入场→灯仙传说开场→组队寻宝→河灯许愿→灯会市集', "
            "'云溪灯仙寻找人间灯火的故事线，含 NPC 互动与任务线索', '梦回云溪工作室：编剧 2 人、导演 1 人、美术 1 人', "
            "'6 周', '演员劳务 4000/场次，物料 1500/场次', '门票分成 20% + 基础创作费 5000', "
            "'剧本与美术原创，授权景区使用 1 年', '夜间安全预案已提交，配备应急照明与医疗点', 1, "
            "'方案完整，安全预案到位，予以通过')"),
            {"u": 2})
        print("+ project_plan")

    # 场次（id=1..3；remaining>0 且 status!=3，供购票/售罄/超卖用例用）
    sessions = [
        (1, date.today() + timedelta(days=5), time(19, 0), time(21, 0), 10, 7, 128),   # 剩余7：超卖用例覆盖
        (2, date.today() + timedelta(days=7), time(19, 0), time(21, 0), 30, 28, 128),
        (3, date.today() + timedelta(days=12), time(19, 0), time(21, 0), 20, 18, 128),
    ]
    for sid, sdate, st, et, cap, rem, price in sessions:
        if not exists(conn, "SELECT 1 FROM project_sessions WHERE id=:i", i=sid):
            conn.execute(text(
                "INSERT INTO project_sessions (id, project_id, session_date, start_time, end_time, capacity, "
                "remaining, price, status) VALUES (:i, 1, :d, :st, :et, :cap, :rem, :price, 1)"),
                {"i": sid, "d": sdate, "st": st, "et": et, "cap": cap, "rem": rem, "price": price})
            print("+ session", sid)

    # ============================================================
    # 7. 订单 / 凭证 / 支付 / 评价（orders 1..6；1、4 已核销并评价）
    #   status: 0未支付 1已支付 2已核销 4已退款
    #   ticket status: 0有效 1已核销 2已退款
    # ============================================================
    orders = [
        # (id, order_no, user, session, qty, unit, status, invoice_status, paid)
        (1, "O20260818000001", 4, 1, 1, 128, 2, 0, True),
        (2, "O20260818000002", 5, 1, 2, 128, 1, 0, True),
        (3, "O20260818000003", 6, 2, 1, 128, 0, 0, False),
        (4, "O20260818000004", 4, 2, 1, 128, 2, 0, True),
        (5, "O20260818000005", 5, 3, 1, 128, 1, 1, True),   # 已支付且已申请发票
        (6, "O20260818000006", 6, 3, 1, 128, 0, 0, False),
    ]
    ticket_seq = 1
    ticket_nos = {}  # order_id -> [ticket_no,...]
    for oid, order_no, uid, sid, qty, unit, st, inv, paid in orders:
        amount = unit * qty
        if exists(conn, "SELECT 1 FROM orders WHERE order_no=:o", o=order_no):
            continue
        conn.execute(text(
            "INSERT INTO orders (id, order_no, user_id, project_id, session_id, quantity, unit_price, amount, "
            "discount_amount, payable_amount, status, pay_method, paid_at, voucher_ids, invoice_status, "
            "invoice_title, created_at, updated_at) "
            "VALUES (:id, :o, :u, 1, :s, :q, :up, :am, 0, :am, :st, :pm, :paid, :vou, :inv, :it, :now, :now)"),
            {"id": oid, "o": order_no, "u": uid, "s": sid, "q": qty, "up": unit, "am": amount,
             "st": st, "pm": "wechat" if paid else None,
             "paid": now if paid else None,
             "vou": json.dumps([], ensure_ascii=False),
             "inv": inv, "it": "个人" if inv else None, "now": now})
        # 凭证
        nos = []
        for k in range(qty):
            tno = f"T202608{ticket_seq:04d}0000{ticket_seq}"
            ticket_seq += 1
            tstatus = 1 if st == 2 else 0  # 核销订单全核销
            conn.execute(text(
                "INSERT INTO order_tickets (ticket_no, order_id, user_id, session_id, holder_name, status, "
                "qr_code, used_at) VALUES (:t, :o, :u, :s, :h, :ts, :qrc, :used)"),
                {"t": tno, "o": oid, "u": uid, "s": sid, "h": "灯影旅人", "ts": tstatus,
                 "qrc": f"QR{tno}", "used": now if tstatus == 1 else None})
            nos.append(tno)
        ticket_nos[oid] = nos
        # 更新 voucher_ids
        conn.execute(text("UPDATE orders SET voucher_ids=:v WHERE id=:id"),
                     {"v": json.dumps(nos, ensure_ascii=False), "id": oid})
        # 支付记录
        if paid:
            conn.execute(text(
                "INSERT INTO payments (order_id, pay_channel, transaction_no, amount, status, paid_at) "
                "VALUES (:o, 'wechat', :txn, :am, 1, :paid)"),
                {"o": oid, "txn": f"PAY202608{oid:06d}", "am": amount, "paid": now})
        print("+ order", oid, order_no, "status", st)

    # 已核销订单 1、4 的评价（关联真实订单，audit_status=1）
    reviews = [
        (1, 4, 5, 5, 5, 5, 5, True, "灯会氛围很棒，NPC 很入戏，河灯许愿环节很惊喜，希望加更多互动！"),
        (4, 4, 5, 4, 5, 4, 5, True, "第二次来了，小朋友玩得很开心，建议加一些古风小吃摊位。"),
    ]
    for order_id, uid, fun, ser, act, price, safe, rec, improv in reviews:
        if not exists(conn, "SELECT 1 FROM reviews WHERE user_id=:u AND order_id=:o", u=uid, o=order_id):
            conn.execute(text(
                "INSERT INTO reviews (user_id, order_id, project_id, fun_score, service_score, actor_score, "
                "price_score, safety_score, recommend, improvement, audit_status, created_at) "
                "VALUES (:u, :o, 1, :fun, :ser, :act, :price, :safe, :rec, :imp, 1, :now)"),
                {"u": uid, "o": order_id, "fun": fun, "ser": ser, "act": act, "price": price,
                 "safe": safe, "rec": rec, "imp": improv, "now": now})
            print("+ review for order", order_id)

    # ============================================================
    # 8. 合同（项目 1，已签署 status=2）
    # ============================================================
    if not exists(conn, "SELECT 1 FROM contracts WHERE project_id=1"):
        conn.execute(text(
            "INSERT INTO contracts (contract_no, project_id, contract_type, parties, content, status, version, "
            "signed_at, expire_at) "
            "VALUES ('C20260816000001', 1, '项目合同', :parties, "
            "'云溪灯会·沉浸式夜游项目合作合同：各方权利义务、收益分配与结算约定', 2, 1, :now, :exp)"),
            {"parties": json.dumps([
                {"party": "云溪古镇景区管理委员会"},
                {"party": "梦回云溪工作室"},
                {"party": "游愿平台"}], ensure_ascii=False),
             "now": now, "exp": date(2027, 8, 15)})
        print("+ contract")

    # ============================================================
    # 9. 结算单 + 分账明细（项目 1：一张已结算 + 一张待确认）
    # ============================================================
    if not exists(conn, "SELECT 1 FROM settlements WHERE settlement_no='S20260816000001'"):
        conn.execute(text(
            "INSERT INTO settlements (id, settlement_no, project_id, income_amount, refund_amount, "
            "cost_amount, gross_profit, status, confirm_user_id, detail, settled_at) "
            "VALUES (1, 'S20260816000001', 1, 640.00, 0, 200.00, 440.00, 2, 1, :detail, :now)"),
            {"detail": json.dumps({"period": "2026-08 一期"}, ensure_ascii=False), "now": now})
        shares = [("scenic", 3, 198.00), ("creator", 2, 110.00), ("operator", 2, 88.00), ("platform", 1, 44.00)]
        for role, uid, amt in shares:
            if not exists(conn, "SELECT 1 FROM settlement_records WHERE settlement_id=1 AND role=:r", r=role):
                conn.execute(text(
                    "INSERT INTO settlement_records (settlement_id, user_id, role, amount, tax_amount, status, "
                    "invoice_required) VALUES (1, :u, :r, :a, 0, 1, FALSE)"),
                    {"u": uid, "r": role, "a": amt})
        print("+ settlement 1 + records")

    # 待确认结算单（供景区端对账确认用例）
    if not exists(conn, "SELECT 1 FROM settlements WHERE settlement_no='S20260901000002'"):
        conn.execute(text(
            "INSERT INTO settlements (id, settlement_no, project_id, income_amount, refund_amount, cost_amount, "
            "gross_profit, status, detail) "
            "VALUES (2, 'S20260901000002', 1, 128.00, 0, 20.00, 108.00, 0, :detail)"),
            {"detail": json.dumps({"period": "2026-09 待确认"}, ensure_ascii=False)})
        print("+ settlement 2 pending")

    # ============================================================
    # 10. 存证（结算确认 + 合同签署）+ 审核记录 + 操作日志
    # ============================================================
    if not exists(conn, "SELECT 1 FROM evidence_records WHERE target_type='settlement'"):
        conn.execute(text(
            "INSERT INTO evidence_records (evidence_no, target_type, target_id, content_json, operator_id) "
            "VALUES ('EV20260816000001', 'settlement', 1, :json, 1)"),
            {"json": json.dumps({"settlement_no": "S20260816000001", "gross_profit": 440.0, "action": "settled"},
                                ensure_ascii=False)})
        print("+ evidence settlement")
    cid = conn.execute(text("SELECT id FROM contracts WHERE project_id=1 LIMIT 1")).scalar()
    if cid and not exists(conn, "SELECT 1 FROM evidence_records WHERE target_type='contract'"):
        conn.execute(text(
            "INSERT INTO evidence_records (evidence_no, target_type, target_id, content_json, operator_id) "
            "VALUES ('EV20260816000002', 'contract', :cid, :json, 1)"),
            {"cid": cid, "json": json.dumps({"contract_no": "C20260816000001", "action": "signed"},
                                            ensure_ascii=False)})
        print("+ evidence contract")

    if not exists(conn, "SELECT 1 FROM audit_records WHERE target_type='scenic_auth'"):
        conn.execute(text(
            "INSERT INTO audit_records (target_type, target_id, action, reviewer_id, result, comment) "
            "VALUES ('scenic_auth', 1, 'approve', 1, 1, '材料齐全，予以通过')"))
        print("+ audit_record")

    operation_logs = [
        (1, "admin", "admission_pass", "project", 1),
        (1, "admin", "settlement_confirm", "settlement", 1),
        (1, "trade", "verify_ticket", "order_ticket", None),
        (1, "system", "cert_review", "scenic_auth", 1),
        (3, "scenic", "auth_submit", "scenic_auth", 1),
        (3, "scenic", "resource_publish", "scenic_resource", None),
        (2, "creator", "plan_submit", "project_plan", None),
        (2, "operator", "project_take", "project", 1),
    ]
    for uid, mod, action, ttype, tid in operation_logs:
        if not exists(conn, "SELECT 1 FROM operation_logs WHERE user_id=:u AND action=:a", u=uid, a=action):
            conn.execute(text(
                "INSERT INTO operation_logs (user_id, module, action, target_type, target_id) "
                "VALUES (:u, :m, :a, :t, :i)"),
                {"u": uid, "m": mod, "a": action, "t": ttype, "i": tid})
            print("+ log", action)

    # ============================================================
    # 11. 通知（游客）
    # ============================================================
    notifs = [
        (4, "project", "你支持的想法已落地为正式项目", "「云溪灯仙·沉浸式夜游灯会」已通过准入并开始运营，欢迎预约体验"),
        (4, "order", "订单已支付成功", "你的订单已模拟支付完成，可在「行程」查看电子凭证"),
        (4, "system", "创意奖励已发放", "你的创意「想体验夜游灯会」被采用，奖励 50 元体验券已到账"),
        (5, "audit", "内容审核通过", "你发布的想法已通过平台审核"),
        (5, "system", "欢迎加入游愿共创", "关注景区动态，参与热门项目内测"),
    ]
    for uid, ntype, title, content in notifs:
        if not exists(conn, "SELECT 1 FROM notifications WHERE user_id=:u AND title=:t", u=uid, t=title):
            conn.execute(text(
                "INSERT INTO notifications (user_id, notif_type, title, content, is_read) "
                "VALUES (:u, :nt, :t, :c, FALSE)"),
                {"u": uid, "nt": ntype, "t": title, "c": content})
            print("+ notification", title[:14])

    # ============================================================
    # 12. 游客权益（用户 4）
    # ============================================================
    benefits = [
        (4, "creation_reward", "创意采用奖励（夜游灯会）", 50, 1),
        (4, "voucher", "首批体验券·夜游灯会", 88, 1),
        (4, "honor", "共创代表署名荣誉·云溪灯会", 0, 4),
    ]
    for uid, btype, title, amount, st in benefits:
        if not exists(conn, "SELECT 1 FROM user_benefits WHERE user_id=:u AND title=:t", u=uid, t=title):
            conn.execute(text(
                "INSERT INTO user_benefits (user_id, benefit_type, title, amount, status, valid_until) "
                "VALUES (:u, :b, :t, :a, :s, :v)"),
                {"u": uid, "b": btype, "t": title, "a": amount, "s": st, "v": date(2027, 8, 15)})
            print("+ benefit", title[:12])

    # ============================================================
    # 13. 机构认证（用户 2：创作者 + 运营方，均已通过）
    # ============================================================
    for org_type, name in [("creator", "梦回云溪工作室"), ("operator", "云溪演艺运营团队")]:
        if not exists(conn, "SELECT 1 FROM org_auth_materials WHERE user_id=2 AND org_type=:t", t=org_type):
            conn.execute(text(
                "INSERT INTO org_auth_materials (user_id, org_type, org_name, materials, review_status, "
                "reviewer_id, review_comment, reviewed_at) "
                "VALUES (2, :t, :n, :m, 1, 1, '资质齐全，予以通过', :now)"),
                {"t": org_type, "n": name,
                 "m": json.dumps({"type": org_type, "files": ["license.jpg", "resume.pdf"]}, ensure_ascii=False),
                 "now": now})
            print("+ org_auth", org_type)

    # ============================================================
    # 14. 社区（帖子 / 点赞 / 评论）
    # ============================================================
    posts = [
        (4, "第一次去云溪古村夜游灯会，超沉浸！", "刚从云溪回来，灯会氛围绝了，NPC 特别入戏，河灯许愿环节真的会泪目。"
         "强烈建议晚上 8 点之后去，人少灯亮，拍照超级出片～", "体验分享", 3, 2, 2),
        (5, "周末组队去古戏台看沉浸式演出，有人一起吗", "打算周六晚上去看『云溪灯仙』沉浸式演艺，想找 3-4 个小伙伴一起，"
         "门票可以一起拼。有意向的评论区举手！", "组队约伴", 2, 1, 1),
        (6, "求攻略：云溪古村一日游怎么安排最合理？", "上午到古镇，想逛古街、看戏台、晚上参加灯会，求去过的小伙伴给点行程建议，"
         "第一次去怕踩坑～", "求助问答", 2, 1, 3),
        (2, "关于夜游灯会河灯许愿环节，想听听大家的感受", "作为『云溪灯仙』方案创作者，想听听大家体验后的真实感受："
         "哪里最惊喜？哪里还可以改进？评论区畅所欲言～", "官方公告", 1, 0, 2),
    ]
    for uid, title, content, cat, likes, cmts, days_ago in posts:
        if not exists(conn, "SELECT 1 FROM community_posts WHERE title=:t", t=title):
            conn.execute(text(
                "INSERT INTO community_posts (user_id, title, content, category, like_count, comment_count, "
                "is_pinned, status, created_at, updated_at) VALUES (:u, :t, :c, :cat, :lk, :cm, FALSE, 1, :ct, :ct)"),
                {"u": uid, "t": title, "c": content, "cat": cat, "lk": likes, "cm": cmts,
                 "ct": now - timedelta(days=days_ago)})
            print("+ community_post", title[:16])

    likes_rows = [(1, 4), (1, 5), (1, 6), (2, 4), (2, 5), (3, 4), (3, 5), (4, 4)]
    for pid, uid in likes_rows:
        if not exists(conn, "SELECT 1 FROM community_likes WHERE post_id=:p AND user_id=:u", p=pid, u=uid):
            conn.execute(text("INSERT INTO community_likes (post_id, user_id) VALUES (:p, :u)"), {"p": pid, "u": uid})

    comments_rows = [
        (1, 5, "同去！我上周也去了，许愿环节真的泪目，建议带个会拍照的朋友", 1),
        (1, 6, "求拍照机位推荐！河边廊道是不是最出片？", 1),
        (2, 4, "我也有兴趣，算我一个！", 1),
        (3, 2, "建议上午逛古街、下午看古戏台演出，晚上灯会压轴；中午可以在河边小吃街解决～", 1),
    ]
    for pid, uid, content, days_ago in comments_rows:
        if not exists(conn, "SELECT 1 FROM community_comments WHERE post_id=:p AND content=:c", p=pid, c=content):
            conn.execute(text(
                "INSERT INTO community_comments (post_id, user_id, content, like_count, status, created_at) "
                "VALUES (:p, :u, :c, 0, 1, :ct)"),
                {"p": pid, "u": uid, "c": content, "ct": now - timedelta(days=days_ago)})
            print("+ community_comment", content[:12])

    # ============================================================
    # 15. 社交（好友 + 私聊）
    # ============================================================
    friends = [(4, 5), (4, 6), (5, 6)]
    for a, b in friends:
        if not exists(conn, "SELECT 1 FROM friendships WHERE requester_id=:a AND addressee_id=:b", a=a, b=b):
            conn.execute(text(
                "INSERT INTO friendships (requester_id, addressee_id, status, created_at, updated_at) "
                "VALUES (:a, :b, 1, :ct, :ct)"),
                {"a": a, "b": b, "ct": now - timedelta(days=6)})
            print("+ friendship", a, "<->", b)
    if not exists(conn, "SELECT 1 FROM friendships WHERE requester_id=2 AND addressee_id=4"):
        conn.execute(text(
            "INSERT INTO friendships (requester_id, addressee_id, status, created_at, updated_at) "
            "VALUES (2, 4, 0, :ct, :ct)"),
            {"ct": now - timedelta(days=1)})
    if not exists(conn, "SELECT 1 FROM friendships WHERE requester_id=4 AND addressee_id=3"):
        conn.execute(text(
            "INSERT INTO friendships (requester_id, addressee_id, status, created_at, updated_at) "
            "VALUES (4, 3, 0, :ct, :ct)"),
            {"ct": now - timedelta(hours=5)})

    msgs = [
        (5, 4, "嗨，看到你也去了云溪灯会！", 2),
        (4, 5, "是啊，超好玩，下次一起呀", 2),
        (5, 4, "好呀，周六有场新的演出，一起去看？", 1),
        (4, 5, "行，到时候联系～", 1),
        (6, 4, "组队帖还缺人吗？我想加入！", 1),
        (4, 6, "缺！加你一个，周六见", 1),
    ]
    for frm, to, content, days_ago in msgs:
        if not exists(conn, "SELECT 1 FROM messages WHERE from_user_id=:f AND to_user_id=:t AND content=:c",
                      f=frm, t=to, c=content):
            conn.execute(text(
                "INSERT INTO messages (from_user_id, to_user_id, content, is_read, created_at) "
                "VALUES (:f, :t, :c, FALSE, :ct)"),
                {"f": frm, "t": to, "c": content, "ct": now - timedelta(days=days_ago, hours=3)})
            print("+ message", frm, "->", to, content[:10])

    # ============================================================
    # 16. 修正各表自增序列，避免显式 id 与应用自增冲突
    # ============================================================
    fix_sequences(conn, [
        "users", "scenic_areas", "scenic_auth_materials", "scenic_resources",
        "creations", "creation_comments", "creation_supports",
        "projects", "project_stages", "project_plans", "project_sessions",
        "orders", "order_tickets", "payments", "refunds", "reviews",
        "contracts", "settlements", "settlement_records", "evidence_records",
        "notifications", "user_benefits", "org_auth_materials", "audit_records", "operation_logs",
        "community_posts", "community_likes", "community_comments",
        "friendships", "messages",
    ])

    # ============================================================
    # 17. 校验输出
    # ============================================================
    users_n = conn.execute(text("SELECT COUNT(*) FROM users")).scalar()
    projects_n = conn.execute(text("SELECT COUNT(*) FROM projects")).scalar()
    scenic_n = conn.execute(text("SELECT COUNT(*) FROM scenic_areas")).scalar()
    creations_n = conn.execute(text("SELECT COUNT(*) FROM creations")).scalar()
    sessions_n = conn.execute(text("SELECT COUNT(*) FROM project_sessions")).scalar()
    orders_n = conn.execute(text("SELECT COUNT(*) FROM orders")).scalar()
    revenue = conn.execute(text(
        "SELECT COALESCE(SUM(payable_amount),0) FROM orders WHERE status IN (1,2)")).scalar()
    reviews_n = conn.execute(text("SELECT COUNT(*) FROM reviews")).scalar()
    settlements_n = conn.execute(text("SELECT COUNT(*) FROM settlements")).scalar()
    print("=" * 60)
    print(f"SEED VERIFY: users={users_n}, scenic_areas={scenic_n}, creations={creations_n}, "
          f"projects={projects_n}, sessions={sessions_n}, orders={orders_n}, reviews={reviews_n}, "
          f"settlements={settlements_n}, paid_revenue={float(revenue or 0):.2f}")
    print("SEED DONE")
