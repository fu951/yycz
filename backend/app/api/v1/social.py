"""社交 API：好友申请、好友列表、私聊消息（联系人 Tab）。"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import BlockedUser, Friendship, Message, Report, User
from app.schemas.common import ok

router = APIRouter(prefix="/social", tags=["社交"])

FRIEND = 1
PENDING = 0
REJECTED = 2


class FriendRequestCreate(BaseModel):
    user_id: int


class MessageCreate(BaseModel):
    content: str | None = Field(default=None, max_length=2000)
    image_url: str | None = Field(default=None, max_length=512)


def _user_out(u: User) -> dict:
    return {"id": u.id, "nickname": u.nickname, "avatar_url": u.avatar_url}


def _friendship_state(db: Session, me: int, peer: int) -> str:
    """me 与 peer 间的好友状态：none / pending_out / pending_in / friend。"""
    row = db.scalar(select(Friendship).where(
        or_(
            (Friendship.requester_id == me) & (Friendship.addressee_id == peer),
            (Friendship.requester_id == peer) & (Friendship.addressee_id == me),
        )
    ))
    if not row:
        return "none"
    if row.status == FRIEND:
        return "friend"
    if row.requester_id == me:
        return "pending_out"
    return "pending_in"


def _require_friend(db: Session, me: int, peer: int):
    if _friendship_state(db, me, peer) != "friend":
        raise HTTPException(status_code=403, detail="仅好友之间可以聊天，请先添加好友")


@router.get("/users/search", summary="按手机号/昵称搜索用户")
def search_users(
    phone: str = "",
    nickname: str = "",
    page_size: int = 20,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(User).where(User.status == 1)
    if phone:
        stmt = stmt.where(User.phone == phone)
    if nickname:
        # 转义 ilike 通配符，防止全表扫描
        safe = nickname.replace("%", "\\%").replace("_", "\\_")
        stmt = stmt.where(User.nickname.ilike(f"%{safe}%", escape="\\"))
    if not phone and not nickname:
        return ok({"items": []})
    # 排除已被拉黑/拉黑我的用户
    blocked_ids = set(db.scalars(select(BlockedUser.blocked_id).where(BlockedUser.blocker_id == user.id)).all())
    blocked_me = set(db.scalars(select(BlockedUser.blocker_id).where(BlockedUser.blocked_id == user.id)).all())
    exclude = blocked_ids | blocked_me
    if exclude:
        stmt = stmt.where(User.id.notin_(exclude))
    users = db.scalars(stmt.limit(page_size)).all()
    return ok({"items": [
        {**_user_out(u), "phone": u.phone, "friendship": _friendship_state(db, user.id, u.id)}
        for u in users if u.id != user.id
    ]})


@router.post("/friends/requests", summary="发送好友申请")
def send_friend_request(req: FriendRequestCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    peer = db.get(User, req.user_id)
    if not peer or peer.status != 1:
        raise HTTPException(status_code=404, detail="用户不存在")
    if peer.id == user.id:
        raise HTTPException(status_code=400, detail="不能添加自己为好友")
    if _is_blocked(db, user.id, peer.id):
        raise HTTPException(status_code=403, detail="对方已被拉黑，无法发送好友申请")
    state = _friendship_state(db, user.id, peer.id)
    if state == "friend":
        raise HTTPException(status_code=400, detail="你们已经是好友了")
    if state == "pending_out":
        raise HTTPException(status_code=400, detail="好友申请已发送，等待对方同意")

    record = db.scalar(select(Friendship).where(
        or_(
            (Friendship.requester_id == user.id) & (Friendship.addressee_id == peer.id),
            (Friendship.requester_id == peer.id) & (Friendship.addressee_id == user.id),
        )
    ))
    if record and record.status == REJECTED:
        record.status = PENDING
        record.requester_id, record.addressee_id = user.id, peer.id
        db.commit()
        return ok({"friendship": "pending_out", "auto_accepted": False})

    if state == "pending_in":
        # 对方已发来申请：互相添加，直接成为好友
        record = db.scalar(select(Friendship).where(
            Friendship.requester_id == peer.id, Friendship.addressee_id == user.id))
        record.status = FRIEND
        db.commit()
        return ok({"friendship": "friend", "auto_accepted": True})

    db.add(Friendship(requester_id=user.id, addressee_id=peer.id, status=PENDING))
    db.commit()
    return ok({"friendship": "pending_out", "auto_accepted": False})


@router.get("/friends/requests", summary="好友申请（收到/发出）")
def list_friend_requests(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    incoming = db.scalars(select(Friendship).where(
        Friendship.addressee_id == user.id, Friendship.status == PENDING
    ).order_by(Friendship.id.desc())).all()
    outgoing = db.scalars(select(Friendship).where(
        Friendship.requester_id == user.id, Friendship.status == PENDING
    ).order_by(Friendship.id.desc())).all()
    user_ids = {r.requester_id for r in incoming} | {r.addressee_id for r in outgoing}
    users = {u.id: u for u in db.scalars(select(User).where(User.id.in_(user_ids))).all()} if user_ids else {}

    def _req_out(r: Friendship, peer_id: int) -> dict:
        return {
            "id": r.id,
            "user": _user_out(users.get(peer_id, User(id=peer_id, nickname="用户"))),
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }

    return ok({
        "incoming": [_req_out(r, r.requester_id) for r in incoming],
        "outgoing": [_req_out(r, r.addressee_id) for r in outgoing],
    })


@router.post("/friends/requests/{req_id}/accept", summary="同意好友申请")
def accept_friend_request(req_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.get(Friendship, req_id)
    if not r or r.addressee_id != user.id:
        raise HTTPException(status_code=404, detail="申请不存在")
    if r.status != PENDING:
        raise HTTPException(status_code=400, detail="该申请已处理")
    r.status = FRIEND
    db.commit()
    return ok({"friendship": "friend", "peer": _user_out(db.get(User, r.requester_id))})


@router.post("/friends/requests/{req_id}/reject", summary="拒绝好友申请")
def reject_friend_request(req_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.get(Friendship, req_id)
    if not r or r.addressee_id != user.id:
        raise HTTPException(status_code=404, detail="申请不存在")
    if r.status != PENDING:
        raise HTTPException(status_code=400, detail="该申请已处理")
    r.status = REJECTED
    db.commit()
    return ok({"friendship": "none"})


@router.get("/users/recommend", summary="推荐新朋友（非好友的近期用户）")
def recommend_users(
    limit: int = 6,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 已有好友/待处理/已拒绝的所有对端
    rows = db.scalars(select(Friendship).where(
        or_(Friendship.requester_id == user.id, Friendship.addressee_id == user.id)
    )).all()
    related = set()
    for r in rows:
        related.add(r.addressee_id if r.requester_id == user.id else r.requester_id)
    related.add(user.id)
    candidates = db.scalars(select(User).where(
        User.status == 1, User.id.not_in(related)
    ).order_by(User.id.desc()).limit(limit)).all()

    # 批量查询好友状态，避免 N+1
    candidate_ids = [u.id for u in candidates]
    friendships = {}
    if candidate_ids:
        rows = db.scalars(select(Friendship).where(
            or_(
                (Friendship.requester_id == user.id) & (Friendship.addressee_id.in_(candidate_ids)),
                (Friendship.requester_id.in_(candidate_ids)) & (Friendship.addressee_id == user.id),
            )
        )).all()
        for r in rows:
            peer = r.addressee_id if r.requester_id == user.id else r.requester_id
            friendships[peer] = r

    def _batch_friendship_state(peer_id: int) -> str:
        r = friendships.get(peer_id)
        if not r:
            return "none"
        if r.status == FRIEND:
            return "friend"
        if r.requester_id == user.id:
            return "pending_out"
        return "pending_in"

    def _mask_phone(p: str) -> str:
        return p[:3] + "****" + p[-4:] if len(p) == 11 else p

    return ok({"items": [{
        **_user_out(u), "phone_masked": _mask_phone(u.phone or ""),
        "friendship": _batch_friendship_state(u.id),
    } for u in candidates]})


@router.get("/friends", summary="我的好友（含最近消息与未读数）")
def list_friends(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Friendship).where(
        or_(
            (Friendship.requester_id == user.id) & (Friendship.status == FRIEND),
            (Friendship.addressee_id == user.id) & (Friendship.status == FRIEND),
        )
    )).all()
    peer_ids = [r.addressee_id if r.requester_id == user.id else r.requester_id for r in rows]
    users = {u.id: u for u in db.scalars(select(User).where(User.id.in_(peer_ids))).all()} if peer_ids else {}

    # 各好友未读消息数
    unread_map: dict[int, int] = {}
    if peer_ids:
        for pid, cnt in db.execute(
            select(Message.from_user_id, func.count())
            .where(Message.to_user_id == user.id, Message.from_user_id.in_(peer_ids), Message.is_read.is_(False))
            .group_by(Message.from_user_id)
        ).all():
            unread_map[pid] = cnt

    # 批量取各好友最近一条消息（单次查询替代 N+1）
    last_by_peer: dict[int, Message] = {}
    if peer_ids:
        pairs = select(Message).where(or_(
            (Message.from_user_id == user.id) & (Message.to_user_id.in_(peer_ids)),
            (Message.from_user_id.in_(peer_ids)) & (Message.to_user_id == user.id),
        )).order_by(Message.id.desc()).limit(500)
        for m in db.scalars(pairs).all():
            peer = m.to_user_id if m.from_user_id == user.id else m.from_user_id
            last_by_peer.setdefault(peer, m)

    items = []
    for pid in peer_ids:
        peer = users.get(pid)
        if not peer:
            continue
        last = last_by_peer.get(pid)
        last_preview = None
        if last:
            last_preview = last.content or ("📷 [图片]" if last.image_url else None)
        items.append({
            "user": _user_out(peer),
            "last_message": last_preview,
            "last_time": last.created_at.isoformat() if last and last.created_at else None,
            "unread": unread_map.get(pid, 0),
        })
    items.sort(key=lambda x: x["last_time"] or "", reverse=True)
    return ok({"items": items})


@router.get("/conversations/{peer_id}/messages", summary="与某好友的聊天记录")
def conversation_messages(
    peer_id: int,
    after_id: int = 0,
    limit: int = 100,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    peer = db.get(User, peer_id)
    if not peer:
        raise HTTPException(status_code=404, detail="用户不存在")
    _require_friend(db, user.id, peer_id)
    stmt = select(Message).where(
        or_(
            (Message.from_user_id == user.id) & (Message.to_user_id == peer_id),
            (Message.from_user_id == peer_id) & (Message.to_user_id == user.id),
        ),
        Message.id > after_id,
    ).order_by(Message.id.asc()).limit(limit)
    messages = db.scalars(stmt).all()
    return ok({
        "peer": _user_out(peer),
        "messages": [{
            "id": m.id,
            "from_user_id": m.from_user_id,
            "content": m.content,
            "image_url": m.image_url,
            "is_read": m.is_read,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        } for m in messages],
    })


@router.post("/conversations/{peer_id}/messages", summary="发送私聊消息（文字/图片）")
def send_message(peer_id: int, req: MessageCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_friend(db, user.id, peer_id)
    if _is_blocked(db, user.id, peer_id):
        raise HTTPException(status_code=403, detail="对方已将你拉黑，无法发送消息")
    if not (req.content or req.image_url):
        raise HTTPException(status_code=400, detail="消息内容不能为空")
    m = Message(from_user_id=user.id, to_user_id=peer_id, content=req.content, image_url=req.image_url)
    db.add(m)
    db.commit()
    db.refresh(m)
    return ok({
        "id": m.id,
        "from_user_id": m.from_user_id,
        "content": m.content,
        "image_url": m.image_url,
        "is_read": m.is_read,
        "created_at": m.created_at.isoformat() if m.created_at else None,
    })


@router.post("/conversations/{peer_id}/read", summary="将对方消息标记为已读")
def mark_read(peer_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.execute(Message.__table__.update().where(
        Message.to_user_id == user.id, Message.from_user_id == peer_id, Message.is_read.is_(False)
    ).values(is_read=True))
    db.commit()
    return ok({"read": True})


@router.get("/unread-count", summary="未读消息数 + 待处理好友申请数")
def unread_count(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    msgs = db.scalar(select(func.count()).select_from(Message).where(
        Message.to_user_id == user.id, Message.is_read.is_(False))) or 0
    reqs = db.scalar(select(func.count()).select_from(Friendship).where(
        Friendship.addressee_id == user.id, Friendship.status == PENDING)) or 0
    return ok({"unread_messages": msgs, "friend_requests": reqs, "unread": msgs + reqs})


def _is_blocked(db: Session, a: int, b: int) -> bool:
    """b 是否被 a 拉黑（或反向）。"""
    return bool(db.scalar(select(BlockedUser.id).where(
        or_(
            (BlockedUser.blocker_id == a) & (BlockedUser.blocked_id == b),
            (BlockedUser.blocker_id == b) & (BlockedUser.blocked_id == a),
        )
    )))


@router.post("/users/{target_id}/report", summary="举报用户")
def report_user(target_id: int, reason: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if target_id == user.id:
        raise HTTPException(status_code=400, detail="不能举报自己")
    target = db.get(User, target_id)
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")
    db.add(Report(reporter_id=user.id, target_type="user", target_id=target_id,
                  target_owner_id=target_id, reason=reason))
    db.commit()
    return ok({"reported": True, "user_id": target_id})


@router.post("/users/{target_id}/block", summary="拉黑 / 解除拉黑用户")
def toggle_block(target_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if target_id == user.id:
        raise HTTPException(status_code=400, detail="不能拉黑自己")
    if not db.get(User, target_id):
        raise HTTPException(status_code=404, detail="用户不存在")
    existing = db.scalar(select(BlockedUser).where(
        BlockedUser.blocker_id == user.id, BlockedUser.blocked_id == target_id))
    if existing:
        db.delete(existing)
        db.commit()
        return ok({"blocked": False, "user_id": target_id})
    db.add(BlockedUser(blocker_id=user.id, blocked_id=target_id))
    # 拉黑时解除双方好友关系（含待处理申请）
    fs = db.scalars(select(Friendship).where(
        or_(
            (Friendship.requester_id == user.id) & (Friendship.addressee_id == target_id),
            (Friendship.requester_id == target_id) & (Friendship.addressee_id == user.id),
        )
    )).all()
    for f in fs:
        db.delete(f)
    db.commit()
    return ok({"blocked": True, "user_id": target_id})