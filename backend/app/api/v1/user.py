"""游客个人中心 API：实名认证、权益、通知、评价、我的创意。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.cache import invalidate_user
from app.core.database import get_db
from app.core.idcard import mask_id_card, validate_id_card, validate_real_name
from app.models import Creation, Notification, OperationLog, Review, User, UserBenefit
from app.schemas.admin import BenefitOut, NotificationOut, RealNameSubmit
from app.schemas.common import ok

router = APIRouter(prefix="/user", tags=["个人中心"])


def _real_name_out(user: User) -> dict:
    """实名状态输出：身份证号仅返回脱敏值。"""
    return {
        "verified": bool(user.real_name_verified),
        "real_name": user.real_name,
        "id_card_no_masked": mask_id_card(user.id_card_no),
    }


@router.post("/real-name", summary="实名认证")
def real_name(req: RealNameSubmit, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.real_name_verified:
        # 幂等：已实名直接返回当前实名信息
        return ok(_real_name_out(user))
    try:
        name = validate_real_name(req.real_name)
        id_no = validate_id_card(req.id_card_no)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    # 首版简化：不接三方核验，直接记录（后续接入公安/人脸核验）
    user.real_name = name
    user.id_card_no = id_no
    user.real_name_verified = True
    db.add(user)
    db.flush()
    # 合规留痕：实名认证写入操作日志（身份证号脱敏）
    db.add(OperationLog(
        user_id=user.id, module="user", action="real_name_verify",
        target_type="user", target_id=user.id,
        detail={"real_name": name, "id_card_no_masked": mask_id_card(id_no)},
    ))
    db.commit()
    invalidate_user(user.id)
    return ok(_real_name_out(user))


@router.get("/real-name", summary="实名状态")
def real_name_status(user: User = Depends(get_current_user)):
    return ok(_real_name_out(user))


@router.get("/benefits", summary="我的权益")
def my_benefits(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(UserBenefit).where(UserBenefit.user_id == user.id).order_by(UserBenefit.id.desc())).all()
    return ok([BenefitOut.model_validate(b).model_dump() for b in items])


@router.get("/notifications", summary="我的通知")
def my_notifications(unread_only: bool = False, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = select(Notification).where(Notification.user_id == user.id)
    if unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))
    items = db.scalars(stmt.order_by(Notification.id.desc()).limit(50)).all()
    return ok([NotificationOut.model_validate(n).model_dump() for n in items])


@router.post("/notifications/{notif_id}/read", summary="标记已读")
def read_notification(notif_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.get(Notification, notif_id)
    if not n or n.user_id != user.id:
        raise HTTPException(status_code=404, detail="通知不存在")
    n.is_read = True
    db.commit()
    return ok({"read": True})


@router.post("/notifications/read-all", summary="全部标记已读")
def read_all_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.execute(Notification.__table__.update().where(
        Notification.user_id == user.id, Notification.is_read.is_(False)
    ).values(is_read=True))
    db.commit()
    return ok({"read_all": True})


@router.get("/notifications/unread-count", summary="未读通知数")
def unread_count(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.scalar(select(func.count()).select_from(Notification).where(
        Notification.user_id == user.id, Notification.is_read.is_(False))) or 0
    return ok({"unread": n})


@router.get("/reviews", summary="我的评价")
def my_reviews(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(Review).where(Review.user_id == user.id).order_by(Review.id.desc())).all()
    return ok([{
        "id": r.id, "project_id": r.project_id, "fun_score": r.fun_score,
        "service_score": r.service_score, "price_score": r.price_score,
        "recommend": r.recommend, "improvement": r.improvement,
        "audit_status": r.audit_status, "created_at": r.created_at.isoformat() if r.created_at else None,
    } for r in items])


@router.get("/creations", summary="我的创意")
def my_creations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(Creation).where(Creation.user_id == user.id).order_by(Creation.id.desc())).all()
    return ok([{
        "id": c.id, "title": c.title, "content": c.content, "status": c.status,
        "support_count": c.support_count, "is_confirmed": c.is_confirmed,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    } for c in items])
