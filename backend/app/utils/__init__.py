"""公共工具函数。"""
from app.models import User


def simple_user(u: User | None) -> dict:
    """序列化用户为精简 dict（用于管理后台列表）。"""
    return {"id": u.id, "nickname": u.nickname, "phone": u.phone} if u else None
