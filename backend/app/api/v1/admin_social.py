"""平台后台：社交管理 API（好友关系列表、消息列表）。"""
from fastapi import APIRouter, Depends
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.database import get_db
from app.models import Friendship, Message, User
from app.schemas.common import ok
from app.utils import simple_user as _simple_user

router = APIRouter(prefix="/admin/social", tags=["平台后台-社交管理"])

_FRIENDSHIP_STATUS = {0: "待同意", 1: "已是好友", 2: "已拒绝"}


@router.get("/friendships", summary="好友关系列表")
def list_friendships(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("platform")),
):
    items = db.scalars(
        select(Friendship).order_by(Friendship.id.desc()).limit(200)
    ).all()

    user_ids = set()
    for f in items:
        user_ids.add(f.requester_id)
        user_ids.add(f.addressee_id)
    users = {u.id: u for u in db.scalars(select(User).where(User.id.in_(user_ids))).all()} if user_ids else {}

    result = [{
        "id": f.id,
        "requester": _simple_user(users.get(f.requester_id)),
        "addressee": _simple_user(users.get(f.addressee_id)),
        "status": f.status,
        "status_label": _FRIENDSHIP_STATUS.get(f.status, str(f.status)),
        "created_at": f.created_at.isoformat() if f.created_at else None,
    } for f in items]
    return ok(result)


@router.get("/messages", summary="消息列表（支持搜索）")
def list_messages(
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("platform")),
):
    stmt = select(Message)
    if keyword:
        # 搜索消息内容
        stmt = stmt.where(Message.content.ilike(f"%{keyword}%"))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    messages = db.scalars(
        stmt.order_by(Message.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    user_ids = set()
    for m in messages:
        user_ids.add(m.from_user_id)
        user_ids.add(m.to_user_id)
    users = {u.id: u for u in db.scalars(select(User).where(User.id.in_(user_ids))).all()} if user_ids else {}

    items = [{
        "id": m.id,
        "from_user": _simple_user(users.get(m.from_user_id)),
        "to_user": _simple_user(users.get(m.to_user_id)),
        "content": (m.content[:200] if m.content else None) or ("[图片]" if m.image_url else None),
        "image_url": m.image_url,
        "is_read": m.is_read,
        "created_at": m.created_at.isoformat() if m.created_at else None,
    } for m in messages]
    return ok({"total": total, "items": items})
