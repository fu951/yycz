# -*- coding: utf-8 -*-
"""系统全链路检测：对照《APP功能大纲》MVP 首版，逐功能域验证 API 可用性。
覆盖：认证/实名 / 景区 / 共创 / 项目 / 交易 / 评价 / 个人中心 / 审核 / 用户管理 /
订单退款 / 立项准入 / 结算 / 合同 / 存证日志 / 通知 / 上传 / 站点配置 / 权限边界。
"""
import json

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _phone():
    import uuid
    return "139" + str(uuid.uuid4().int)[:8]


def _reg_login(phone, nickname="链路检测用户"):
    r = client.post("/api/v1/auth/register", json={"phone": phone, "code": "123456", "nickname": nickname})
    assert r.json()["code"] == 0
    r = client.post("/api/v1/auth/login", json={"phone": phone, "code": "123456"})
    token = r.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _login(phone):
    r = client.post("/api/v1/auth/login", json={"phone": phone, "code": "123456"})
    return {"Authorization": f"Bearer {r.json()['data']['access_token']}"}


def _verify(h, name="链路实名用户", id_no="110101199001011237"):
    """完成实名认证（购票前置条件）。"""
    r = client.post("/api/v1/user/real-name", json={"real_name": name, "id_card_no": id_no}, headers=h)
    assert r.json()["code"] == 0, r.text
    return r.json()["data"]


# ---------------------------------------------------------------- 认证
class TestAuth:
    def test_send_code(self):
        r = client.post("/api/v1/auth/send-code", json={"phone": _phone()})
        assert r.json()["code"] == 0

    def test_register_login_refresh_me(self):
        phone = _phone()
        h = _reg_login(phone)
        r = client.get("/api/v1/auth/me", headers=h)
        assert r.json()["data"]["phone"] == phone
        assert "tourist" in r.json()["data"]["roles"]
        r = client.post("/api/v1/auth/refresh", params={"refresh_token": client.post(
            "/api/v1/auth/login", json={"phone": phone, "code": "123456"}).json()["data"]["refresh_token"]})
        assert r.json()["data"]["access_token"]

    def test_password_login(self):
        phone = _phone()
        client.post("/api/v1/auth/register", json={"phone": phone, "code": "123456", "password": "Passw0rd!"})
        r = client.post("/api/v1/auth/login/password", json={"phone": phone, "password": "Passw0rd!"})
        assert r.json()["data"]["access_token"]

    def test_real_name(self):
        """实名认证：非法身份证拒绝、合法通过、状态查询脱敏、重复提交幂等。"""
        h = _reg_login(_phone())
        # 非法的身份证（校验位不符）应 400
        r = client.post("/api/v1/user/real-name", json={"real_name": "张三", "id_card_no": "110101199001011234"}, headers=h)
        assert r.status_code == 400, "校验位不符的身份证号应被拒绝"
        # 合法的 18 位身份证（校验位正确）
        r = client.post("/api/v1/user/real-name", json={"real_name": "张三", "id_card_no": "110101199001011237"}, headers=h)
        assert r.json()["data"]["verified"] is True
        assert r.json()["data"]["id_card_no_masked"] == "110101********1237", "身份证号应脱敏返回"
        r = client.get("/api/v1/user/real-name", headers=h)
        assert r.json()["data"]["real_name"] == "张三"
        assert "1237" in r.json()["data"]["id_card_no_masked"]
        # 已实名后重复提交应幂等返回
        r = client.post("/api/v1/user/real-name", json={"real_name": "李四", "id_card_no": "110101199001011237"}, headers=h)
        assert r.json()["data"]["real_name"] == "张三", "已实名用户不应被覆盖"
        # 个人中心可看到实名状态
        r = client.get("/api/v1/auth/me", headers=h)
        assert r.json()["data"]["real_name_verified"] is True
        assert r.json()["data"]["id_card_no_masked"].endswith("1237")

    def test_order_requires_real_name(self):
        """购票前置：未实名游客下单应 400，实名后可下单（大纲：购票须实名）。"""
        h = _reg_login(_phone())
        # 找一个可售场次
        sellable = None
        for p in client.get("/api/v1/project", params={"page_size": 100}).json()["data"]["items"]:
            if p["status"] not in ("operating", "beta") or not p.get("admission_passed"):
                continue
            sess = client.get(f"/api/v1/project/{p['id']}/sessions").json()["data"]
            sellable = next((s for s in sess if s["remaining"] > 0), None)
            if sellable:
                pid = p["id"]
                break
        if not sellable:
            pytest.skip("无可售场次")
        # 未实名 → 400
        r = client.post("/api/v1/trade/orders", json={"project_id": pid, "session_id": sellable["id"], "quantity": 1}, headers=h)
        assert r.status_code == 400
        # 实名后 → 下单成功，凭证默认使用实名姓名
        _verify(h, name="张三")
        r = client.post("/api/v1/trade/orders", json={"project_id": pid, "session_id": sellable["id"], "quantity": 1}, headers=h)
        assert r.json()["code"] == 0
        d = client.get(f"/api/v1/trade/orders/{r.json()['data']['id']}", headers=h).json()["data"]
        assert d["tickets"][0]["holder_name"] == "张三", "凭证应默认使用实名姓名"


# ---------------------------------------------------------------- 景区
class TestScenic:
    def test_list_detail_aggregate(self):
        r = client.get("/api/v1/scenic/areas")
        assert r.json()["code"] == 0
        items = r.json()["data"]["items"]
        assert items, "需要至少一个已认证景区"
        aid = items[0]["id"]
        r = client.get(f"/api/v1/scenic/areas/{aid}")
        assert r.json()["data"]["name"]
        r = client.get(f"/api/v1/scenic/areas/{aid}/detail")
        d = r.json()["data"]
        for k in ("area", "resources", "projects", "creations", "reviews", "avg_scores"):
            assert k in d


# ---------------------------------------------------------------- 共创
class TestCreation:
    def test_create_support_comment_favorite(self):
        h = _reg_login(_phone())
        r = client.post("/api/v1/creation", json={
            "title": "链路检测·想体验夜游灯会", "content": "希望参与沉浸式夜游体验",
            "exp_type": "夜游", "with_whom": "朋友", "price_max": 100, "duration_min": 60,
            "internal_test_willing": True, "refundable_deposit_willing": True,
        }, headers=h)
        cid = r.json()["data"]["id"]
        for sup in (1, 2, 3, 4, 5):
            r = client.post(f"/api/v1/creation/{cid}/support", json={"sup_type": sup}, headers=h)
            assert r.json()["data"]["supported"] is True
        r = client.post(f"/api/v1/creation/{cid}/comments", json={"content": "链路检测评论"}, headers=h)
        assert r.json()["data"]["comment_id"] > 0
        r = client.get("/api/v1/creation/favorites", headers=h)
        assert any(f["id"] == cid for f in r.json()["data"])
        r = client.get("/api/v1/creation/mine/supports", headers=h)
        assert len(r.json()["data"]) >= 5
        r = client.get(f"/api/v1/creation/{cid}")
        assert r.json()["data"]["id"] == cid
        r = client.get("/api/v1/creation", params={"sort": "hot"})
        assert r.json()["data"]["total"] >= 1


# ---------------------------------------------------------------- 项目
class TestProject:
    def test_list_detail_sessions_stages(self):
        r = client.get("/api/v1/project")
        items = r.json()["data"]["items"]
        assert items
        pid = items[0]["id"]
        r = client.get(f"/api/v1/project/{pid}")
        assert "sessions" in r.json()["data"]
        r = client.get(f"/api/v1/project/{pid}/sessions")
        assert isinstance(r.json()["data"], list)
        r = client.get(f"/api/v1/project/{pid}/stages")
        assert isinstance(r.json()["data"], list)


# ---------------------------------------------------------------- 交易
class TestTrade:
    def test_order_pay_detail_invoice(self):
        h = _reg_login(_phone())
        r = client.get("/api/v1/project", params={"page_size": 100})
        fallback_pid = None
        pid = None
        sellable = []
        for p in r.json()["data"]["items"]:
            if p["status"] not in ("operating", "beta") or not p.get("admission_passed"):
                continue
            fallback_pid = fallback_pid or p["id"]
            sess = client.get(f"/api/v1/project/{p['id']}/sessions").json()["data"]
            sellable = [s for s in sess if s["remaining"] > 0]
            if sellable:
                pid = p["id"]
                break
        if not pid and fallback_pid:
            # 运营项目场次售罄时补建场次
            import datetime
            day = (datetime.date.today() + datetime.timedelta(days=7)).isoformat()
            r = client.post(f"/api/v1/scenic/me/projects/{fallback_pid}/sessions",
                            params={"session_date": day, "start_time": "19:00", "end_time": "21:00", "capacity": 50, "price": 128},
                            headers=_login("13800000003"))
            assert r.json()["code"] == 0
            pid = fallback_pid
            sellable = client.get(f"/api/v1/project/{pid}/sessions").json()["data"]
        assert sellable, "应存在可售场次"
        _verify(h)  # 购票前置：实名认证
        r = client.post("/api/v1/trade/orders", json={"project_id": pid, "session_id": sellable[0]["id"], "quantity": 1}, headers=h)
        order = r.json()["data"]
        assert order["order_no"]
        r = client.post(f"/api/v1/trade/orders/{order['id']}/pay", headers=h)
        assert r.json()["data"]["paid"] is True
        r = client.get(f"/api/v1/trade/orders/{order['id']}", headers=h)
        d = r.json()["data"]
        assert d["tickets"], "电子凭证应已生成"
        r = client.post(f"/api/v1/trade/orders/{order['id']}/invoice", params={"title": "个人"}, headers=h)
        assert r.json()["data"]["invoice_status"] == 1
        r = client.get("/api/v1/trade/orders", headers=h)
        assert r.json()["data"]["total"] >= 1

    def test_review_requires_verified(self):
        """评价需关联已核销订单（大纲：评价关联真实订单防虚假评价）。"""
        h = _reg_login(_phone())
        r = client.post("/api/v1/trade/reviews", json={
            "order_id": 1, "fun_score": 5, "service_score": 5, "price_score": 4, "safety_score": 5, "recommend": True,
        }, headers=h)
        assert r.status_code in (400, 404), "非本人/未核销订单应被拒绝"


# ---------------------------------------------------------------- 个人中心
class TestUserCenter:
    def test_benefits_notifications(self):
        h = _reg_login(_phone())
        r = client.get("/api/v1/user/benefits", headers=h)
        assert isinstance(r.json()["data"], list)
        r = client.get("/api/v1/user/notifications", headers=h)
        assert isinstance(r.json()["data"], list)
        r = client.get("/api/v1/user/notifications/unread-count", headers=h)
        assert "unread" in r.json()["data"]
        r = client.post("/api/v1/user/notifications/read-all", headers=h)
        assert r.json()["data"]["read_all"] is True
        r = client.get("/api/v1/user/creations", headers=h)
        assert isinstance(r.json()["data"], list)


# ---------------------------------------------------------------- 系统后台
class TestAdmin:
    def test_stats(self):
        r = client.get("/api/v1/admin/stats", headers=_login("13800000001"))
        d = r.json()["data"]
        for k in ("user_total", "creation_total", "project_total", "order_total", "order_paid_amount"):
            assert k in d

    def test_audit_list_and_decide(self):
        h = _login("13800000001")
        r = client.get("/api/v1/admin/audits", headers=h)
        assert isinstance(r.json()["data"], list)
        # 新建创意并审核通过
        h2 = _reg_login(_phone())
        cid = client.post("/api/v1/creation", json={"title": "待审核创意", "content": "内容"}, headers=h2).json()["data"]["id"]
        r = client.post("/api/v1/admin/audits/decide", json={"target_type": "creation", "target_id": cid, "result": 1, "comment": "通过"}, headers=h)
        assert r.json()["data"]["decided"] is True
        r = client.get(f"/api/v1/creation/{cid}")
        assert r.json()["data"]["audit_status"] == 1

    def test_users_and_status(self):
        h = _login("13800000001")
        r = client.get("/api/v1/admin/users", headers=h)
        assert r.json()["data"]["total"] >= 1
        uid = r.json()["data"]["items"][0]["id"]
        r = client.put(f"/api/v1/admin/users/{uid}/status", json={"status": 0}, headers=h)
        assert r.json()["data"]["status"] == 0
        client.put(f"/api/v1/admin/users/{uid}/status", json={"status": 1}, headers=h)

    def test_orders_refunds_detail(self):
        h = _login("13800000001")
        r = client.get("/api/v1/admin/orders", headers=h)
        assert r.json()["data"]["items"], "需要已有订单"
        oid = r.json()["data"]["items"][0]["id"]
        r = client.get(f"/api/v1/admin/orders/{oid}", headers=h)
        d = r.json()["data"]
        assert d["order_no"] and d["buyer"] and d["project"]
        r = client.get("/api/v1/admin/refunds", headers=h)
        assert isinstance(r.json()["data"], list)

    def test_project_admission_settlement_contract(self):
        h = _login("13800000001")
        # 立项
        r = client.post("/api/v1/admin/projects", json={"title": "链路检测项目", "description": "测试", "price": 88}, headers=h)
        pid = r.json()["data"]["id"]
        # 准入
        r = client.post(f"/api/v1/admin/projects/{pid}/admission", headers=h)
        assert r.json()["data"]["admission_passed"] is True
        # 详情（阶段/方案/订单统计）
        r = client.get(f"/api/v1/admin/projects/{pid}", headers=h)
        assert r.json()["data"]["admission_checklist"]
        # 结算：新建项目无收入，毛利<=0 不分账（业务规则）；对已有收入的项目验证分账明细
        r = client.post("/api/v1/admin/settlements", params={"project_id": pid, "cost_amount": 10}, headers=h)
        sid = r.json()["data"]["settlement_id"]
        r = client.post(f"/api/v1/admin/settlements/{sid}/confirm", headers=h)
        assert r.json()["data"]["status"] == "settled"
        paid_pid = client.get("/api/v1/admin/orders", headers=h).json()["data"]["items"][0]["project_id"]
        r = client.post("/api/v1/admin/settlements", params={"project_id": paid_pid, "cost_amount": 0}, headers=h)
        paid_sid = r.json()["data"]["settlement_id"]
        records = client.get(f"/api/v1/admin/settlements/{paid_sid}/records", headers=h).json()["data"]
        if r.json()["data"]["gross_profit"] > 0:
            assert records, "有收入项目应生成分账明细"
        # 合同
        r = client.post("/api/v1/admin/contracts", json={
            "project_id": pid, "contract_type": "项目合同",
            "parties": [{"party": "链路检测景区"}, {"party": "游愿平台"}],
        }, headers=h)
        cid = r.json()["data"]["contract_id"]
        r = client.post(f"/api/v1/admin/contracts/{cid}/sign", headers=h)
        assert r.json()["data"]["status"] == "signed"
        r = client.get("/api/v1/admin/contracts", headers=h)
        assert any(c["id"] == cid for c in r.json()["data"])

    def test_evidence_logs(self):
        h = _login("13800000001")
        r = client.get("/api/v1/admin/evidence", headers=h)
        assert r.json()["data"], "结算确认/合同签署应产生存证"
        r = client.get("/api/v1/admin/logs", headers=h)
        assert isinstance(r.json()["data"], list)
        if r.json()["data"]:
            lid = r.json()["data"][0]["id"]
            r = client.get(f"/api/v1/admin/logs/{lid}", headers=h)
            assert "operator" in r.json()["data"]

    def test_notify_and_config(self):
        h = _login("13800000001")
        phone = _phone()
        h2 = _reg_login(phone)
        uid = client.get("/api/v1/auth/me", headers=h2).json()["data"]["id"]
        r = client.post("/api/v1/admin/notify", params={"user_id": uid, "title": "链路检测通知", "content": "内容"}, headers=h)
        assert r.json()["data"]["sent"] is True
        # 站点配置（内容管理，大纲：图片由后台配置）
        r = client.put("/api/v1/admin/configs/home_banner", json={"image_url": "http://x/y.jpg", "title": "检测Banner"}, headers=h)
        assert r.json()["data"]["updated"] is True
        r = client.get("/api/v1/site/config/home_banner")
        assert r.json()["data"]["title"] == "检测Banner"


# ---------------------------------------------------------------- 上传
class TestUpload:
    def test_upload_image(self):
        h = _login("13800000001")
        r = client.post("/api/v1/upload", files={"file": ("t.jpg", b"\xff\xd8\xff\xe0test", "image/jpeg")}, headers=h)
        assert r.json()["code"] == 0
        url = r.json()["data"]["url"]
        assert url.startswith("/uploads/")
        r = client.get(url)
        assert r.status_code == 200

    def test_upload_unsupported(self):
        h = _login("13800000001")
        r = client.post("/api/v1/upload", files={"file": ("x.svg", b"<svg/>", "image/svg+xml")}, headers=h)
        assert r.status_code == 400, "svg 应被拒绝"


# ---------------------------------------------------------------- 权限边界
class TestPermission:
    def test_platform_cannot_tourist(self):
        """系统管理员账号：禁止游客端与用户工作台（大纲：账号无权去其他端）。"""
        h = _login("13800000001")
        # 后台接口可用
        assert client.get("/api/v1/admin/stats", headers=h).status_code == 200
        # 用户工作台角色接口应 403
        assert client.get("/api/v1/scenic/me", headers=h).status_code == 403

    def test_scenic_admin_boundary(self):
        h = _login("13800000003")
        assert client.get("/api/v1/scenic/me", headers=h).status_code == 200
        assert client.get("/api/v1/admin/stats", headers=h).status_code == 403

    def test_tourist_boundary(self):
        h = _reg_login(_phone())
        assert client.get("/api/v1/admin/stats", headers=h).status_code == 403
        assert client.get("/api/v1/scenic/me", headers=h).status_code == 403
        # 游客可浏览公开内容
        assert client.get("/api/v1/project").status_code == 200


# ---------------------------------------------------------------- 后台完善功能
class TestBackofficeComplete:
    def test_scenic_orders_view(self):
        """景区端：查看自己项目订单（大纲：场次与订单查看）。"""
        h = _login("13800000003")
        r = client.get("/api/v1/scenic/me/orders", headers=h)
        assert r.json()["code"] == 0
        d = r.json()["data"]
        assert "total" in d and "items" in d
        if d["items"]:
            o = d["items"][0]
            for k in ("order_no", "project_title", "buyer", "payable_amount", "status", "verified"):
                assert k in o

    def test_scenic_settlement_confirm(self):
        """景区端：查看结算单并确认对账（大纲：对账和结算确认）。"""
        h = _login("13800000003")
        r = client.get("/api/v1/scenic/me/settlements", headers=h)
        assert r.json()["code"] == 0
        items = r.json()["data"]
        pending = [s for s in items if s["status"] == 0]
        if not pending:
            # 创建一个待确认结算单（平台为景区项目建结算）
            hp = _login("13800000001")
            orders = client.get("/api/v1/admin/orders", headers=hp).json()["data"]["items"]
            pid = orders[0]["project_id"]
            r = client.post("/api/v1/admin/settlements", params={"project_id": pid, "cost_amount": 0}, headers=hp)
            assert r.json()["code"] == 0
            pending = [s for s in client.get("/api/v1/scenic/me/settlements", headers=h).json()["data"] if s["status"] == 0]
        assert pending, "应存在可确认的结算单"
        sid = pending[0]["id"]
        r = client.post(f"/api/v1/scenic/me/settlements/{sid}/confirm", headers=h)
        assert r.json()["data"]["status"] == "confirmed"
        # 重复确认应 400
        r = client.post(f"/api/v1/scenic/me/settlements/{sid}/confirm", headers=h)
        assert r.status_code == 400

    def test_admin_issue_invoice(self):
        """系统后台：发票处理（已申请 → 开票 + 发票号）。"""
        hp = _login("13800000001")
        # 找一个已申请发票的订单（没有则走完整链路造一个）
        orders = client.get("/api/v1/admin/orders", headers=hp).json()["data"]["items"]
        target = next((o for o in orders if o["status"] == 2), None)
        if target is None:
            # 造订单：游客下单支付核销申请发票
            h = _reg_login(_phone())
            _verify(h)  # 购票前置：实名认证
            r = client.get("/api/v1/project")
            for p in r.json()["data"]["items"]:
                if p["status"] == "operating" and p.get("admission_passed"):
                    sess = [s for s in client.get(f"/api/v1/project/{p['id']}/sessions").json()["data"] if s["remaining"] > 0]
                    if sess:
                        o = client.post("/api/v1/trade/orders", json={"project_id": p["id"], "session_id": sess[0]["id"], "quantity": 1}, headers=h).json()["data"]
                        client.post(f"/api/v1/trade/orders/{o['id']}/pay", headers=h)
                        d = client.get(f"/api/v1/trade/orders/{o['id']}", headers=h).json()["data"]
                        client.post(f"/api/v1/trade/tickets/{d['tickets'][0]['ticket_no']}/verify", headers=_login("13800000003"))
                        client.post(f"/api/v1/trade/orders/{o['id']}/invoice", params={"title": "公司"}, headers=h)
                        target = o
                        break
        assert target, "应存在可开票订单"
        r = client.post(f"/api/v1/admin/orders/{target['id']}/invoice", headers=hp)
        assert r.json()["data"]["invoice_status"] == 2
        assert r.json()["data"]["invoice_no"].startswith("INV")
        # 重复开票 400
        r = client.post(f"/api/v1/admin/orders/{target['id']}/invoice", headers=hp)
        assert r.status_code == 400
