# -*- coding: utf-8 -*-
import sys; sys.stdout.reconfigure(encoding='utf-8')
from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app)
def login(p):
    r = c.post('/api/v1/auth/login', json={"phone": p, "code": "123456"})
    return {"Authorization": "Bearer " + r.json()["data"]["access_token"]}
h = login("12345678901")

# 1. role filter
r1 = c.get("/api/v1/admin/users?role=tourist&page_size=5", headers=h)
print("tourist users:", r1.json()["data"]["total"])
r2 = c.get("/api/v1/admin/users?role=platform&page_size=5", headers=h)
print("platform users:", r2.json()["data"]["total"])

# 2. create user
r3 = c.post("/api/v1/admin/users", json={"phone": "13800000999", "nickname": "管理员新建", "role_codes": ["scenic", "tourist"]}, headers=h)
d = r3.json()["data"]
print("created user:", r3.status_code, "id=" + str(d["user_id"]), d["phone"], d["roles"])

# 3. verify it shows in filtered list
r4 = c.get("/api/v1/admin/users?role=scenic&page_size=10", headers=h)
scenic_ids = [i["id"] for i in r4.json()["data"]["items"]]
print("scenic users now:", scenic_ids)
