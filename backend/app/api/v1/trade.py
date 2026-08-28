"""交易 API：下单、支付（首版模拟）、核销、评价。"""
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.cache import invalidate, ttl_cache
from app.core.database import get_db
from app.models import Order, OrderTicket, Payment, Project, ProjectSession, Refund, Review, User
from app.schemas.common import ok
from app.schemas.models import OrderCreate, OrderOut, ReviewCreate

router = APIRouter(prefix="/trade", tags=["交易"])


def _gen_no(prefix: str) -> str:
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"


@router.post("/orders", summary="创建订单")
def create_order(req: OrderCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.get(ProjectSession, req.session_id)
    if not session or session.status not in (1, 2):
        raise HTTPException(status_code=400, detail="场次不可购买")
    if session.remaining < req.quantity:
        raise HTTPException(status_code=400, detail="剩余名额不足")
    # 大纲：正式产品才可购买（项目须已准入且处于正式运营/内测阶段）
    project = db.get(Project, req.project_id) if req.project_id else None
    if not project:
        raise HTTPException(status_code=400, detail="项目不存在")
    if not project.admission_passed or project.status not in ("operating", "beta"):
        raise HTTPException(status_code=400, detail="项目尚未正式运营，暂不可购买")
    # 合规：购票/活动报名须先完成实名认证（大纲：游客端手机号登录与实名认证）
    if not user.real_name_verified:
        raise HTTPException(status_code=400, detail="购票需先完成实名认证，请前往「我的-实名认证」")

    order = Order(
        order_no=_gen_no("O"), user_id=user.id, project_id=req.project_id,
        session_id=req.session_id, quantity=req.quantity, unit_price=float(session.price),
        amount=float(session.price) * req.quantity, payable_amount=float(session.price) * req.quantity,
    )
    db.add(order)
    db.flush()

    # 生成电子凭证（购票人未指定时默认用实名姓名）
    default_holder = user.real_name or user.nickname or "游客"
    holders = req.holder_names or [default_holder] * req.quantity
    tickets = []
    for name in holders[: req.quantity]:
        t = OrderTicket(
            ticket_no=_gen_no("T"), order_id=order.id, user_id=user.id,
            session_id=req.session_id, holder_name=name, qr_code=_gen_no("QR"),
        )
        db.add(t)
        tickets.append(t)
    db.flush()
    order.voucher_ids = [t.id for t in tickets]

    # 扣减库存
    session.remaining -= req.quantity
    db.commit()
    db.refresh(order)
    invalidate("project:")  # 场次余量变化，失效项目列表/详情缓存
    return ok(OrderOut.model_validate(order).model_dump())


@router.post("/orders/{order_id}/pay", summary="模拟支付")
def pay_order(order_id: int, channel: str = "wechat", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != 0:
        raise HTTPException(status_code=400, detail="订单状态不允许支付")
    db.add(Payment(order_id=order.id, pay_channel=channel, transaction_no=_gen_no("PAY"), amount=order.payable_amount, status=1, paid_at=datetime.now()))
    order.status = 1
    order.pay_method = channel
    order.paid_at = datetime.now()
    db.commit()
    return ok({"order_no": order.order_no, "paid": True})


@router.post("/orders/{order_id}/cancel", summary="取消未支付订单")
def cancel_order(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != 0:
        raise HTTPException(status_code=400, detail="仅待支付订单可取消")
    order.status = 3
    # 恢复场次余量
    if order.session_id:
        session = db.get(ProjectSession, order.session_id)
        if session:
            session.remaining = min(session.remaining + order.quantity, session.capacity)
    db.commit()
    return ok({"order_id": order.id, "status": order.status, "message": "订单已取消"})


@router.post("/tickets/{ticket_no}/verify", summary="核销电子凭证")
def verify_ticket(ticket_no: str, user: User = Depends(require_roles("scenic", "operator", "platform")), db: Session = Depends(get_db)):
    t = db.scalar(select(OrderTicket).where(OrderTicket.ticket_no == ticket_no))
    if not t:
        raise HTTPException(status_code=404, detail="凭证不存在")
    if t.status != 0:
        raise HTTPException(status_code=400, detail="凭证已使用或已退款")
    t.status = 1
    t.used_at = datetime.now()
    # 先 flush 使 t.status 变更对后续查询可见，再判断订单是否全部核销
    db.flush()
    order = db.get(Order, t.order_id)
    if order:
        unused = db.scalar(select(func.count()).select_from(OrderTicket).where(OrderTicket.order_id == order.id, OrderTicket.status == 0))
        if not unused:
            order.status = 2
    db.commit()
    return ok({"ticket_no": ticket_no, "status": "verified"})


@router.get("/orders", summary="我的订单")
def my_orders(page: int = 1, page_size: int = 10, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(Order).where(Order.user_id == user.id)) or 0
    orders = db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    # 批量预取关联数据，避免 N+1
    project_ids = {o.project_id for o in orders if o.project_id}
    session_ids = {o.session_id for o in orders if o.session_id}
    projects = {p.id: p for p in db.scalars(select(Project).where(Project.id.in_(project_ids))).all()} if project_ids else {}
    sessions = {s.id: s for s in db.scalars(select(ProjectSession).where(ProjectSession.id.in_(session_ids))).all()} if session_ids else {}
    # 批量查询评价状态
    order_ids = [o.id for o in orders]
    reviewed_ids = set()
    if order_ids:
        reviewed_rows = db.execute(
            select(Review.order_id).where(Review.user_id == user.id, Review.order_id.in_(order_ids))
        ).all()
        reviewed_ids = {r[0] for r in reviewed_rows}
    items = []
    for o in orders:
        d = OrderOut.model_validate(o).model_dump()
        proj = projects.get(o.project_id)
        d["project_title"] = proj.title if proj else None
        d["project_status"] = proj.status if proj else None
        sess = sessions.get(o.session_id)
        d["session_date"] = sess.session_date.isoformat() if sess and sess.session_date else None
        d["start_time"] = sess.start_time.strftime("%H:%M") if sess and sess.start_time else None
        d["end_time"] = sess.end_time.strftime("%H:%M") if sess and sess.end_time else None
        d["reviewed"] = o.id in reviewed_ids
        items.append(d)
    return ok({"total": total, "items": items})


@router.get("/orders/{order_id}", summary="订单详情（项目/场次/凭证/发票）")
def order_detail(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    project = db.get(Project, order.project_id) if order.project_id else None
    session = db.get(ProjectSession, order.session_id) if order.session_id else None
    tickets = db.scalars(select(OrderTicket).where(OrderTicket.order_id == order.id)).all()
    reviewed = db.scalar(select(func.count()).select_from(Review).where(Review.user_id == user.id, Review.order_id == order.id)) or 0
    return ok({
        **OrderOut.model_validate(order).model_dump(),
        "project_title": project.title if project else None,
        "project_status": project.status if project else None,
        "session_date": session.session_date.isoformat() if session and session.session_date else None,
        "start_time": session.start_time.strftime("%H:%M") if session and session.start_time else None,
        "end_time": session.end_time.strftime("%H:%M") if session and session.end_time else None,
        "tickets": [{
            "ticket_no": t.ticket_no, "holder_name": t.holder_name, "status": t.status,
            "qr_code": t.qr_code, "used_at": t.used_at.isoformat() if t.used_at else None,
        } for t in tickets],
        "reviewed": bool(reviewed),
        "invoice_status": order.invoice_status,
        "invoice_no": order.invoice_no,
        "invoice_title": order.invoice_title,
    })


@router.post("/orders/{order_id}/refund", summary="游客申请退款")
def apply_refund(order_id: int, reason: str = "个人原因", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status not in (1, 2):
        raise HTTPException(status_code=400, detail="仅已支付订单可申请退款")
    pending = db.scalar(select(func.count()).select_from(Refund).where(Refund.order_id == order_id, Refund.status == 0)) or 0
    if pending > 0:
        raise HTTPException(status_code=400, detail="已有待处理退款申请")
    r = Refund(refund_no=_gen_no("R"), order_id=order.id, amount=order.payable_amount, reason=reason, status=0)
    db.add(r)
    # 恢复场次余量
    if order.session_id:
        session = db.get(ProjectSession, order.session_id)
        if session:
            session.remaining = min(session.remaining + order.quantity, session.capacity)
    # 更新订单状态为已退款
    order.status = 4
    db.commit()
    return ok({"refund_id": r.id, "refund_no": r.refund_no, "status": r.status, "message": "退款申请已提交，平台将尽快处理"})


@router.post("/orders/{order_id}/invoice", summary="申请电子发票")
def apply_invoice(order_id: int, title: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status not in (1, 2):
        raise HTTPException(status_code=400, detail="仅已支付订单可申请发票")
    if order.invoice_status == 0:
        order.invoice_status = 1
    order.invoice_title = title
    db.add(order)
    db.commit()
    return ok({"order_id": order_id, "invoice_status": order.invoice_status})


@router.get("/projects/{project_id}/reviews", summary="项目评价列表与评分聚合")
@ttl_cache(3, lambda project_id, db: f"reviews:{project_id}")
def project_reviews(project_id: int, db: Session = Depends(get_db)):
    if not db.get(Project, project_id):
        raise HTTPException(status_code=404, detail="项目不存在")
    items = db.scalars(select(Review).where(Review.project_id == project_id, Review.audit_status == 1).order_by(Review.id.desc()).limit(50)).all()
    score_fields = ("fun_score", "service_score", "actor_score", "price_score", "safety_score")
    avg_scores = {}
    for f in score_fields:
        vals = [getattr(r, f) for r in items if getattr(r, f)]
        avg_scores[f] = round(sum(vals) / len(vals), 1) if vals else None
    return ok({
        "total": len(items),
        "avg_scores": avg_scores,
        "recommend_rate": round(sum(1 for r in items if r.recommend) / len(items) * 100, 1) if items else None,
        "items": [{
            "id": r.id, "fun_score": r.fun_score, "service_score": r.service_score,
            "actor_score": r.actor_score, "price_score": r.price_score, "safety_score": r.safety_score,
            "recommend": r.recommend, "improvement": r.improvement,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        } for r in items],
    })


@router.post("/reviews", summary="提交体验评价")
def create_review(req: ReviewCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, req.order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status != 2:
        raise HTTPException(status_code=400, detail="仅已核销订单可评价")
    if db.scalar(select(Review).where(Review.user_id == user.id, Review.order_id == req.order_id)):
        raise HTTPException(status_code=400, detail="已评价过该订单")
    r = Review(**req.model_dump(), user_id=user.id, project_id=order.project_id)
    db.add(r)
    db.commit()
    db.refresh(r)
    invalidate(f"reviews:{order.project_id}")
    return ok({"review_id": r.id})
