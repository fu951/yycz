"""共创 API：发布"我想玩"、共识广场、支持、评论。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_roles
from app.core.cache import invalidate, ttl_cache
from app.core.database import get_db
from app.models import Creation, CreationComment, CreationSupport, User
from app.schemas.common import ok
from app.schemas.models import CommentCreate, CreationCreate, CreationOut, SupportCreate

router = APIRouter(prefix="/creation", tags=["共创"])

# 支持类型计数器映射：sup_type -> creations 计数字段
_COUNTER_MAP = {1: "support_count", 2: "support_count", 3: "intention_count", 4: "deposit_count"}


@router.get("/favorites", summary="我收藏的想法")
def my_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Creation, CreationSupport.created_at)
        .join(CreationSupport, CreationSupport.creation_id == Creation.id)
        .where(CreationSupport.user_id == user.id, CreationSupport.sup_type == 2, CreationSupport.status == 1)
        .order_by(CreationSupport.id.desc())
    ).all()
    return ok([{
        **CreationOut.model_validate(c).model_dump(),
        "supported_at": t.isoformat() if t else None,
    } for c, t in rows])


@router.get("/mine/supports", summary="我的支持/意向记录")
def my_supports(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(
        select(Creation, CreationSupport.sup_type, CreationSupport.amount, CreationSupport.status, CreationSupport.created_at)
        .join(CreationSupport, CreationSupport.creation_id == Creation.id)
        .where(CreationSupport.user_id == user.id)
        .order_by(CreationSupport.id.desc())
    ).all()
    sup_type_label = {1: "支持", 2: "收藏", 3: "意向预约", 4: "意向金", 5: "内测报名"}
    return ok([{
        "creation_id": c.id, "title": c.title, "status": c.status,
        "sup_type": st, "sup_type_label": sup_type_label.get(st, str(st)),
        "amount": float(a) if a else None, "valid": s == 1,
        "created_at": t.isoformat() if t else None,
    } for c, st, a, s, t in rows])


@router.post("", summary="发布想法")
def create_creation(req: CreationCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = Creation(**req.model_dump(), user_id=user.id)
    # H5 首版：发布即自动过审并确认，确保广场立即可见、详情与评论链路闭环
    c.audit_status = 1
    c.is_confirmed = True
    db.add(c)
    db.commit()
    db.refresh(c)
    invalidate("creation:")
    return ok(CreationOut.model_validate(c).model_dump())


@router.get("", summary="共识广场（想法列表）")
@ttl_cache(3, lambda exp_type, sort, status, page, page_size, db: f"creation:{exp_type}:{sort}:{status}:{page}:{page_size}")
def list_creations(
    exp_type: str | None = None,
    sort: str = "latest",  # latest / hot / nearby
    status: str | None = None,
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
):
    stmt = select(Creation).where(Creation.is_confirmed.is_(True), Creation.audit_status == 1)
    if exp_type:
        stmt = stmt.where(Creation.exp_type == exp_type)
    if status:
        stmt = stmt.where(Creation.status == status)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    if sort == "hot":
        stmt = stmt.order_by((Creation.support_count + Creation.intention_count).desc(), Creation.id.desc())
    else:
        stmt = stmt.order_by(Creation.id.desc())
    items = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"total": total, "items": [CreationOut.model_validate(c).model_dump() for c in items]})


@router.get("/{creation_id}", summary="想法详情")
def creation_detail(creation_id: int, db: Session = Depends(get_db)):
    c = db.get(Creation, creation_id)
    if not c:
        raise HTTPException(status_code=404, detail="想法不存在")
    c.view_count += 1
    db.commit()
    return ok(CreationOut.model_validate(c).model_dump())


@router.post("/{creation_id}/support", summary="支持/收藏/意向预约/意向金/内测")
def support(req: SupportCreate, creation_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    creation = db.get(Creation, creation_id)
    if not creation:
        raise HTTPException(status_code=404, detail="想法不存在")
    if req.sup_type == 4 and not creation.refundable_deposit_willing:
        raise HTTPException(status_code=400, detail="该想法不支持意向金")

    existing = db.scalar(select(CreationSupport).where(
        CreationSupport.creation_id == creation_id,
        CreationSupport.user_id == user.id,
        CreationSupport.sup_type == req.sup_type,
    ))
    if existing:
        # 再次点击视为取消（收藏/支持可切换）
        existing.status = 0 if existing.status == 1 else 1
        field = _COUNTER_MAP.get(req.sup_type)
        if field:
            delta = -1 if existing.status == 0 else 1
            setattr(creation, field, max(0, getattr(creation, field) + delta))
        db.commit()
        if field:
            invalidate("creation:")
        return ok({"supported": existing.status == 1, "canceled": existing.status == 0, "creation_id": creation_id})

    db.add(CreationSupport(creation_id=creation_id, user_id=user.id, sup_type=req.sup_type, amount=req.amount))
    field = _COUNTER_MAP.get(req.sup_type)
    if field:
        setattr(creation, field, getattr(creation, field) + 1)
    db.commit()
    if field:
        invalidate("creation:")
    return ok({"supported": True, "creation_id": creation_id})


@router.post("/{creation_id}/comments", summary="发表评论")
def add_comment(creation_id: int, req: CommentCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.get(Creation, creation_id):
        raise HTTPException(status_code=404, detail="想法不存在")
    c = CreationComment(creation_id=creation_id, user_id=user.id, content=req.content, parent_id=req.parent_id)
    c.audit_status = 1
    db.add(c)
    db.commit()
    db.refresh(c)
    return ok({"comment_id": c.id})


@router.get("/{creation_id}/comments", summary="评论列表")
def list_comments(creation_id: int, db: Session = Depends(get_db)):
    items = db.scalars(select(CreationComment).where(
        CreationComment.creation_id == creation_id,
        CreationComment.audit_status == 1,
    ).order_by(CreationComment.id.asc())).all()
    return ok([{"id": c.id, "user_id": c.user_id, "content": c.content, "parent_id": c.parent_id, "created_at": c.created_at.isoformat() if c.created_at else None} for c in items])
