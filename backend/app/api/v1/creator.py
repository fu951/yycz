"""创作者端 API：机构认证、项目机会、方案、结算。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import Creation, OrgAuthMaterial, Project, ProjectPlan, SettlementRecord, User
from app.schemas.admin import OrgAuthOut, OrgAuthSubmit
from app.schemas.common import ok

router = APIRouter(prefix="/creator", tags=["创作者"])


@router.post("/auth", summary="提交创作者认证")
def submit_auth(req: OrgAuthSubmit, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if req.org_type != "creator":
        raise HTTPException(status_code=400, detail="创作者认证 org_type 须为 creator")
    m = db.scalar(select(OrgAuthMaterial).where(OrgAuthMaterial.user_id == user.id, OrgAuthMaterial.org_type == "creator"))
    if m:
        m.org_name = req.org_name
        m.materials = req.materials
        m.review_status = 0
    else:
        m = OrgAuthMaterial(user_id=user.id, org_type="creator", org_name=req.org_name, materials=req.materials)
        db.add(m)
    db.commit()
    db.refresh(m)
    return ok(OrgAuthOut.model_validate(m).model_dump())


@router.get("/auth", summary="创作者认证状态")
def auth_status(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = db.scalar(select(OrgAuthMaterial).where(OrgAuthMaterial.user_id == user.id, OrgAuthMaterial.org_type == "creator"))
    return ok(OrgAuthOut.model_validate(m).model_dump() if m else None)


@router.get("/opportunities", summary="项目机会大厅")
def opportunities(db: Session = Depends(get_db)):
    # 已被景区认领、进入方案征集阶段的需求，且无已通过方案
    stmt = select(Creation).where(
        Creation.status.in_(["validating", "scenic_review"]),
        Creation.claimed_scenic_id.isnot(None),
        Creation.is_confirmed.is_(True),
    )
    items = db.scalars(stmt.order_by(Creation.id.desc()).limit(50)).all()
    return ok([{
        "creation_id": c.id, "title": c.title, "content": c.content,
        "exp_type": c.exp_type, "scenic_area_id": c.claimed_scenic_id,
        "support_count": c.support_count, "intention_count": c.intention_count,
        "status": c.status, "created_at": c.created_at.isoformat() if c.created_at else None,
    } for c in items])


@router.get("/me/projects", summary="我参与的项目")
def my_projects(user: User = Depends(require_roles("creator")), db: Session = Depends(get_db)):
    items = db.scalars(select(Project).where(Project.creator_id == user.id).order_by(Project.id.desc())).all()
    return ok([{"id": p.id, "title": p.title, "status": p.status, "price": float(p.price) if p.price else None,
                "created_at": p.created_at.isoformat() if p.created_at else None} for p in items])


@router.get("/me/plans", summary="我的方案")
def my_plans(user: User = Depends(require_roles("creator")), db: Session = Depends(get_db)):
    items = db.scalars(select(ProjectPlan).where(ProjectPlan.creator_id == user.id).order_by(ProjectPlan.id.desc())).all()
    return ok([{"id": p.id, "project_id": p.project_id, "title": p.title, "review_status": p.review_status,
                "review_comment": p.review_comment, "created_at": p.created_at.isoformat() if p.created_at else None} for p in items])


@router.get("/me/settlements", summary="我的结算明细")
def my_settlements(user: User = Depends(require_roles("creator")), db: Session = Depends(get_db)):
    items = db.scalars(select(SettlementRecord).where(
        SettlementRecord.user_id == user.id, SettlementRecord.role == "creator").order_by(SettlementRecord.id.desc()).limit(100)).all()
    return ok([{"id": s.id, "settlement_id": s.settlement_id, "amount": float(s.amount),
                "tax_amount": float(s.tax_amount), "status": s.status, "created_at": s.created_at.isoformat() if s.created_at else None} for s in items])
