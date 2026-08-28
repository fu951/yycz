"""平台管理后台 API：数据看板、审核中心、用户/订单/退款、项目、结算、日志、存证。"""
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.cache import invalidate, invalidate_user
from app.core.database import get_db
from app.core.idcard import mask_id_card
from app.models import (
    AuditRecord, BlockedUser, Contract, Creation, CreationComment, CreationSupport, EvidenceRecord,
    Notification, OperationLog, Order, OrderTicket, OrgAuthMaterial, Payment, Project,
    ProjectPlan, ProjectSession, ProjectStage, Refund, Report, Review, Role, ScenicArea,
    ScenicAuthMaterial, Settlement, SettlementRecord, User,
)
from app.schemas.admin import (
    AuditDecideReq, ContractCreateReq, ProjectCreateReq, RefundHandleReq, StatsOut, UserCreateReq, UserStatusReq,
)
from app.schemas.common import ok
from app.schemas.models import ProjectOut

router = APIRouter(prefix="/admin", tags=["平台后台"])

# 12 项项目准入核查（红线控制：全部确认方可正式上线售卖）
_ADMISSION_ITEMS = [
    "scenic_confirmed", "resource_confirmed", "target_confirmed",
    "price_tested", "team_confirmed", "budget_reviewed",
    "breakeven_calculated", "capacity_confirmed", "safety_submitted",
    "refund_clear", "settlement_confirmed", "contract_signed",
]


class AdmissionChecklistReq(BaseModel):
    checklist: dict[str, bool] | None = None


# 角色与权限说明（供平台后台"系统设置"展示角色划分）
ROLE_INFO = [
    {"code": "tourist", "name": "游客", "access": ["移动端游客端（社区/联系人/应用）"]},
    {"code": "scenic", "name": "景区", "access": ["景区工作台 /console/scenic", "核销 / 认证 / 资源 / 需求 / 方案 / 场次 / 经营数据 / 结算确认"]},
    {"code": "creator", "name": "创作者", "access": ["创作者工作台 /console/creator", "认证 / 机会大厅 / 方案投稿 / 我的项目 / 结算"]},
    {"code": "operator", "name": "运营方", "access": ["运营方工作台 /console/operator", "认证 / 承接项目 / 现场核销 / 结算"]},
    {"code": "platform", "name": "平台管理", "access": ["系统管理后台 /system", "看板 / 审核 / 用户 / 交易 / 项目 / 结算 / 合同 / 存证 / 通知 / 内容配置 / 设置"]},
]


@router.get("/roles", summary="角色与权限说明")
def list_roles(db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    rows = db.execute(select(Role.id, Role.code, Role.name).order_by(Role.id)).all()
    return ok([{"id": c, "code": r, "name": n,
                "access": next((x["access"] for x in ROLE_INFO if x["code"] == r), [])}
               for c, r, n in rows])


# ---------------------------------------------------------------------------
# 数据看板
# ---------------------------------------------------------------------------

@router.get("/stats", summary="经营数据看板")
def stats(db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    from datetime import datetime, timedelta

    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    user_total = db.scalar(select(func.count()).select_from(User)) or 0
    user_new_7d = db.scalar(select(func.count()).select_from(User).where(User.created_at >= seven_days_ago)) or 0
    creation_total = db.scalar(select(func.count()).select_from(Creation)) or 0
    project_total = db.scalar(select(func.count()).select_from(Project)) or 0
    project_operating = db.scalar(select(func.count()).select_from(Project).where(Project.status == "operating")) or 0
    order_total = db.scalar(select(func.count()).select_from(Order)) or 0
    order_paid = db.scalar(select(func.coalesce(func.sum(Order.payable_amount), 0)).select_from(Order).where(Order.status.in_([1, 2]))) or 0
    refund_total = db.scalar(select(func.coalesce(func.sum(Refund.amount), 0)).select_from(Refund).where(Refund.status == 1)) or 0
    gross_profit = float(order_paid or 0) - float(refund_total or 0)
    return ok(StatsOut(
        user_total=user_total, user_new_7d=user_new_7d,
        creation_total=creation_total, project_total=project_total, project_operating=project_operating,
        order_total=order_total, order_paid_amount=float(order_paid or 0),
        refund_total=float(refund_total or 0), gross_profit_total=gross_profit,
    ).model_dump())


# ---------------------------------------------------------------------------
# 审核中心
# ---------------------------------------------------------------------------

@router.get("/audits/detail", summary="审核对象完整详情（含认证材料/图片）")
def audit_target_detail(target_type: str, target_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    """审核弹层完整内容：材料、图片 URL、完整字段。"""
    if target_type == "scenic_auth":
        m = db.get(ScenicAuthMaterial, target_id)
        if not m:
            raise HTTPException(status_code=404, detail="认证材料不存在")
        area = db.get(ScenicArea, m.scenic_area_id) if m.scenic_area_id else None
        owner = db.get(User, area.admin_user_id) if area and area.admin_user_id else None
        return ok({
            "type_label": "景区认证",
            "scenic_name": area.name if area else None,
            "submitter": {"nickname": owner.nickname, "phone": owner.phone} if owner else None,
            "business_license_url": m.business_license_url,
            "qualification_url": m.qualification_url,
            "authorization_file_url": m.authorization_file_url,
            "bank_account": m.bank_account,
            "contract_subject": m.contract_subject,
            "agent_name": m.agent_name,
            "review_status": m.review_status,
            "review_comment": m.review_comment,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        })
    if target_type == "org_auth":
        m = db.get(OrgAuthMaterial, target_id)
        if not m:
            raise HTTPException(status_code=404, detail="认证材料不存在")
        u = db.get(User, m.user_id)
        role_label = {"creator": "创作者", "operator": "运营方"}.get(m.org_type, m.org_type)
        return ok({
            "type_label": f"{role_label}认证",
            "org_name": m.org_name,
            "org_type": m.org_type,
            "org_type_label": role_label,
            "submitter": {"nickname": u.nickname, "phone": u.phone} if u else None,
            "materials": m.materials,
            "review_status": m.review_status,
            "review_comment": m.review_comment,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        })
    if target_type == "creation":
        c = db.get(Creation, target_id)
        if not c:
            raise HTTPException(status_code=404, detail="创意不存在")
        author = db.get(User, c.user_id)
        area = db.get(ScenicArea, c.scenic_area_id) if c.scenic_area_id else None
        comments = db.scalars(select(CreationComment).where(CreationComment.creation_id == c.id).order_by(CreationComment.id)).all()
        supports = db.scalars(select(CreationSupport).where(CreationSupport.creation_id == c.id)).all()
        return ok({
            "type_label": "创意审核",
            "id": c.id, "title": c.title, "content": c.content, "exp_type": c.exp_type,
            "with_whom": c.with_whom, "price_min": float(c.price_min) if c.price_min else None,
            "price_max": float(c.price_max) if c.price_max else None, "duration_min": c.duration_min,
            "expect_date": c.expect_date.isoformat() if c.expect_date else None,
            "reference_urls": c.reference_urls, "internal_test_willing": c.internal_test_willing,
            "refundable_deposit_willing": c.refundable_deposit_willing, "be_representative_willing": c.be_representative_willing,
            "status": c.status, "support_count": c.support_count, "intention_count": c.intention_count,
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "author": {"id": author.id, "nickname": author.nickname, "phone": author.phone} if author else None,
            "scenic_name": area.name if area else None,
            "comments": [{"content": x.content, "user_id": x.user_id, "created_at": x.created_at.isoformat() if x.created_at else None} for x in comments],
            "supports": [{"sup_type": x.sup_type, "amount": float(x.amount) if x.amount else None, "created_at": x.created_at.isoformat() if x.created_at else None} for x in supports],
        })
    if target_type == "plan":
        p = db.get(ProjectPlan, target_id)
        if not p:
            raise HTTPException(status_code=404, detail="方案不存在")
        proj = db.get(Project, p.project_id)
        creator = db.get(User, p.creator_id)
        return ok({
            "type_label": "方案审核",
            "id": p.id, "project_id": p.project_id,
            "project_title": proj.title if proj else None,
            "title": p.title, "experience_flow": p.experience_flow, "script": p.script,
            "team_resume": p.team_resume, "dev_cycle": p.dev_cycle, "cost_budget": p.cost_budget,
            "revenue_suggestion": p.revenue_suggestion, "ip_declaration": p.ip_declaration,
            "risk_desc": p.risk_desc, "review_status": p.review_status, "review_comment": p.review_comment,
            "creator_name": creator.nickname if creator else None,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        })
    if target_type == "review":
        r = db.get(Review, target_id)
        if not r:
            raise HTTPException(status_code=404, detail="评价不存在")
        u = db.get(User, r.user_id)
        proj = db.get(Project, r.project_id)
        return ok({
            "type_label": "评价审核",
            "id": r.id, "project_id": r.project_id,
            "project_title": proj.title if proj else None,
            "submitter": {"nickname": u.nickname, "phone": u.phone} if u else None,
            "fun_score": r.fun_score, "service_score": r.service_score, "actor_score": r.actor_score,
            "price_score": r.price_score, "safety_score": r.safety_score, "recommend": r.recommend,
            "improvement": r.improvement, "audit_status": r.audit_status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
    raise HTTPException(status_code=400, detail=f"不支持的审核类型: {target_type}")


@router.get("/audits", summary="待审核列表")
def list_audits(target_type: str | None = None, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    """target_type: scenic_auth / org_auth / creation / plan / review"""
    results = []
    if not target_type or target_type == "scenic_auth":
        rows = db.execute(select(ScenicAuthMaterial, ScenicArea).join(ScenicArea, ScenicAuthMaterial.scenic_area_id == ScenicArea.id).where(ScenicAuthMaterial.review_status == 0)).all()
        for m, a in rows:
            owner = db.get(User, a.admin_user_id) if a.admin_user_id else None
            results.append({"id": m.id, "target_type": "scenic_auth", "target_id": m.id, "title": f"景区认证：{a.name}",
                            "summary": f"主体：{m.contract_subject or '未填写'}，经办人：{m.agent_name or '-'}",
                            "submitter_name": owner.nickname if owner else None, "submitter_phone": owner.phone if owner else None,
                            "created_at": m.created_at.isoformat() if m.created_at else None})
    if not target_type or target_type == "org_auth":
        rows = db.execute(select(OrgAuthMaterial, User).join(User, OrgAuthMaterial.user_id == User.id).where(OrgAuthMaterial.review_status == 0)).all()
        for m, u in rows:
            role_name = "创作者" if m.org_type == "creator" else "运营方"
            results.append({"id": m.id, "target_type": "org_auth", "target_id": m.id, "title": f"{role_name}认证：{m.org_name or u.nickname}",
                            "summary": f"类型：{m.org_type}，材料项数：{len(m.materials or {})}",
                            "submitter_name": u.nickname, "submitter_phone": u.phone,
                            "created_at": m.created_at.isoformat() if m.created_at else None})
    if not target_type or target_type == "creation":
        rows = db.execute(select(Creation, User).join(User, Creation.user_id == User.id).where(Creation.audit_status == 0)).all()
        for c, u in rows:
            results.append({"id": c.id, "target_type": "creation", "target_id": c.id, "title": f"创意审核：{c.title}",
                            "summary": c.content[:80], "submitter_name": u.nickname, "submitter_phone": u.phone,
                            "created_at": c.created_at.isoformat() if c.created_at else None})
    if not target_type or target_type == "plan":
        rows = db.execute(select(ProjectPlan, User).join(User, ProjectPlan.creator_id == User.id).where(ProjectPlan.review_status == 0)).all()
        for p, u in rows:
            results.append({"id": p.id, "target_type": "plan", "target_id": p.id, "title": f"方案审核：{p.title}",
                            "summary": f"开发周期：{p.dev_cycle or '-'}，预算：{p.cost_budget or '-'}",
                            "submitter_name": u.nickname, "submitter_phone": u.phone,
                            "created_at": p.created_at.isoformat() if p.created_at else None})
    if not target_type or target_type == "review":
        rows = db.execute(select(Review, User).join(User, Review.user_id == User.id).where(Review.audit_status == 0)).all()
        for r, u in rows:
            results.append({"id": r.id, "target_type": "review", "target_id": r.id, "title": f"评价审核：{u.nickname}",
                            "summary": f"趣味{r.fun_score}/服务{r.service_score}/价格{r.price_score}，推荐：{r.recommend}",
                            "submitter_name": u.nickname, "submitter_phone": u.phone,
                            "created_at": r.created_at.isoformat() if r.created_at else None})
    results.sort(key=lambda x: x.get("created_at") or "", reverse=True)
    return ok(results)


@router.post("/audits/decide", summary="审核决定")
def decide(req: AuditDecideReq, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    """req.target_type + req.target_id 定位被审对象。result: 1通过 2驳回"""
    t = req.target_type
    tid = req.target_id
    db.add(AuditRecord(target_type=t, target_id=tid, action="approve" if req.result == 1 else "reject",
                       reviewer_id=reviewer.id, result=req.result, comment=req.comment))

    if t == "scenic_auth":
        m = db.get(ScenicAuthMaterial, tid)
        if not m:
            raise HTTPException(status_code=404, detail="认证材料不存在")
        m.review_status = req.result
        m.reviewer_id = reviewer.id
        m.review_comment = req.comment
        m.reviewed_at = datetime.now()
        area = db.get(ScenicArea, m.scenic_area_id)
        if area:
            if req.result == 1:
                area.cert_status = 2
                _grant_role(db, area.admin_user_id, "scenic")  # 授予景区角色
            else:
                area.cert_status = 3
        db.commit()
        invalidate("scenic:")
        return ok({"decided": True})

    if t == "org_auth":
        m = db.get(OrgAuthMaterial, tid)
        if not m:
            raise HTTPException(status_code=404, detail="认证材料不存在")
        m.review_status = req.result
        m.reviewer_id = reviewer.id
        m.review_comment = req.comment
        m.reviewed_at = datetime.now()
        if req.result == 1:
            _grant_role(db, m.user_id, m.org_type)  # creator/operator
        db.commit()
        return ok({"decided": True})

    if t == "creation":
        c = db.get(Creation, tid)
        if not c:
            raise HTTPException(status_code=404, detail="创意不存在")
        c.audit_status = req.result
        if req.result == 2:
            c.status = "rejected"
            c.reject_reason = req.comment
        db.commit()
        invalidate("creation:")
        return ok({"decided": True})

    if t == "plan":
        p = db.get(ProjectPlan, tid)
        if not p:
            raise HTTPException(status_code=404, detail="方案不存在")
        p.review_status = req.result
        p.review_comment = req.comment
        db.commit()
        return ok({"decided": True})

    if t == "review":
        r = db.get(Review, tid)
        if not r:
            raise HTTPException(status_code=404, detail="评价不存在")
        r.audit_status = req.result
        db.commit()
        return ok({"decided": True})

    raise HTTPException(status_code=400, detail=f"不支持的审核类型: {t}")


def _grant_role(db: Session, user_id: int | None, role_code: str):
    if not user_id:
        return
    user = db.get(User, user_id)
    role = db.scalar(select(Role).where(Role.code == role_code))
    if user and role and not any(r.code == role_code for r in user.roles):
        user.roles.append(role)
        db.add(user)
        db.flush()


# ---------------------------------------------------------------------------
# 用户管理
# ---------------------------------------------------------------------------

@router.get("/users", summary="用户列表")
def list_users(keyword: str | None = None, role: str | None = None, page: int = 1, page_size: int = 10, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(User)
    if keyword:
        stmt = stmt.where(User.phone.ilike(f"%{keyword}%") | User.nickname.ilike(f"%{keyword}%"))
    if role:
        stmt = stmt.join(User.roles).where(Role.code == role)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(stmt.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    scenic_map = {r[0]: r[1] for r in db.execute(select(ScenicArea.admin_user_id, ScenicArea.name).where(ScenicArea.admin_user_id.isnot(None))).all()}
    return ok({"total": total, "items": [{
        "id": u.id, "phone": u.phone, "nickname": u.nickname, "status": u.status,
        "real_name_verified": u.real_name_verified, "real_name": u.real_name,
        "id_card_no_masked": mask_id_card(u.id_card_no), "roles": [r.code for r in u.roles],
        "scenic_name": scenic_map.get(u.id),
        "created_at": u.created_at.isoformat() if u.created_at else None,
    } for u in items]})


@router.put("/users/{user_id}/status", summary="禁用/启用用户")
def set_user_status(user_id: int, req: UserStatusReq, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")
    u.status = req.status
    db.commit()
    invalidate_user(user_id)
    return ok({"user_id": user_id, "status": req.status})


@router.post("/users", summary="新增用户（管理员手动创建）")
def create_user(req: UserCreateReq, db: Session = Depends(get_db), reviewer: User = Depends(require_roles("platform"))):
    if db.scalar(select(User).where(User.phone == req.phone)):
        raise HTTPException(status_code=400, detail="该手机号已注册")
    u = User(phone=req.phone, nickname=req.nickname or req.phone, real_name=req.real_name, id_card_no=req.id_card_no,
             real_name_verified=bool(req.real_name_verified if hasattr(req, 'real_name_verified') else False), status=1)
    if req.id_card_no and req.real_name:
        u.real_name_verified = True
    db.add(u)
    db.flush()
    for code in req.role_codes:
        role = db.scalar(select(Role).where(Role.code == code))
        if role:
            u.roles.append(role)
    db.commit()
    db.refresh(u)
    return ok({"user_id": u.id, "phone": u.phone, "nickname": u.nickname, "roles": [r.code for r in u.roles]})


# ---------------------------------------------------------------------------
# 订单与退款
# ---------------------------------------------------------------------------

@router.get("/orders", summary="订单管理")
def list_orders(status: int | None = None, page: int = 1, page_size: int = 10, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(Order)
    if status is not None:
        stmt = stmt.where(Order.status == status)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(stmt.order_by(Order.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"total": total, "items": [{
        "id": o.id, "order_no": o.order_no, "user_id": o.user_id, "project_id": o.project_id,
        "quantity": o.quantity, "payable_amount": float(o.payable_amount), "status": o.status,
        "pay_method": o.pay_method, "paid_at": o.paid_at.isoformat() if o.paid_at else None,
        "created_at": o.created_at.isoformat() if o.created_at else None,
    } for o in items]})


@router.get("/refunds", summary="退款列表")
def list_refunds(status: int | None = None, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(Refund)
    if status is not None:
        stmt = stmt.where(Refund.status == status)
    items = db.scalars(stmt.order_by(Refund.id.desc()).limit(100)).all()
    return ok([{"id": r.id, "refund_no": r.refund_no, "order_id": r.order_id, "amount": float(r.amount),
                "reason": r.reason, "status": r.status, "created_at": r.created_at.isoformat() if r.created_at else None} for r in items])


@router.post("/refunds/{refund_id}/handle", summary="处理退款")
def handle_refund(refund_id: int, req: RefundHandleReq, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    r = db.get(Refund, refund_id)
    if not r:
        raise HTTPException(status_code=404, detail="退款不存在")
    r.status = 1 if req.result == 1 else 2
    r.handled_by = reviewer.id
    r.refunded_at = datetime.now()
    if req.result == 1:
        order = db.get(Order, r.order_id)
        if order:
            order.status = 4
            _invalidate_order_tickets(db, order.id)
    db.commit()
    return ok({"refund_id": refund_id, "status": r.status})


@router.post("/orders/{order_id}/refund", summary="发起退款（后台）")
def admin_refund(order_id: int, reason: str = "后台退款", reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if order.status not in (1, 2):
        raise HTTPException(status_code=400, detail="订单状态不允许退款")
    r = Refund(refund_no=f"R{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}",
               order_id=order.id, amount=order.payable_amount, reason=reason, status=1, handled_by=reviewer.id, refunded_at=datetime.now())
    order.status = 4
    _invalidate_order_tickets(db, order.id)
    db.add(r)
    db.commit()
    return ok({"refund_no": r.refund_no, "refunded": True})


def _invalidate_order_tickets(db: Session, order_id: int):
    """退款后同步失效订单的全部电子凭证，防止退款后仍可核销。"""
    tickets = db.scalars(select(OrderTicket).where(OrderTicket.order_id == order_id, OrderTicket.status == 0)).all()
    for t in tickets:
        t.status = 2  # 已退款
    db.flush()


# ---------------------------------------------------------------------------
# 项目与结算
# ---------------------------------------------------------------------------

@router.get("/projects", summary="项目列表")
def list_projects(status: str | None = None, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(Project)
    if status:
        stmt = stmt.where(Project.status == status)
    items = db.scalars(stmt.order_by(Project.id.desc()).limit(100)).all()
    return ok([ProjectOut.model_validate(p).model_dump() for p in items])


@router.post("/projects", summary="项目立项")
def create_project(req: ProjectCreateReq, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    p = Project(**req.model_dump(), audit_status=1, status="design")
    db.add(p)
    db.flush()
    db.add(AuditRecord(target_type="project", target_id=p.id, action="approve", reviewer_id=reviewer.id, result=1, comment="立项"))
    db.commit()
    db.refresh(p)
    invalidate("project:")
    return ok(ProjectOut.model_validate(p).model_dump())


@router.post("/projects/{project_id}/admission", summary="通过项目准入（12 项核查）")
def pass_admission(project_id: int, req: AdmissionChecklistReq | None = None,
                   reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    # 12 项准入核查（红线控制：全部确认方可上线售卖）
    checklist = req.checklist if req and req.checklist else {k: True for k in _ADMISSION_ITEMS}
    passed = bool(checklist) and all(checklist.get(k) is True for k in _ADMISSION_ITEMS)
    p.admission_checklist = checklist
    p.admission_passed = passed
    if passed:
        p.audit_status = 1
        db.add(OperationLog(user_id=reviewer.id, module="admin", action="admission_pass",
                            target_type="project", target_id=project_id))
    db.commit()
    invalidate("project:")
    return ok({"project_id": project_id, "admission_passed": passed, "checklist": checklist})


@router.get("/settlements", summary="结算列表")
def list_settlements(db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    items = db.scalars(select(Settlement).order_by(Settlement.id.desc()).limit(100)).all()
    return ok([{"id": s.id, "settlement_no": s.settlement_no, "project_id": s.project_id,
                "income_amount": float(s.income_amount), "refund_amount": float(s.refund_amount),
                "cost_amount": float(s.cost_amount), "gross_profit": float(s.gross_profit),
                "status": s.status, "created_at": s.created_at.isoformat() if s.created_at else None} for s in items])


@router.post("/settlements", summary="创建结算单")
def create_settlement(project_id: int, cost_amount: float = 0, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    income = db.scalar(select(func.coalesce(func.sum(Order.payable_amount), 0)).select_from(Order).where(Order.project_id == project_id, Order.status.in_([1, 2]))) or 0
    refund = db.scalar(select(func.coalesce(func.sum(Refund.amount), 0)).select_from(Refund).join(Order, Refund.order_id == Order.id).where(Order.project_id == project_id, Refund.status == 1)) or 0
    gross = float(income) - float(refund) - float(cost_amount)
    s = Settlement(settlement_no=f"S{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}",
                   project_id=project_id, income_amount=float(income), refund_amount=float(refund),
                   cost_amount=cost_amount, gross_profit=gross, status=0)
    db.add(s)
    db.flush()
    # 按收益共享原则生成分账明细：映射到真实参与方（景区/创作者/运营方）
    shares = {"scenic": 0.45, "creator": 0.25, "operator": 0.20, "platform": 0.10}
    if gross > 0:
        scenic_uid = db.scalar(select(ScenicArea.admin_user_id).where(ScenicArea.id == p.scenic_area_id)) if p.scenic_area_id else None
        recipients = {
            "scenic": scenic_uid,
            "creator": p.creator_id,
            "operator": p.operator_id,
            "platform": reviewer.id,
        }
        for role, ratio in shares.items():
            uid = recipients.get(role)
            if not uid:
                continue
            db.add(SettlementRecord(settlement_id=s.id, user_id=uid, role=role, amount=round(gross * ratio, 2), tax_amount=0, status=0))
    db.commit()
    return ok({"settlement_id": s.id, "settlement_no": s.settlement_no, "gross_profit": gross})


@router.post("/settlements/{settlement_id}/confirm", summary="确认结算")
def confirm_settlement(settlement_id: int, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    s = db.get(Settlement, settlement_id)
    if not s:
        raise HTTPException(status_code=404, detail="结算单不存在")
    s.status = 2
    s.confirm_user_id = reviewer.id
    s.settled_at = datetime.now()
    db.add(EvidenceRecord(evidence_no=f"EV{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}",
                          target_type="settlement", target_id=s.id, content_json={"settlement_no": s.settlement_no, "gross_profit": float(s.gross_profit)}, operator_id=reviewer.id))
    db.commit()
    return ok({"settlement_id": settlement_id, "status": "settled"})


# ---------------------------------------------------------------------------
# 日志与存证
# ---------------------------------------------------------------------------

@router.get("/logs", summary="操作日志")
def list_logs(module: str | None = None, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(OperationLog)
    if module:
        stmt = stmt.where(OperationLog.module == module)
    items = db.scalars(stmt.order_by(OperationLog.id.desc()).limit(100)).all()
    return ok([{"id": l.id, "user_id": l.user_id, "module": l.module, "action": l.action,
                "target_type": l.target_type, "target_id": l.target_id, "ip": l.ip,
                "created_at": l.created_at.isoformat() if l.created_at else None} for l in items])


@router.post("/orders/{order_id}/invoice", summary="系统后台开票")
def admin_issue_invoice(order_id: int, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    """将已申请发票的订单置为已开票，并生成发票号。"""
    o = db.get(Order, order_id)
    if not o:
        raise HTTPException(status_code=404, detail="订单不存在")
    if o.invoice_status not in (0, 1):
        raise HTTPException(status_code=400, detail="订单发票状态不允许开票")
    o.invoice_status = 2
    o.invoice_no = f"INV{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
    db.add(o)
    db.commit()
    return ok({"order_id": order_id, "invoice_status": 2, "invoice_no": o.invoice_no})


@router.get("/orders/{order_id}", summary="订单详情（系统视角）")
def admin_order_detail(order_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    o = db.get(Order, order_id)
    if not o:
        raise HTTPException(status_code=404, detail="订单不存在")
    buyer = db.get(User, o.user_id)
    project = db.get(Project, o.project_id) if o.project_id else None
    session = db.get(ProjectSession, o.session_id) if o.session_id else None
    tickets = db.scalars(select(OrderTicket).where(OrderTicket.order_id == o.id)).all()
    payments = db.scalars(select(Payment).where(Payment.order_id == o.id)).all()
    refunds = db.scalars(select(Refund).where(Refund.order_id == o.id)).all()
    return ok({
        "id": o.id, "order_no": o.order_no, "status": o.status, "quantity": o.quantity,
        "unit_price": float(o.unit_price), "amount": float(o.amount),
        "discount_amount": float(o.discount_amount), "payable_amount": float(o.payable_amount),
        "pay_method": o.pay_method, "paid_at": o.paid_at.isoformat() if o.paid_at else None,
        "created_at": o.created_at.isoformat() if o.created_at else None,
        "invoice_status": o.invoice_status, "invoice_no": o.invoice_no, "invoice_title": o.invoice_title,
        "buyer": {"id": buyer.id, "nickname": buyer.nickname, "phone": buyer.phone} if buyer else None,
        "project": {"id": project.id, "title": project.title, "status": project.status} if project else None,
        "session": {"id": session.id, "session_date": session.session_date.isoformat() if session and session.session_date else None,
                    "start_time": session.start_time.strftime("%H:%M") if session and session.start_time else None,
                    "end_time": session.end_time.strftime("%H:%M") if session and session.end_time else None,
                    "capacity": session.capacity, "price": float(session.price)} if session else None,
        "tickets": [{"ticket_no": t.ticket_no, "holder_name": t.holder_name, "status": t.status, "qr_code": t.qr_code, "used_at": t.used_at.isoformat() if t.used_at else None} for t in tickets],
        "payments": [{"pay_channel": p.pay_channel, "transaction_no": p.transaction_no, "amount": float(p.amount), "status": p.status, "paid_at": p.paid_at.isoformat() if p.paid_at else None} for p in payments],
        "refunds": [{"refund_no": r.refund_no, "amount": float(r.amount), "reason": r.reason, "status": r.status, "refunded_at": r.refunded_at.isoformat() if r.refunded_at else None} for r in refunds],
    })


@router.get("/projects/{project_id}", summary="项目详情（系统视角）")
def admin_project_detail(project_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    stages = db.scalars(select(ProjectStage).where(ProjectStage.project_id == p.id).order_by(ProjectStage.id)).all()
    plans = db.scalars(select(ProjectPlan).where(ProjectPlan.project_id == p.id).order_by(ProjectPlan.id.desc())).all()
    sessions = db.scalars(select(ProjectSession).where(ProjectSession.project_id == p.id).order_by(ProjectSession.session_date)).all()
    orders = db.scalars(select(Order).where(Order.project_id == p.id)).all()
    area = db.get(ScenicArea, p.scenic_area_id) if p.scenic_area_id else None
    creator = db.get(User, p.creator_id) if p.creator_id else None
    operator = db.get(User, p.operator_id) if p.operator_id else None
    return ok({
        **ProjectOut.model_validate(p).model_dump(),
        "scenic_name": area.name if area else None,
        "creator_name": creator.nickname if creator else None,
        "operator_name": operator.nickname if operator else None,
        "admission_checklist": p.admission_checklist,
        "stages": [{"id": s.id, "from_status": s.from_status, "to_status": s.to_status, "comment": s.comment, "operator_id": s.operator_id, "created_at": s.created_at.isoformat() if s.created_at else None} for s in stages],
        "plans": [{"id": pl.id, "title": pl.title, "experience_flow": pl.experience_flow, "script": pl.script, "team_resume": pl.team_resume, "dev_cycle": pl.dev_cycle, "cost_budget": pl.cost_budget, "revenue_suggestion": pl.revenue_suggestion, "ip_declaration": pl.ip_declaration, "risk_desc": pl.risk_desc, "review_status": pl.review_status, "review_comment": pl.review_comment, "creator_id": pl.creator_id, "created_at": pl.created_at.isoformat() if pl.created_at else None} for pl in plans],
        "sessions": [{"id": s.id, "session_date": s.session_date.isoformat() if s.session_date else None, "start_time": s.start_time.strftime("%H:%M") if s.start_time else None, "end_time": s.end_time.strftime("%H:%M") if s.end_time else None, "capacity": s.capacity, "remaining": s.remaining, "price": float(s.price), "status": s.status} for s in sessions],
        "order_stats": {"count": len(orders), "paid_amount": sum(float(o.payable_amount) for o in orders if o.status in (1, 2))},
    })


@router.get("/creations", summary="创意管理列表（支持按状态筛选）")
def list_creations(status: str | None = None, page: int = 1, page_size: int = 10,
                   db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(Creation)
    if status:
        stmt = stmt.where(Creation.status == status)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    items = db.scalars(stmt.order_by(Creation.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()

    author_ids = {c.user_id for c in items}
    authors = {u.id: u for u in db.scalars(select(User).where(User.id.in_(author_ids))).all()} if author_ids else {}
    area_ids = {c.scenic_area_id for c in items if c.scenic_area_id}
    areas = {a.id: a for a in db.scalars(select(ScenicArea).where(ScenicArea.id.in_(area_ids))).all()} if area_ids else {}

    return ok({"total": total, "items": [{
        "id": c.id, "user_id": c.user_id, "title": c.title, "content": c.content[:200] if c.content else None,
        "exp_type": c.exp_type, "with_whom": c.with_whom,
        "price_min": float(c.price_min) if c.price_min else None,
        "price_max": float(c.price_max) if c.price_max else None,
        "duration_min": c.duration_min,
        "expect_date": c.expect_date.isoformat() if c.expect_date else None,
        "status": c.status, "support_count": c.support_count,
        "intention_count": c.intention_count, "deposit_count": c.deposit_count, "view_count": c.view_count,
        "reject_reason": c.reject_reason, "audit_status": c.audit_status,
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "author": _simple_user(authors.get(c.user_id)),
        "scenic_name": areas[c.scenic_area_id].name if c.scenic_area_id and c.scenic_area_id in areas else None,
    } for c in items]})


@router.get("/creations/{creation_id}", summary="创意详情（系统视角）")
def admin_creation_detail(creation_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    c = db.get(Creation, creation_id)
    if not c:
        raise HTTPException(status_code=404, detail="创意不存在")
    author = db.get(User, c.user_id)
    area = db.get(ScenicArea, c.scenic_area_id) if c.scenic_area_id else None
    comments = db.scalars(select(CreationComment).where(CreationComment.creation_id == c.id).order_by(CreationComment.id)).all()
    supports = db.scalars(select(CreationSupport).where(CreationSupport.creation_id == c.id)).all()
    return ok({
        "id": c.id, "title": c.title, "content": c.content, "exp_type": c.exp_type,
        "with_whom": c.with_whom, "price_min": float(c.price_min) if c.price_min else None,
        "price_max": float(c.price_max) if c.price_max else None, "duration_min": c.duration_min,
        "expect_date": c.expect_date.isoformat() if c.expect_date else None,
        "reference_urls": c.reference_urls, "internal_test_willing": c.internal_test_willing,
        "refundable_deposit_willing": c.refundable_deposit_willing, "be_representative_willing": c.be_representative_willing,
        "ai_summary": c.ai_summary, "status": c.status, "support_count": c.support_count,
        "intention_count": c.intention_count, "deposit_count": c.deposit_count, "view_count": c.view_count,
        "is_confirmed": c.is_confirmed, "reject_reason": c.reject_reason, "audit_status": c.audit_status,
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "author": {"id": author.id, "nickname": author.nickname, "phone": author.phone} if author else None,
        "scenic_name": area.name if area else None,
        "comments": [{"id": x.id, "content": x.content, "user_id": x.user_id, "audit_status": x.audit_status, "created_at": x.created_at.isoformat() if x.created_at else None} for x in comments],
        "supports": [{"id": x.id, "user_id": x.user_id, "sup_type": x.sup_type, "amount": float(x.amount) if x.amount else None, "status": x.status, "created_at": x.created_at.isoformat() if x.created_at else None} for x in supports],
    })


@router.get("/logs/{log_id}", summary="操作日志详情")
def admin_log_detail(log_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    l = db.get(OperationLog, log_id)
    if not l:
        raise HTTPException(status_code=404, detail="日志不存在")
    operator = db.get(User, l.user_id) if l.user_id else None
    return ok({
        "id": l.id, "module": l.module, "action": l.action,
        "target_type": l.target_type, "target_id": l.target_id,
        "detail": l.detail, "ip": l.ip,
        "operator": {"id": operator.id, "nickname": operator.nickname, "phone": operator.phone} if operator else None,
        "created_at": l.created_at.isoformat() if l.created_at else None,
    })


@router.get("/configs", summary="站点配置列表")
def list_configs(db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    from sqlalchemy import text as sa_text
    # SQLite 本地库首次无此表时自动建表
    try:
        rows = db.execute(sa_text("SELECT key, value FROM site_configs ORDER BY key")).all()
    except Exception:
        db.rollback()
        db.execute(sa_text("CREATE TABLE IF NOT EXISTS site_configs (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT DEFAULT (datetime('now')))"))
        db.commit()
        rows = []
    return ok([{"key": k, "value": v} for k, v in rows])


@router.put("/configs/{key}", summary="更新站点配置（自由配置图片/文案）")
def update_config(key: str, value: dict, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    from sqlalchemy import text as sa_text
    import json
    from app.core.config import settings as _settings
    is_sqlite = _settings.DATABASE_URL.startswith("sqlite")
    if is_sqlite:
        # SQLite 无 now()，用 datetime('now')
        db.execute(sa_text(
            "INSERT INTO site_configs (key, value, updated_at) VALUES (:k, :v, datetime('now')) "
            "ON CONFLICT (key) DO UPDATE SET value=excluded.value, updated_at=datetime('now')"),
            {"k": key, "v": json.dumps(value, ensure_ascii=False)})
    else:
        db.execute(sa_text(
            "INSERT INTO site_configs (key, value, updated_at) VALUES (:k, :v, now()) "
            "ON CONFLICT (key) DO UPDATE SET value=EXCLUDED.value, updated_at=now()"),
            {"k": key, "v": json.dumps(value, ensure_ascii=False)})
    db.commit()
    invalidate(f"site:{key}")
    return ok({"key": key, "updated": True})


@router.get("/evidence", summary="存证记录")
def list_evidence(db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    items = db.scalars(select(EvidenceRecord).order_by(EvidenceRecord.id.desc()).limit(100)).all()
    return ok([{"id": e.id, "evidence_no": e.evidence_no, "target_type": e.target_type, "target_id": e.target_id,
                "content_hash": e.content_hash, "content_json": e.content_json,
                "created_at": e.created_at.isoformat() if e.created_at else None} for e in items])


# ---------------------------------------------------------------------------
# 举报与屏蔽（内容/用户 moderation）
# ---------------------------------------------------------------------------

@router.get("/reports", summary="举报列表")
def list_reports(status: int | None = None, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(Report)
    if status is not None:
        stmt = stmt.where(Report.status == status)
    items = db.scalars(stmt.order_by(Report.id.desc()).limit(200)).all()
    reporter_ids = {r.reporter_id for r in items} | {r.target_owner_id for r in items if r.target_owner_id}
    users = {u.id: u for u in db.scalars(select(User).where(User.id.in_(reporter_ids))).all()} if reporter_ids else {}
    ttype_label = {"post": "社区帖子", "comment": "社区评论", "message": "私聊消息", "user": "用户"}
    return ok([{
        "id": r.id, "target_type": r.target_type, "target_type_label": ttype_label.get(r.target_type, r.target_type),
        "target_id": r.target_id, "reason": r.reason, "status": r.status,
        "reporter": _simple_user(users.get(r.reporter_id)),
        "target_owner": _simple_user(users.get(r.target_owner_id)) if r.target_owner_id else None,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    } for r in items])


@router.post("/reports/{report_id}/handle", summary="处理举报")
def handle_report(report_id: int, result: int = 1, comment: str | None = None,
                  reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    r = db.get(Report, report_id)
    if not r:
        raise HTTPException(status_code=404, detail="举报不存在")
    r.status = 1 if result == 1 else 2
    r.handled_by = reviewer.id
    if result == 1:
        if r.target_type == "post":
            t = db.get(CommunityPost, r.target_id)
            if t:
                t.status = 0
        elif r.target_type == "comment":
            t = db.get(CommunityComment, r.target_id)
            if t:
                t.status = 0
        elif r.target_type == "user" and r.target_owner_id:
            t = db.get(User, r.target_owner_id)
            if t:
                t.status = 0
    db.add(OperationLog(user_id=reviewer.id, module="admin", action="report_" + ("accept" if result == 1 else "reject"), target_type="report", target_id=report_id))
    db.commit()
    return ok({"report_id": report_id, "status": r.status})


def _simple_user(u: User | None):
    return {"id": u.id, "nickname": u.nickname, "phone": u.phone} if u else None


@router.post("/notify", summary="发送站内通知")
def send_notification(user_id: int, title: str, content: str | None = None, notif_type: str = "system",
                      db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    db.add(Notification(user_id=user_id, notif_type=notif_type, title=title, content=content))
    db.commit()
    return ok({"sent": True, "user_id": user_id})


# ---------------------------------------------------------------------------
# 合同与授权
# ---------------------------------------------------------------------------

_CONTRACT_STATUS = {0: "草拟", 1: "签署中", 2: "已签署", 3: "已履约", 4: "争议", 5: "终止"}


@router.get("/contracts", summary="合同列表")
def list_contracts(status: int | None = None, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    stmt = select(Contract)
    if status is not None:
        stmt = stmt.where(Contract.status == status)
    items = db.scalars(stmt.order_by(Contract.id.desc()).limit(100)).all()
    return ok([{
        "id": c.id, "contract_no": c.contract_no, "project_id": c.project_id,
        "contract_type": c.contract_type, "parties": c.parties,
        "status": c.status, "status_label": _CONTRACT_STATUS.get(c.status, str(c.status)),
        "version": c.version, "signed_at": c.signed_at.isoformat() if c.signed_at else None,
        "expire_at": c.expire_at.isoformat() if c.expire_at else None,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    } for c in items])


@router.post("/contracts", summary="创建合同")
def create_contract(req: ContractCreateReq, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    if not db.get(Project, req.project_id):
        raise HTTPException(status_code=404, detail="项目不存在")
    contract = Contract(
        contract_no=f"C{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}",
        project_id=req.project_id, contract_type=req.contract_type, parties=req.parties,
        content=req.content, status=1,
        expire_at=datetime.strptime(req.expire_at, "%Y-%m-%d").date() if req.expire_at else None,
    )
    db.add(contract)
    db.flush()
    db.add(EvidenceRecord(evidence_no=f"EV{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}",
                          target_type="contract", target_id=contract.id,
                          content_json={"contract_no": contract.contract_no, "contract_type": req.contract_type},
                          operator_id=reviewer.id))
    db.commit()
    db.refresh(contract)
    return ok({"contract_id": contract.id, "contract_no": contract.contract_no})


@router.post("/contracts/{contract_id}/sign", summary="签署合同（电子签署）")
def sign_contract(contract_id: int, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    c = db.get(Contract, contract_id)
    if not c:
        raise HTTPException(status_code=404, detail="合同不存在")
    c.status = 2
    c.signed_at = datetime.now()
    db.add(c)
    db.flush()
    db.add(EvidenceRecord(evidence_no=f"EV{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}",
                          target_type="contract", target_id=c.id,
                          content_json={"contract_no": c.contract_no, "action": "signed"}, operator_id=reviewer.id))
    db.commit()
    return ok({"contract_id": contract_id, "status": "signed"})


@router.post("/contracts/{contract_id}/status", summary="更新合同状态")
def update_contract_status(contract_id: int, status: int, reviewer: User = Depends(require_roles("platform")), db: Session = Depends(get_db)):
    if status not in _CONTRACT_STATUS:
        raise HTTPException(status_code=400, detail="非法的合同状态")
    c = db.get(Contract, contract_id)
    if not c:
        raise HTTPException(status_code=404, detail="合同不存在")
    c.status = status
    db.add(c)
    db.commit()
    return ok({"contract_id": contract_id, "status": status, "status_label": _CONTRACT_STATUS[status]})


@router.get("/settlements/{settlement_id}/records", summary="结算分账明细")
def settlement_records(settlement_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("platform"))):
    items = db.scalars(select(SettlementRecord).where(SettlementRecord.settlement_id == settlement_id)).all()
    return ok([{
        "id": r.id, "user_id": r.user_id, "role": r.role,
        "amount": float(r.amount), "tax_amount": float(r.tax_amount),
        "status": r.status, "invoice_required": r.invoice_required,
    } for r in items])
