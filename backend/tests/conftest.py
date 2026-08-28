# -*- coding: utf-8 -*-
"""pytest 共享 fixture：FastAPI TestClient（连接真实开发库）。"""
import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def phone():
    """生成唯一测试手机号，避免重复注册冲突。"""
    return "139" + str(uuid.uuid4().int)[:8]


@pytest.fixture
def tourist_headers(client, phone):
    """注册并登录一个游客（自动完成实名认证，符合"购票须实名"业务规则），返回携带 token 的请求头。"""
    client.post("/api/v1/auth/register", json={"phone": phone, "code": "123456", "nickname": "测试游客"})
    r = client.post("/api/v1/auth/login", json={"phone": phone, "code": "123456"})
    token = r.json()["data"]["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    # 实名认证（使用校验位合法的测试身份证号）
    r = client.post("/api/v1/user/real-name", json={"real_name": "测试游客", "id_card_no": "110101199001011237"}, headers=h)
    assert r.status_code == 200, r.text
    return h


def first_sellable_project(client):
    """返回第一个正式运营且有可售场次的项目 (project_id, session_id)。"""
    r = client.get("/api/v1/project")
    for p in r.json()["data"]["items"]:
        if p["status"] not in ("operating", "beta") or not p.get("admission_passed"):
            continue
        d = client.get(f"/api/v1/project/{p['id']}").json()["data"]
        for s in d.get("sessions", []):
            if s["remaining"] > 0 and s["status"] != 3:
                return p["id"], s["id"]
    return None, None


@pytest.fixture
def sellable_project(client):
    """可售项目与场次 (project_id, session_id)。"""
    return first_sellable_project(client)
