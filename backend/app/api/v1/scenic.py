"""景区 API：浏览、认证、资源管理。"""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.cache import invalidate, ttl_cache
from app.core.database import get_db
from app.models import Creation, Order, OrderTicket, Project, ProjectPlan, ProjectSession, Refund, Review, ScenicArea, ScenicAuthMaterial, ScenicResource, Settlement, SettlementRecord, User
from app.schemas.common import ok
from app.schemas.models import ScenicAreaCreate, ScenicAreaOut, ScenicAuthSubmit, ScenicResourceCreate, ScenicResourceOut, ScenicResourceUpdate, SessionOut

router = APIRouter(prefix="/scenic", tags=["景区"])


@router.get("/areas", summary="景区列表")
@ttl_cache(3, lambda keyword, page, page_size, db: f"scenic:{keyword}:{page}:{page_size}")
def list_areas(keyword: str | None = None, page: int = 1, page_size: int = 10, db: Session = Depends(get_db)):
    stmt = select(ScenicArea).where(ScenicArea.status == 1, ScenicArea.cert_status == 2)
    if keyword:
        stmt = stmt.where(ScenicArea.name.ilike(f"%{keyword}%"))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(stmt.order_by(ScenicArea.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"total": total, "items": [ScenicAreaOut.model_validate(a).model_dump() for a in items]})


@router.get("/areas/{area_id}", summary="景区详情")
def area_detail(area_id: int, db: Session = Depends(get_db)):
    area = db.get(ScenicArea, area_id)
    if not area or area.status != 1:
        raise HTTPException(status_code=404, detail="景区不存在")
    return ok(ScenicAreaOut.model_validate(area).model_dump())


@router.post("/areas", summary="创建景区（景区角色）")
def create_area(req: ScenicAreaCreate, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = ScenicArea(**req.model_dump(), admin_user_id=user.id)
    db.add(area)
    db.commit()
    db.refresh(area)
    invalidate("scenic:")
    return ok(ScenicAreaOut.model_validate(area).model_dump())


@router.post("/auth/submit", summary="提交景区认证材料")
def submit_auth(req: ScenicAuthSubmit, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = db.get(ScenicArea, req.scenic_area_id)
    if not area or area.admin_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权操作该景区")
    material = db.scalar(select(ScenicAuthMaterial).where(ScenicAuthMaterial.scenic_area_id == req.scenic_area_id))
    if material:
        for k, v in req.model_dump().items():
            if k != "scenic_area_id" and v is not None:
                setattr(material, k, v)
        material.review_status = 0
    else:
        material = ScenicAuthMaterial(**req.model_dump())
        db.add(material)
    area.cert_status = 1  # 审核中
    db.commit()
    db.refresh(material)
    return ok({"material_id": material.id, "cert_status": area.cert_status})


@router.get("/areas/{area_id}/detail", summary="景区聚合详情（资源/玩法/征集/评价）")
def area_detail_full(area_id: int, db: Session = Depends(get_db)):
    area = db.get(ScenicArea, area_id)
    if not area or area.status != 1:
        raise HTTPException(status_code=404, detail="景区不存在")
    resources = db.scalars(select(ScenicResource).where(ScenicResource.scenic_area_id == area_id, ScenicResource.status == 1)).all()
    projects = db.scalars(select(Project).where(Project.scenic_area_id == area_id, Project.audit_status == 1).order_by(Project.id.desc()).limit(20)).all()
    creations = db.scalars(select(Creation).where(
        Creation.scenic_area_id == area_id, Creation.is_confirmed.is_(True),
        Creation.audit_status == 1, Creation.status != "rejected",
    ).order_by(Creation.id.desc()).limit(10)).all()
    project_ids = [p.id for p in projects]
    reviews = []
    if project_ids:
        reviews = db.scalars(select(Review).where(Review.project_id.in_(project_ids), Review.audit_status == 1)).all()
    score_fields = ("fun_score", "service_score", "actor_score", "price_score", "safety_score")
    avg_scores = {}
    for f in score_fields:
        vals = [getattr(r, f) for r in reviews if getattr(r, f)]
        avg_scores[f] = round(sum(vals) / len(vals), 1) if vals else None
    material = db.scalar(select(ScenicAuthMaterial).where(ScenicAuthMaterial.scenic_area_id == area_id))
    return ok({
        "area": ScenicAreaOut.model_validate(area).model_dump(),
        "cert_status": material.review_status if material else area.cert_status,
        "resources": [ScenicResourceOut.model_validate(r).model_dump() for r in resources],
        "projects": [{
            "id": p.id, "title": p.title, "description": p.description, "price": float(p.price) if p.price else None,
            "status": p.status, "target_users": p.target_users,
        } for p in projects],
        "creations": [{
            "id": c.id, "title": c.title, "content": c.content, "exp_type": c.exp_type,
            "support_count": c.support_count, "intention_count": c.intention_count, "status": c.status,
        } for c in creations],
        "reviews": [{
            "id": r.id, "fun_score": r.fun_score, "service_score": r.service_score,
            "actor_score": r.actor_score, "price_score": r.price_score, "safety_score": r.safety_score,
            "recommend": r.recommend, "improvement": r.improvement,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        } for r in reviews],
        "avg_scores": avg_scores,
        "review_count": len(reviews),
    })


@router.get("/areas/{area_id}/resources", summary="景区资源列表")
def list_resources(area_id: int, db: Session = Depends(get_db)):
    items = db.scalars(select(ScenicResource).where(ScenicResource.scenic_area_id == area_id, ScenicResource.status == 1)).all()
    return ok([ScenicResourceOut.model_validate(r).model_dump() for r in items])


@router.post("/resources", summary="发布景区资源（景区角色）")
def create_resource(req: ScenicResourceCreate, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = db.get(ScenicArea, req.scenic_area_id)
    if not area or area.admin_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权操作该景区")
    res = ScenicResource(**req.model_dump())
    db.add(res)
    db.commit()
    db.refresh(res)
    return ok(ScenicResourceOut.model_validate(res).model_dump())


@router.put("/resources/{resource_id}", summary="更新景区资源（景区角色）")
def update_resource(resource_id: int, req: ScenicResourceUpdate, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    res = db.get(ScenicResource, resource_id)
    if not res:
        raise HTTPException(status_code=404, detail="资源不存在")
    area = db.get(ScenicArea, res.scenic_area_id)
    if not area or area.admin_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权操作该资源")
    for k, v in req.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(res, k, v)
    db.add(res)
    db.commit()
    db.refresh(res)
    return ok(ScenicResourceOut.model_validate(res).model_dump())


@router.delete("/resources/{resource_id}", summary="下架景区资源（景区角色）")
def delete_resource(resource_id: int, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    res = db.get(ScenicResource, resource_id)
    if not res:
        raise HTTPException(status_code=404, detail="资源不存在")
    area = db.get(ScenicArea, res.scenic_area_id)
    if not area or area.admin_user_id != user.id:
        raise HTTPException(status_code=403, detail="无权操作该资源")
    res.status = 0
    db.add(res)
    db.commit()
    return ok({"deleted": True, "resource_id": resource_id})


# ---------------------------------------------------------------------------
# 景区工作台（景区角色）
# ---------------------------------------------------------------------------

def _my_area(user: User, db: Session) -> ScenicArea:
    area = db.scalar(select(ScenicArea).where(ScenicArea.admin_user_id == user.id))
    if not area:
        raise HTTPException(status_code=400, detail="请先创建并认证景区")
    return area


@router.get("/me", summary="我的景区工作台")
def my_area(user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = db.scalar(select(ScenicArea).where(ScenicArea.admin_user_id == user.id))
    material = db.scalar(select(ScenicAuthMaterial).where(ScenicAuthMaterial.scenic_area_id == area.id)) if area else None
    pending_claims = db.scalar(select(func.count()).select_from(Creation).where(
        Creation.scenic_area_id == area.id, Creation.status == "idea")) if area else 0
    pending_plans = db.scalar(select(func.count()).select_from(ProjectPlan).where(
        ProjectPlan.review_status == 0)) if area else 0
    from datetime import datetime, timedelta
    yesterday = datetime.utcnow() - timedelta(days=1)
    today_orders = db.scalar(select(func.count()).select_from(Order).where(
        Order.status.in_([1, 2]), Order.created_at >= yesterday)) if area else 0
    return ok({
        "area": ScenicAreaOut.model_validate(area).model_dump() if area else None,
        "cert_status": material.review_status if material else (area.cert_status if area else 0),
        "pending_claims": pending_claims,
        "pending_plans": pending_plans,
        "today_orders": today_orders,
    })


@router.get("/me/creations", summary="关联本景区的游客需求")
def my_creations(status: str | None = None, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    stmt = select(Creation).where(Creation.scenic_area_id == area.id, Creation.is_confirmed.is_(True))
    if status:
        stmt = stmt.where(Creation.status == status)
    items = db.scalars(stmt.order_by(Creation.id.desc()).limit(100)).all()
    return ok([{
        "id": c.id, "title": c.title, "content": c.content, "exp_type": c.exp_type,
        "support_count": c.support_count, "intention_count": c.intention_count,
        "status": c.status, "claimed": c.claimed_scenic_id is not None,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    } for c in items])


@router.post("/me/creations/{creation_id}/claim", summary="认领游客需求")
def claim_creation(creation_id: int, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    c = db.get(Creation, creation_id)
    if not c or c.scenic_area_id != area.id:
        raise HTTPException(status_code=404, detail="需求不存在或不属于本景区")
    c.claimed_scenic_id = area.id
    c.status = "validating"
    db.add(c)
    db.commit()
    return ok({"claimed": True, "creation_id": creation_id})


@router.get("/me/plans", summary="待审核方案")
def my_plans(user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    stmt = select(ProjectPlan).join(Project, ProjectPlan.project_id == Project.id).where(
        Project.scenic_area_id == area.id, ProjectPlan.review_status == 0)
    items = db.scalars(stmt.order_by(ProjectPlan.id.asc()).limit(100)).all()
    return ok([{
        "id": p.id, "project_id": p.project_id, "creator_id": p.creator_id,
        "title": p.title, "experience_flow": p.experience_flow,
        "script": p.script, "team_resume": p.team_resume,
        "dev_cycle": p.dev_cycle, "cost_budget": p.cost_budget,
        "revenue_suggestion": p.revenue_suggestion, "ip_declaration": p.ip_declaration,
        "risk_desc": p.risk_desc,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    } for p in items])


@router.post("/me/plans/{plan_id}/review", summary="审核方案")
def review_plan(plan_id: int, result: int, comment: str | None = None,
                user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    plan = db.get(ProjectPlan, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="方案不存在")
    if result not in (1, 2):
        raise HTTPException(status_code=400, detail="result 须为 1(通过)或 2(驳回)")
    plan.review_status = result
    plan.review_comment = comment
    db.commit()
    return ok({"plan_id": plan_id, "review_status": result})


@router.post("/me/projects/{project_id}/sessions", summary="创建场次")
def create_session(project_id: int, session_date: date, start_time: str, end_time: str,
                   capacity: int, price: float, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    from datetime import time as dtime
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    st, et = dtime.fromisoformat(start_time), dtime.fromisoformat(end_time)
    s = ProjectSession(project_id=project_id, session_date=session_date, start_time=st, end_time=et, capacity=capacity, remaining=capacity, price=price)
    db.add(s)
    db.commit()
    db.refresh(s)
    return ok(SessionOut.model_validate(s).model_dump())


@router.get("/me/stats", summary="经营数据")
def my_stats(user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    project_ids = [r[0] for r in db.execute(select(Project.id).where(Project.scenic_area_id == area.id))]
    orders = db.scalars(select(Order).where(Order.project_id.in_(project_ids), Order.status.in_([1, 2]))).all() if project_ids else []
    total_income = sum(float(o.payable_amount) for o in orders)
    total_refund = db.scalar(
        select(func.coalesce(func.sum(Refund.amount), 0)).select_from(Refund)
        .join(Order, Refund.order_id == Order.id)
        .where(Order.project_id.in_(project_ids), Refund.status == 1)
    ) or 0 if project_ids else 0
    attendance = db.scalar(select(func.count()).select_from(Order).where(Order.project_id.in_(project_ids), Order.status == 2)) or 0 if project_ids else 0
    # 满意度（已审核评价均分）与复购率（>=2 笔已支付订单的用户占比）
    satisfaction = None
    if project_ids:
        reviews = db.scalars(select(Review).where(Review.project_id.in_(project_ids), Review.audit_status == 1)).all()
        scores = [r.fun_score for r in reviews if r.fun_score]
        satisfaction = round(sum(scores) / len(scores), 1) if scores else None
    paid_user_counts = db.execute(select(Order.user_id, func.count()).where(
        Order.project_id.in_(project_ids), Order.status.in_([1, 2])
    ).group_by(Order.user_id)).all() if project_ids else []
    repeat_users = sum(1 for _, n in paid_user_counts if n >= 2)
    repeat_rate = round(repeat_users / len(paid_user_counts) * 100, 1) if paid_user_counts else 0
    session_count = db.scalar(select(func.count()).select_from(ProjectSession).where(
        ProjectSession.project_id.in_(project_ids))) or 0 if project_ids else 0
    return ok({
        "income_total": total_income,
        "refund_total": float(total_refund),
        "verified_count": attendance,
        "project_count": len(project_ids),
        "session_count": session_count,
        "avg_order": round(total_income / len(orders), 2) if orders else 0,
        "satisfaction": satisfaction,
        "repeat_rate": repeat_rate,
    })


@router.post("/me/creations/{creation_id}/reject", summary="拒绝游客需求并说明原因")
def reject_creation(creation_id: int, reason: str, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    c = db.get(Creation, creation_id)
    if not c or c.scenic_area_id != area.id:
        raise HTTPException(status_code=404, detail="需求不存在或不属于本景区")
    c.status = "rejected"
    c.reject_reason = reason
    db.add(c)
    db.commit()
    return ok({"rejected": True, "creation_id": creation_id, "reason": reason})


@router.get("/me/settlements", summary="我景区的结算单")
def my_settlements(user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    project_ids = [r[0] for r in db.execute(select(Project.id).where(Project.scenic_area_id == area.id))]
    if not project_ids:
        return ok([])
    items = db.scalars(select(Settlement).where(Settlement.project_id.in_(project_ids)).order_by(Settlement.id.desc()).limit(100)).all()
    if not items:
        return ok([])
    # 批量预取项目与分账明细
    projects = {p.id: p for p in db.scalars(select(Project).where(Project.id.in_([s.project_id for s in items if s.project_id]))).all()}
    records_map: dict[int, list] = {}
    for r in db.scalars(select(SettlementRecord).where(SettlementRecord.settlement_id.in_([s.id for s in items]))).all():
        records_map.setdefault(r.settlement_id, []).append(r)
    result = []
    for s in items:
        project = projects.get(s.project_id) if s.project_id else None
        records = records_map.get(s.id, [])
        result.append({
            "id": s.id, "settlement_no": s.settlement_no, "project_id": s.project_id,
            "project_title": project.title if project else None,
            "income_amount": float(s.income_amount), "refund_amount": float(s.refund_amount),
            "cost_amount": float(s.cost_amount), "gross_profit": float(s.gross_profit),
            "status": s.status, "created_at": s.created_at.isoformat() if s.created_at else None,
            "records": [{"id": r.id, "role": r.role, "user_id": r.user_id, "amount": float(r.amount),
                         "status": r.status} for r in records],
        })
    return ok(result)


@router.post("/me/settlements/{settlement_id}/confirm", summary="景区确认结算（对账）")
def confirm_my_settlement(settlement_id: int, user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    s = db.get(Settlement, settlement_id)
    if not s:
        raise HTTPException(status_code=404, detail="结算单不存在")
    project = db.get(Project, s.project_id)
    if not project or project.scenic_area_id != area.id:
        raise HTTPException(status_code=404, detail="结算单不属于本景区")
    if s.status != 0:
        raise HTTPException(status_code=400, detail="结算单当前状态不可确认")
    s.status = 1  # 已确认（景区对账确认）
    s.confirm_user_id = user.id
    db.add(s)
    db.commit()
    return ok({"settlement_id": settlement_id, "status": "confirmed"})


@router.get("/me/orders", summary="我景区的订单（场次与订单查看）")
def my_orders(user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    project_ids = [r[0] for r in db.execute(select(Project.id).where(Project.scenic_area_id == area.id))]
    if not project_ids:
        return ok({"total": 0, "items": []})
    items = db.scalars(
        select(Order).where(Order.project_id.in_(project_ids)).order_by(Order.id.desc()).limit(200)
    ).all()
    if not items:
        return ok({"total": 0, "items": []})
    order_ids = [o.id for o in items]
    # 批量预取关联数据，避免 N+1
    buyers = {u.id: u for u in db.scalars(select(User).where(User.id.in_([o.user_id for o in items]))).all()}
    projects = {p.id: p for p in db.scalars(select(Project).where(Project.id.in_([o.project_id for o in items if o.project_id]))).all()}
    sessions = {s.id: s for s in db.scalars(select(ProjectSession).where(ProjectSession.id.in_([o.session_id for o in items if o.session_id]))).all()}
    verified_map = dict(db.execute(
        select(OrderTicket.order_id, func.count()).where(
            OrderTicket.order_id.in_(order_ids), OrderTicket.status == 1
        ).group_by(OrderTicket.order_id)
    ).all())
    result = []
    for o in items:
        buyer = buyers.get(o.user_id)
        session = sessions.get(o.session_id) if o.session_id else None
        project = projects.get(o.project_id) if o.project_id else None
        result.append({
            "id": o.id, "order_no": o.order_no, "project_id": o.project_id,
            "project_title": project.title if project else None,
            "buyer": {"id": buyer.id, "nickname": buyer.nickname, "phone": buyer.phone} if buyer else None,
            "quantity": o.quantity, "payable_amount": float(o.payable_amount), "status": o.status,
            "pay_method": o.pay_method, "paid_at": o.paid_at.isoformat() if o.paid_at else None,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "session_date": session.session_date.isoformat() if session and session.session_date else None,
            "verified": verified_map.get(o.id, 0),
            "invoice_status": o.invoice_status,
        })
    return ok({"total": len(result), "items": result})


@router.get("/me/resources", summary="我的景区资源（含已下架）")
def my_resources(user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    items = db.scalars(select(ScenicResource).where(ScenicResource.scenic_area_id == area.id).order_by(ScenicResource.id.desc())).all()
    return ok([ScenicResourceOut.model_validate(r).model_dump() for r in items])


@router.get("/me/sessions", summary="我的场次列表（含售出/核销统计）")
def my_sessions(user: User = Depends(require_roles("scenic")), db: Session = Depends(get_db)):
    area = _my_area(user, db)
    project_ids = [r[0] for r in db.execute(select(Project.id).where(Project.scenic_area_id == area.id))]
    if not project_ids:
        return ok([])
    sessions = db.scalars(select(ProjectSession).where(ProjectSession.project_id.in_(project_ids)).order_by(ProjectSession.session_date.desc(), ProjectSession.start_time.desc()).limit(100)).all()
    result = []
    for s in sessions:
        sold = s.capacity - s.remaining
        verified = db.scalar(select(func.count()).select_from(OrderTicket).where(
            OrderTicket.session_id == s.id, OrderTicket.status == 1)) or 0
        project = db.get(Project, s.project_id)
        result.append({
            "id": s.id, "project_id": s.project_id, "project_title": project.title if project else None,
            "session_date": s.session_date.isoformat() if s.session_date else None,
            "start_time": s.start_time.strftime("%H:%M") if s.start_time else None,
            "end_time": s.end_time.strftime("%H:%M") if s.end_time else None,
            "capacity": s.capacity, "remaining": s.remaining, "sold": sold, "verified": verified,
            "price": float(s.price) if s.price else 0, "status": s.status,
        })
    return ok(result)
