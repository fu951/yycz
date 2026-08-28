# -*- coding: utf-8 -*-
"""演示数据种子脚本（幂等）：补齐认证材料、资源、评论、方案、评价、合同、结算、存证、通知、权益。
覆盖规划文档演示链路：认证 → 资源 → 需求 → 方案 → 项目 → 订单 → 评价 → 合同 → 结算 → 存证 → 权益。"""
import sys
import json
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql+psycopg2://postgres:97rdg759@dbconn.sealosbja.site:47185/postgres",
    connect_args={"connect_timeout": 8},
)
now = datetime.now()


def exists(conn, sql, **kw):
    return conn.execute(text(sql), kw).scalar()


with engine.begin() as conn:
    # 1. 景区认证材料（云溪古村，已认证）
    if not exists(conn, "SELECT 1 FROM scenic_auth_materials WHERE scenic_area_id=1"):
        conn.execute(text(
            "INSERT INTO scenic_auth_materials (scenic_area_id, business_license_url, qualification_url, authorization_file_url, bank_account, contract_subject, agent_name, review_status, review_comment, reviewed_at) "
            "VALUES (1, 'https://demo/yy/license-1.jpg', 'https://demo/yy/qual-1.jpg', 'https://demo/yy/auth-1.pdf', '6222****1234', '云溪古镇景区管理委员会', '王主任', 1, '材料齐全，予以通过', :now)"), {"now": now})
        print("+ scenic_auth_materials")

    # 2. 景区资源
    resources = [
        ("云溪古街夜游路段", "venue", "贯穿古镇核心区的夜间开放街区，含灯笼廊道与河畔步道", "云溪古镇景区管理委员会", "项目夜游时段使用", 2000, 500),
        ("古戏台舞台", "venue", "明清风格古戏台，可承载沉浸式演艺", "云溪古镇景区管理委员会", "演艺类项目使用", 800, 150),
        ("NPC 演员池", "actor", "本地演艺团队 12 人，含书生/商贩/更夫等角色", "云溪演艺合作社", "按项目排班使用", 200, 12),
        ("夜游灯会档期", "event", "每周三/五/六 19:00-21:30 夜间档期", "云溪古镇景区管理委员会", "共创项目优先排期", 3000, 1),
        ("古镇文化故事素材", "story", "『云溪灯仙』传说及历史人物故事素材包", "云溪古镇景区管理委员会", "创作素材授权使用", 500, None),
    ]
    for name, rtype, desc, owner, scope, price, cap in resources:
        if not exists(conn, "SELECT 1 FROM scenic_resources WHERE scenic_area_id=1 AND name=:n", n=name):
            conn.execute(text(
                "INSERT INTO scenic_resources (scenic_area_id, name, res_type, description, rights_owner, usage_scope, open_start, open_end, price, capacity, status) "
                "VALUES (1, :n, :t, :d, :o, :s, :st, :en, :p, :c, 1)"),
                {"n": name, "t": rtype, "d": desc, "o": owner, "s": scope,
                 "st": date(2026, 8, 1), "en": date(2026, 12, 31), "p": price, "c": cap})
            print("+ resource", name)

    # 3. 评论（想法 1）
    comments = [
        ("支持！夜游灯会最适合情侣打卡了，建议加一个许愿环节", 1),
        ("希望设置亲子专属时段，避开人流高峰", 2),
        ("可以把云溪灯仙的传说做成寻宝任务线，更有沉浸感", 4),
    ]
    for content, uid in comments:
        if not exists(conn, "SELECT 1 FROM creation_comments WHERE creation_id=1 AND content=:c", c=content):
            conn.execute(text(
                "INSERT INTO creation_comments (creation_id, user_id, content, audit_status) VALUES (1, :u, :c, 1)"),
                {"u": uid, "c": content})
            print("+ comment", content[:12])

    # 4. 创作者方案（项目 1，已通过）
    if not exists(conn, "SELECT 1 FROM project_plans WHERE project_id=1"):
        conn.execute(text(
            "INSERT INTO project_plans (project_id, creator_id, title, experience_flow, script, team_resume, dev_cycle, cost_budget, revenue_suggestion, ip_declaration, risk_desc, review_status, review_comment) "
            "VALUES (1, 2, '云溪灯仙·沉浸式夜游方案', '换装入场→灯仙传说开场→组队寻宝→河灯许愿→灯会市集', '云溪灯仙寻找人间灯火的故事线，含 NPC 互动与任务线索', '梦回云溪工作室：编剧 2 人、导演 1 人、美术 1 人', '6 周', '演员劳务 4000/场次，物料 1500/场次', '门票分成 20% + 基础创作费 5000', '剧本与美术原创，授权景区使用 1 年', '夜间安全预案已提交，配备应急照明与医疗点', 1, '方案完整，安全预案到位，予以通过')"),
            {"u": 2})
        print("+ project_plan")

    # 5. 核销部分订单并补评价（订单 1、4 核销；评价关联真实订单）
    for order_id, uid in [(1, 4), (4, 4)]:
        if not exists(conn, "SELECT 1 FROM order_tickets WHERE order_id=:o", o=order_id):
            continue
        conn.execute(text("UPDATE order_tickets SET status=1, used_at=:now WHERE order_id=:o AND status=0"), {"now": now, "o": order_id})
        conn.execute(text("UPDATE orders SET status=2 WHERE id=:o"), {"o": order_id})
        if not exists(conn, "SELECT 1 FROM reviews WHERE order_id=:o", o=order_id):
            conn.execute(text(
                "INSERT INTO reviews (user_id, order_id, project_id, fun_score, service_score, actor_score, price_score, safety_score, recommend, improvement, audit_status) "
                "VALUES (:u, :o, 1, 5, 4, 5, 4, 5, TRUE, '灯会氛围很棒，NPC 很入戏，希望增加更多互动环节', 1)"),
                {"u": uid, "o": order_id})
            print("+ review for order", order_id)

    # 6. 合同（项目 1，已签署）
    if not exists(conn, "SELECT 1 FROM contracts WHERE project_id=1"):
        conn.execute(text(
            "INSERT INTO contracts (contract_no, project_id, contract_type, parties, content, status, version, signed_at, expire_at) "
            "VALUES ('C20260816000001', 1, '项目合同', :parties, '云溪灯会·沉浸式夜游项目合作合同：各方权利义务、收益分配与结算约定', 2, 1, :now, '2027-08-15')"),
            {"parties": json.dumps([{"party": "云溪古镇景区管理委员会"}, {"party": "梦回云溪工作室"}, {"party": "游愿平台"}], ensure_ascii=False), "now": now})
        print("+ contract")

    # 7. 结算单 + 分账明细（项目 1，已结算）
    if not exists(conn, "SELECT 1 FROM settlements WHERE project_id=1"):
        conn.execute(text(
            "INSERT INTO settlements (settlement_no, project_id, income_amount, refund_amount, cost_amount, gross_profit, status, confirm_user_id, settled_at) "
            "VALUES ('S20260816000001', 1, 640.00, 0, 200.00, 440.00, 2, 1, :now)"), {"now": now})
        sid = conn.execute(text("SELECT id FROM settlements WHERE project_id=1")).scalar()
        shares = [("scenic", 1, 198.00), ("creator", 2, 110.00), ("operator", 2, 88.00), ("platform", 1, 44.00)]
        for role, uid, amount in shares:
            if not exists(conn, "SELECT 1 FROM settlement_records WHERE settlement_id=:s AND role=:r", s=sid, r=role):
                conn.execute(text(
                    "INSERT INTO settlement_records (settlement_id, user_id, role, amount, tax_amount, status, invoice_required) "
                    "VALUES (:s, :u, :r, :a, 0, 1, FALSE)"), {"s": sid, "u": uid, "r": role, "a": amount})
        print("+ settlement + records")

    # 8. 存证（结算确认 + 合同签署）
    if not exists(conn, "SELECT 1 FROM evidence_records WHERE target_type='settlement'"):
        conn.execute(text(
            "INSERT INTO evidence_records (evidence_no, target_type, target_id, content_json, operator_id) "
            "VALUES ('EV20260816000001', 'settlement', :sid, :json, 1)"),
            {"sid": conn.execute(text("SELECT id FROM settlements WHERE project_id=1")).scalar(),
             "json": json.dumps({"settlement_no": "S20260816000001", "gross_profit": 440.0, "action": "settled"}, ensure_ascii=False)})
        print("+ evidence settlement")
    if not exists(conn, "SELECT 1 FROM evidence_records WHERE target_type='contract'"):
        conn.execute(text(
            "INSERT INTO evidence_records (evidence_no, target_type, target_id, content_json, operator_id) "
            "VALUES ('EV20260816000002', 'contract', :cid, :json, 1)"),
            {"cid": conn.execute(text("SELECT id FROM contracts WHERE project_id=1")).scalar(),
             "json": json.dumps({"contract_no": "C20260816000001", "action": "signed"}, ensure_ascii=False)})
        print("+ evidence contract")

    # 9. 通知（游客）
    notifs = [
        (4, "project", "你支持的想法已落地为正式项目", "「古村夜游灯会·沉浸式体验」已通过准入并开始运营，欢迎预约体验"),
        (4, "order", "订单已支付成功", "你的订单已模拟支付完成，可在「行程」查看电子凭证"),
        (4, "system", "创意奖励已发放", "你的创意「想体验夜游灯会」被采用，奖励 50 元体验券已到账"),
        (5, "audit", "内容审核通过", "你发布的想法已通过平台审核"),
    ]
    for uid, ntype, title, content in notifs:
        if not exists(conn, "SELECT 1 FROM notifications WHERE user_id=:u AND title=:t", u=uid, t=title):
            conn.execute(text(
                "INSERT INTO notifications (user_id, notif_type, title, content, is_read) VALUES (:u, :nt, :t, :c, FALSE)"),
                {"u": uid, "nt": ntype, "t": title, "c": content})
            print("+ notification", title[:14])

    # 10. 游客权益（用户 4）
    benefits = [
        (4, "creation_reward", "创意采用奖励（夜游灯会）", 50, 1),
        (4, "voucher", "首批体验券·夜游灯会", 88, 1),
        (4, "honor", "共创代表署名荣誉·云溪灯会", 0, 4),
    ]
    for uid, btype, title, amount, status in benefits:
        if not exists(conn, "SELECT 1 FROM user_benefits WHERE user_id=:u AND title=:t", u=uid, t=title):
            conn.execute(text(
                "INSERT INTO user_benefits (user_id, benefit_type, title, amount, status, valid_until) "
                "VALUES (:u, :b, :t, :a, :s, '2027-08-15')"),
                {"u": uid, "b": btype, "t": title, "a": amount, "s": status})
            print("+ benefit", title[:12])

    # 11. 机构认证（用户 2：创作者 + 运营方，均已通过）
    for org_type, name in [("creator", "梦回云溪工作室"), ("operator", "云溪演艺运营团队")]:
        if not exists(conn, "SELECT 1 FROM org_auth_materials WHERE user_id=2 AND org_type=:t", t=org_type):
            conn.execute(text(
                "INSERT INTO org_auth_materials (user_id, org_type, org_name, materials, review_status, review_comment, reviewed_at) "
                "VALUES (2, :t, :n, :m, 1, '资质齐全，予以通过', :now)"),
                {"t": org_type, "n": name, "m": json.dumps({"type": org_type, "files": ["license.jpg", "resume.pdf"]}, ensure_ascii=False), "now": now})
            print("+ org_auth", org_type)

    # 12. 审核记录与操作日志
    if not exists(conn, "SELECT 1 FROM audit_records WHERE target_type='scenic_auth'"):
        conn.execute(text(
            "INSERT INTO audit_records (target_type, target_id, action, reviewer_id, result, comment) "
            "VALUES ('scenic_auth', 1, 'approve', 1, 1, '材料齐全，予以通过')"))
        print("+ audit_record")
    logs = [
        (1, "scenic", "auth_submit", "scenic_auth", 1),
        (1, "scenic", "resource_publish", "scenic_resource", None),
        (1, "admin", "admission_pass", "project", 1),
        (1, "admin", "settlement_confirm", "settlement", None),
        (1, "trade", "verify_ticket", "order_ticket", None),
        (2, "creator", "plan_submit", "project_plan", None),
        (2, "operator", "project_take", "project", 1),
    ]
    for uid, mod, action, ttype, tid in logs:
        if not exists(conn, "SELECT 1 FROM operation_logs WHERE user_id=:u AND action=:a", u=uid, a=action):
            conn.execute(text(
                "INSERT INTO operation_logs (user_id, module, action, target_type, target_id) VALUES (:u, :m, :a, :t, :i)"),
                {"u": uid, "m": mod, "a": action, "t": ttype, "i": tid})
            print("+ log", action)

    # 13. 想法 1 补充意向金/内测支持（用户 4/5）
    for uid, stype, amt in [(4, 4, 20), (5, 5, None), (6, 3, None)]:
        if not exists(conn, "SELECT 1 FROM creation_supports WHERE creation_id=1 AND user_id=:u AND sup_type=:t", u=uid, t=stype):
            conn.execute(text(
                "INSERT INTO creation_supports (creation_id, user_id, sup_type, amount, status) VALUES (1, :u, :t, :a, 1)"),
                {"u": uid, "t": stype, "a": amt})
            if stype == 3:
                conn.execute(text("UPDATE creations SET intention_count = intention_count + 1 WHERE id=1"))
            elif stype == 4:
                conn.execute(text("UPDATE creations SET deposit_count = deposit_count + 1 WHERE id=1"))
            print("+ support", stype)

    # 14. 给游客用户 4/5/6 也补一条支持（已有则跳过）

    # 15. 社区讨论帖（游客端第一个 Tab）
    posts = [
        (4, "第一次去云溪古村夜游灯会，超沉浸！", "刚从云溪回来，灯会氛围绝了，NPC 特别入戏，河灯许愿环节真的会泪目。强烈建议晚上 8 点之后去，人少灯亮，拍照超级出片～", "体验分享", 2, 2, 1),
        (5, "周末组队去古戏台看沉浸式演出，有人一起吗", "打算周六晚上去看『云溪灯仙』沉浸式演艺，想找 3-4 个小伙伴一起，门票可以一起拼。有意向的评论区举手！", "组队约伴", 1, 1, 2),
        (6, "求攻略：云溪古村一日游怎么安排最合理？", "上午到古镇，想逛古街、看戏台、晚上参加灯会，求去过的小伙伴给点行程建议，第一次去怕踩坑～", "求助问答", 2, 1, 3),
        (2, "关于夜游灯会河灯许愿环节，想听听大家的感受", "作为『云溪灯仙』方案创作者，想听听大家体验后的真实感受：哪里最惊喜？哪里还可以改进？评论区畅所欲言～", "官方公告", 1, 0, 2),
    ]
    for uid, title, content, cat, likes, cmts, days_ago in posts:
        if not exists(conn, "SELECT 1 FROM community_posts WHERE title=:t", t=title):
            conn.execute(text(
                "INSERT INTO community_posts (user_id, title, content, category, like_count, comment_count, status, created_at, updated_at) "
                "VALUES (:u, :t, :c, :cat, :lk, :cm, 1, :ct, :ct)"),
                {"u": uid, "t": title, "c": content, "cat": cat, "lk": likes, "cm": cmts,
                 "ct": now - timedelta(days=days_ago)})
            print("+ community_post", title[:16])

    # 社区点赞（幂等）
    likes_rows = [(1, 5), (1, 6), (2, 4), (3, 4), (3, 5), (4, 4)]
    for pid, uid in likes_rows:
        if not exists(conn, "SELECT 1 FROM community_likes WHERE post_id=:p AND user_id=:u", p=pid, u=uid):
            conn.execute(text("INSERT INTO community_likes (post_id, user_id) VALUES (:p, :u)"), {"p": pid, "u": uid})
    # 社区评论
    comments_rows = [
        (1, 5, "同去！我上周也去了，许愿环节真的泪目，建议带个会拍照的朋友", 1),
        (1, 6, "求拍照机位推荐！河边廊道是不是最出片？", 1),
        (2, 4, "我也有兴趣，算我一个！", 1),
        (3, 2, "建议上午逛古街、下午看古戏台演出，晚上灯会压轴；中午可以在河边小吃街解决～", 1),
    ]
    for pid, uid, content, days_ago in comments_rows:
        if not exists(conn, "SELECT 1 FROM community_comments WHERE post_id=:p AND content=:c", p=pid, c=content):
            conn.execute(text(
                "INSERT INTO community_comments (post_id, user_id, content, status, created_at) VALUES (:p, :u, :c, 1, :ct)"),
                {"p": pid, "u": uid, "c": content, "ct": now - timedelta(days=days_ago)})
            print("+ community_comment", content[:12])

    # 16. 社交演示：好友关系 + 私聊消息（用户 4 = 游客端演示账号）
    friends = [(4, 5), (4, 6), (5, 6)]
    for a, b in friends:
        if not exists(conn, "SELECT 1 FROM friendships WHERE requester_id=:a AND addressee_id=:b", a=a, b=b):
            conn.execute(text(
                "INSERT INTO friendships (requester_id, addressee_id, status, created_at, updated_at) VALUES (:a, :b, 1, :ct, :ct)"),
                {"a": a, "b": b, "ct": now - timedelta(days=6)})
            print("+ friendship", a, "<->", b)
    if not exists(conn, "SELECT 1 FROM friendships WHERE requester_id=2 AND addressee_id=4"):
        conn.execute(text(
            "INSERT INTO friendships (requester_id, addressee_id, status, created_at, updated_at) VALUES (2, 4, 0, :ct, :ct)"),
            {"ct": now - timedelta(days=1)})
        print("+ friend_request 2 -> 4 (pending)")
    if not exists(conn, "SELECT 1 FROM friendships WHERE requester_id=4 AND addressee_id=3"):
        conn.execute(text(
            "INSERT INTO friendships (requester_id, addressee_id, status, created_at, updated_at) VALUES (4, 3, 0, :ct, :ct)"),
            {"ct": now - timedelta(hours=5)})
        print("+ friend_request 4 -> 3 (pending)")
    msgs = [
        (5, 4, "嗨，看到你也去了云溪灯会！", 2),
        (4, 5, "是啊，超好玩，下次一起呀", 2),
        (5, 4, "好呀，周六有场新的演出，一起去看？", 1),
        (4, 5, "行，到时候联系～", 1),
        (6, 4, "组队帖还缺人吗？我想加入！", 1),
        (4, 6, "缺！加你一个，周六见", 1),
    ]
    for frm, to, content, days_ago in msgs:
        if not exists(conn, "SELECT 1 FROM messages WHERE from_user_id=:f AND to_user_id=:t AND content=:c", f=frm, t=to, c=content):
            conn.execute(text(
                "INSERT INTO messages (from_user_id, to_user_id, content, is_read, created_at) VALUES (:f, :t, :c, FALSE, :ct)"),
                {"f": frm, "t": to, "c": content, "ct": now - timedelta(days=days_ago, hours=3)})
            print("+ message", frm, "->", to, content[:10])

    print("SEED DONE")
