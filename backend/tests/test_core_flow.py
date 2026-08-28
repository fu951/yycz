# -*- coding: utf-8 -*-
"""核心业务链路集成测试：认证 → 共创 → 交易 → 审核权限 → 聚合查询。
使用真实开发库（TestClient），测试账号均为随机手机号，不影响既有数据。"""


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_auth_register_login(client, phone):
    r = client.post("/api/v1/auth/register", json={"phone": phone, "code": "123456", "nickname": "注册测试"})
    assert r.json()["code"] == 0
    r = client.post("/api/v1/auth/login", json={"phone": phone, "code": "123456"})
    data = r.json()["data"]
    assert data["access_token"]
    assert data["refresh_token"]
    # 错误验证码
    r = client.post("/api/v1/auth/login", json={"phone": phone, "code": "000000"})
    assert r.status_code == 400


def test_creation_flow(client, tourist_headers):
    """发布「我想玩」→ 支持/收藏/评论 → 收藏列表可见。"""
    r = client.post("/api/v1/creation", json={
        "title": "想体验古镇夜间寻宝",
        "content": "希望4人组队，在古镇夜间体验寻宝任务，价格80元以内",
        "exp_type": "夜游",
        "with_whom": "朋友",
        "price_max": 80,
        "duration_min": 90,
    }, headers=tourist_headers)
    assert r.json()["code"] == 0
    cid = r.json()["data"]["id"]

    r = client.post(f"/api/v1/creation/{cid}/support", json={"sup_type": 1}, headers=tourist_headers)
    assert r.json()["data"]["supported"] is True
    r = client.post(f"/api/v1/creation/{cid}/support", json={"sup_type": 2}, headers=tourist_headers)
    assert r.json()["data"]["supported"] is True
    r = client.post(f"/api/v1/creation/{cid}/comments", json={"content": "建议加亲子场次"}, headers=tourist_headers)
    assert r.json()["code"] == 0
    assert r.json()["data"]["comment_id"] > 0

    r = client.get("/api/v1/creation/favorites", headers=tourist_headers)
    assert any(f["id"] == cid for f in r.json()["data"])


def test_trade_flow(client, tourist_headers, sellable_project):
    """下单 → 模拟支付 → 订单详情（电子凭证）→ 项目评价聚合。"""
    pid, sid = sellable_project
    assert pid is not None, "需要存在可售项目/场次"
    r = client.post("/api/v1/trade/orders", json={"project_id": pid, "session_id": sid, "quantity": 1}, headers=tourist_headers)
    assert r.json()["code"] == 0
    order = r.json()["data"]
    assert order["order_no"].startswith("O")

    r = client.post(f"/api/v1/trade/orders/{order['id']}/pay", headers=tourist_headers)
    assert r.json()["data"]["paid"] is True

    r = client.get(f"/api/v1/trade/orders/{order['id']}", headers=tourist_headers)
    detail = r.json()["data"]
    assert detail["tickets"], "应生成电子凭证"
    assert detail["invoice_status"] == 0

    # 发票申请
    r = client.post(f"/api/v1/trade/orders/{order['id']}/invoice", params={"title": "个人"}, headers=tourist_headers)
    assert r.json()["data"]["invoice_status"] == 1

    # 项目评价聚合（种子数据含已审核评价）
    r = client.get(f"/api/v1/trade/projects/{pid}/reviews")
    assert r.status_code == 200
    assert "avg_scores" in r.json()["data"]


def test_unauthorized_admin(client, tourist_headers):
    """无 platform 角色访问后台接口应 403。"""
    r = client.get("/api/v1/admin/stats", headers=tourist_headers)
    assert r.status_code == 403


def test_project_detail_aggregate(client):
    """项目详情包含场次；景区聚合详情包含资源/玩法/征集/评价。"""
    r = client.get("/api/v1/project")
    items = r.json()["data"]["items"]
    assert items
    pid = items[0]["id"]
    r = client.get(f"/api/v1/project/{pid}")
    assert "sessions" in r.json()["data"]

    r = client.get("/api/v1/scenic/areas")
    areas = r.json()["data"]["items"]
    assert areas
    r = client.get(f"/api/v1/scenic/areas/{areas[0]['id']}/detail")
    detail = r.json()["data"]
    assert "resources" in detail and "projects" in detail and "reviews" in detail


def test_notification_center(client, tourist_headers):
    """通知未读数与已读。"""
    r = client.get("/api/v1/user/notifications/unread-count", headers=tourist_headers)
    assert "unread" in r.json()["data"]
    r = client.post("/api/v1/user/notifications/read-all", headers=tourist_headers)
    assert r.json()["data"]["read_all"] is True
