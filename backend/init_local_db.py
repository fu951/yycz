"""初始化本地SQLite数据库：建表 + 填充种子数据。"""
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
os.chdir(Path(__file__).parent)

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session
from app.core.database import Base
from app.core.security import hash_password

DB_PATH = Path(__file__).parent / "local.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# 删除旧库
if DB_PATH.exists():
    DB_PATH.unlink()
    print("[OK] deleted old db")

engine = create_engine(DATABASE_URL, echo=False)

# SQLite: BigInt主键需要特殊处理才支持自增
@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_conn, connection_record):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

# 建表前，将所有 BigInteger primary_key 替换为 autoincrement
import app.models  # noqa - 触发所有模型注册

print("[..] creating tables...")
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)
print("[OK] tables created")

# 手动插入种子数据，为所有需要id的记录设置id
from sqlalchemy.orm import Session

with engine.begin() as conn:
    # 角色
    conn.execute(text("INSERT INTO roles (id, code, name) VALUES (1, 'tourist', '游客')"))
    conn.execute(text("INSERT INTO roles (id, code, name) VALUES (2, 'scenic', '景区')"))
    conn.execute(text("INSERT INTO roles (id, code, name) VALUES (3, 'creator', '创作者')"))
    conn.execute(text("INSERT INTO roles (id, code, name) VALUES (4, 'operator', '运营方')"))
    conn.execute(text("INSERT INTO roles (id, code, name) VALUES (5, 'platform', '平台管理')"))
    print("[OK] roles")

    # 用户
    pw = hash_password("123456")
    users = [
        (1, "13812345678", pw, "叶水金", "叶水金", 1),
        (2, "13900001111", pw, "林小野", None, 1),
        (3, "13900002222", pw, "苏晚晴", None, 1),
        (4, "13900003333", pw, "陈屿风", None, 1),
        (5, "13900004444", pw, "景区管理员", "张管理", 1),
        (6, "13900005555", pw, "创作者阿飞", "李飞", 1),
        (7, "13900006666", pw, "运营方小王", "王运营", 1),
        (8, "13900007777", pw, "平台管理员", "管理员", 1),
    ]
    for uid, phone, pwd, nick, rn, rnv in users:
        conn.execute(text(
            "INSERT INTO users (id, phone, password_hash, nickname, real_name, real_name_verified, status) "
            "VALUES (:id, :phone, :pw, :nick, :rn, :rnv, 1)"
        ), {"id": uid, "phone": phone, "pw": pwd, "nick": nick, "rn": rn, "rnv": rnv})
    print("[OK] users")

    # 用户角色
    user_roles = [(1,1),(2,1),(3,1),(4,1),(5,2),(6,3),(7,4),(8,5)]
    for uid, rid in user_roles:
        conn.execute(text("INSERT INTO user_roles (user_id, role_id) VALUES (:u, :r)"), {"u": uid, "r": rid})
    print("[OK] user_roles")

    # 景区
    scenics = [
        (1, "石林风景区", "云南", "昆明", "石林",
         "石林风景区是世界自然遗产，被誉为天下第一奇观。景区由大石林、小石林、步哨山等片区组成。",
         "08:00-18:00", "¥130", 2, 1),
        (2, "大理古城", "云南", "大理", "大理市",
         "大理古城位于云南省大理白族自治州大理市，始建于明洪武十五年。",
         "全天开放", "免费", 2, 1),
        (3, "丽江古城", "云南", "丽江", "古城区",
         "丽江古城位于云南省丽江市古城区，又名大研古城。",
         "全天开放", "免费", 2, 1),
        (4, "虎跳峡", "云南", "丽江", "玉龙县",
         "虎跳峡是世界上落差最大的峡谷之一，以险著称。",
         "08:00-16:30", "¥65", 2, 1),
    ]
    for sid, name, prov, city, dist, desc, hours, ticket, cert, st in scenics:
        conn.execute(text(
            "INSERT INTO scenic_areas (id, name, province, city, district, description, business_hours, ticket_info, cert_status, status) "
            "VALUES (:id, :name, :prov, :city, :dist, :desc, :hours, :ticket, :cert, :st)"
        ), {"id": sid, "name": name, "prov": prov, "city": city, "dist": dist, "desc": desc, "hours": hours, "ticket": ticket, "cert": cert, "st": st})
    print("[OK] scenic_areas")

    # 社区帖子
    posts = [
        (1, 2, "翠湖公园的红嘴鸥又回来了！最佳观赏时间攻略",
         "每年冬天红嘴鸥都会从西伯利亚飞来翠湖，今年比往年早了一周。早上8-10点是最佳投喂时间。",
         "游记攻略", 328, 56),
        (2, 3, "参加了剪艺新生的扎染体验，太治愈了！",
         "在周城村跟着白族阿婆学了一下午扎染，从捆扎到染色到拆线，每一步都充满惊喜。",
         "体验分享", 189, 34),
        (3, 4, "虎跳峡高路徒步完整攻略（附装备清单）",
         "两天一夜的高路徒步，从桥头到中虎跳再到Tinas，全程风景震撼。",
         "游记攻略", 512, 87),
        (4, 2, "昆明老街隐藏的过桥米线老店，排队2小时值不值？",
         "在南屏街转角处发现一家30年老店，汤底是用鸡油封的，那个鲜香只能说排队也认了！",
         "美食探店", 215, 43),
    ]
    for pid, uid, title, content, cat, lc, cc in posts:
        conn.execute(text(
            "INSERT INTO community_posts (id, user_id, title, content, category, like_count, comment_count, is_pinned, status) "
            "VALUES (:id, :uid, :title, :content, :cat, :lc, :cc, 0, 1)"
        ), {"id": pid, "uid": uid, "title": title, "content": content, "cat": cat, "lc": lc, "cc": cc})
    print("[OK] community_posts")

    # 共创想法 (用ORM以避免遗漏NOT NULL字段)
    from app.models.creation import Creation
    creations_data = [
        {"id": 1, "user_id": 2, "title": "我想玩 - 洱海骑行日落之旅", "content": "希望能沿着洱海骑行，在才村码头看日落",
         "exp_type": "我想玩", "support_count": 86, "intention_count": 12, "status": "active", "is_confirmed": True, "audit_status": 1},
        {"id": 2, "user_id": 4, "title": "我想玩 - 丽江古城非遗手作一日游", "content": "想体验东巴纸制作、银器锻造和纳西刺绣",
         "exp_type": "我想玩", "support_count": 52, "intention_count": 8, "status": "active", "is_confirmed": True, "audit_status": 1},
        {"id": 3, "user_id": 3, "title": "苍山洱海亲子自然课堂", "content": "带孩子去苍山看植物、洱海观鸟",
         "exp_type": "我想玩", "support_count": 35, "intention_count": 5, "status": "active", "is_confirmed": True, "audit_status": 1},
    ]
    for cd in creations_data:
        conn.execute(text(
            "INSERT INTO creations (id, user_id, title, content, exp_type, support_count, intention_count, "
            "reference_urls, internal_test_willing, refundable_deposit_willing, be_representative_willing, "
            "deposit_count, view_count, is_confirmed, status, audit_status) "
            "VALUES (:id, :uid, :title, :content, :exp, :sc, :ic, '[]', 0, 0, 0, 0, 0, 1, 'active', 1)"
        ), {"id": cd["id"], "uid": cd["user_id"], "title": cd["title"], "content": cd["content"], "exp": cd["exp_type"], "sc": cd["support_count"], "ic": cd["intention_count"]})
    print("[OK] creations")

    # --- 项目 (audit_status=1 已审核通过) ---
    projects = [
        (1, 1, '石林奇观 · 地质探索之旅', '跟随地质专家深入石林腹地，探秘2.7亿年前的海底世界。', 1, 5, 6, '亲子 · 户外爱好者', 168.00, '2026-09-01', 'operating', 1, None, '净收益的15%归创意提供者，10%归创作者，5%归运营方。', None, 'v1.0 · 项目正式上线'),
        (2, 2, '洱海骑行日落之旅', '沿着洱海生态廊道骑行，在才村码头看绝美日落。', 2, 6, 7, '年轻人 · 摄影爱好者', 98.00, '2026-09-15', 'operating', 1, None, '净收益的15%归创意提供者，10%归创作者，5%归运营方。', None, 'v1.0 · 项目正式上线'),
        (3, 3, '剪艺新生 · 扎染体验工坊', '跟着白族阿婆学扎染，从捆扎到染色，亲手制作独一无二的扎染作品。', 3, 6, 7, '文化爱好者 · 亲子', 128.00, '2026-10-01', 'beta', 1, None, '净收益的20%归创作者，10%归运营方。', None, 'v1.0 · 项目正式立项'),
    ]
    for pid, cid, title, desc, sid, crid, opid, tu, price, exp, st, ap, tp, rev, risk, log in projects:
        conn.execute(text(
            "INSERT INTO projects (id, creation_id, title, description, scenic_area_id, creator_id, operator_id, "
            "target_users, price, expected_launch, status, admission_passed, test_plan, revenue_share_principle, "
            "risk_refund_desc, update_log, admission_checklist, audit_status) "
            "VALUES (:id, :cid, :title, :desc, :sid, :crid, :opid, :tu, :price, :exp, :st, :ap, :tp, :rev, :risk, :log, '{}', 1)"
        ), {"id": pid, "cid": cid, "title": title, "desc": desc, "sid": sid, "crid": crid, "opid": opid,
            "tu": tu, "price": price, "exp": exp, "st": st, "ap": ap, "tp": tp, "rev": rev, "risk": risk, "log": log})
    print("[OK] projects")

    # --- 项目场次 ---
    sessions = [
        (1, 1, '2026-09-06', '09:00', '12:00', 20, 12, 168.00, 1),
        (2, 1, '2026-09-07', '14:00', '17:00', 20, 15, 168.00, 1),
        (3, 1, '2026-09-13', '09:00', '12:00', 20, 20, 158.00, 1),
        (4, 2, '2026-09-20', '15:00', '18:00', 15, 8, 98.00, 1),
        (5, 2, '2026-09-21', '15:00', '18:00', 15, 15, 98.00, 1),
        (6, 3, '2026-10-03', '09:30', '12:30', 10, 3, 128.00, 1),
        (7, 3, '2026-10-04', '14:00', '17:00', 10, 10, 128.00, 1),
    ]
    for sid, pid, sdate, stime, etime, cap, rem, price, st in sessions:
        conn.execute(text(
            "INSERT INTO project_sessions (id, project_id, session_date, start_time, end_time, "
            "capacity, remaining, price, status) "
            "VALUES (:id, :pid, :sdate, :stime, :etime, :cap, :rem, :price, :st)"
        ), {"id": sid, "pid": pid, "sdate": sdate, "stime": stime, "etime": etime,
            "cap": cap, "rem": rem, "price": price, "st": st})
    print("[OK] project_sessions")

    # --- 订单 (关联项目1-石林，场次1-已支付/场次2-已核销) ---
    # order 1: 已支付(status=1), 项目1场次1, 168元
    # order 2: 已核销(status=2), 项目1场次2, 168元
    orders = [
        (1, "YW20260818001", 1, 1, 1, 1, 168.00, 168.00, 0, 168.00, 1, "wechat", "2026-08-18 10:00:00", "[1]", 0),
        (2, "YW20260810003", 1, 1, 2, 1, 168.00, 168.00, 0, 168.00, 2, "wechat", "2026-08-10 09:30:00", "[2]", 0),
    ]
    for oid, order_no, uid, proj_id, sess_id, qty, up, amt, disc, pay, st, pm, paid, vid, inv in orders:
        conn.execute(text(
            "INSERT INTO orders (id, order_no, user_id, project_id, session_id, quantity, unit_price, amount, "
            "discount_amount, payable_amount, status, pay_method, paid_at, voucher_ids, invoice_status) "
            "VALUES (:id, :ono, :uid, :pid, :sid, :qty, :up, :amt, :disc, :pay, :st, :pm, :paid, :vid, :inv)"
        ), {"id": oid, "ono": order_no, "uid": uid, "pid": proj_id, "sid": sess_id, "qty": qty,
            "up": up, "amt": amt, "disc": disc, "pay": pay, "st": st, "pm": pm, "paid": paid, "vid": vid, "inv": inv})
    print("[OK] orders")

    # --- 电子凭证 (order_tickets) ---
    tickets = [
        (1, 1, "TY20260818001", 1, 1, "叶水金", 0, "QR_TY20260818001", None),
        (2, 2, "TY20260810001", 1, 2, "叶水金", 1, "QR_TY20260810001", "2026-08-10 10:00:00"),
    ]
    for tid, oid, tno, uid, sess_id, holder, st, qr, used in tickets:
        conn.execute(text(
            "INSERT INTO order_tickets (id, order_id, ticket_no, user_id, session_id, holder_name, status, qr_code, used_at) "
            "VALUES (:id, :oid, :tno, :uid, :sid, :holder, :st, :qr, :used)"
        ), {"id": tid, "oid": oid, "tno": tno, "uid": uid, "sid": sess_id, "holder": holder, "st": st, "qr": qr, "used": used})
    print("[OK] order_tickets")

print("\n[DONE] Local SQLite database initialized!")
print(f"  Path: {DB_PATH}")
print(f"  Test account: 13812345678 / 123456")
