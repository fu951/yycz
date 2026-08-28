"""运营方端 API：机构认证、项目承接、运营项目、结算。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.database import get_db
from app.models import OrgAuthMaterial, Project, SettlementRecord, User
from app.schemas.admin import OrgAuthOut, OrgAuthSubmit
from app.schemas.common import ok

router = APIRouter(prefix="/operator", tags=["运营方"])


@router.post("/auth", summary="提交运营方认证")
def submit_auth(req: OrgAuthSubmit, user: User = Depends(require_roles("operator")), db: Session = Depends(get_db)):
    if req.org_type != "operator":
        raise HTTPException(status_code=400, detail="运营方认证 org_type 须为 operator")
    m = db.scalar(select(OrgAuthMaterial).where(OrgAuthMaterial.user_id == user.id, OrgAuthMaterial.org_type == "operator"))
    if m:
        m.org_name = req.org_name
        m.materials = req.materials
        m.review_status = 0
    else:
        m = OrgAuthMaterial(user_id=user.id, org_type="operator", org_name=req.org_name, materials=req.materials)
        db.add(m)
    db.commit()
    db.refresh(m)
    return ok(OrgAuthOut.model_validate(m).model_dump())


@router.get("/auth", summary="运营方认证状态")
def auth_status(user: User = Depends(require_roles("operator")), db: Session = Depends(get_db)):
    m = db.scalar(select(OrgAuthMaterial).where(OrgAuthMaterial.user_id == user.id, OrgAuthMaterial.org_type == "operator"))
    return ok(OrgAuthOut.model_validate(m).model_dump() if m else None)


@router.get("/opportunities", summary="可承接项目")
def opportunities(db: Session = Depends(get_db)):
    items = db.scalars(select(Project).where(Project.operator_id.is_(None), Project.status.in_(["develop", "beta", "operating"]))).all()
    return ok([{"id": p.id, "title": p.title, "description": p.description, "status": p.status,
                "price": float(p.price) if p.price else None, "target_users": p.target_users} for p in items])


@router.post("/projects/{project_id}/take", summary="承接项目")
def take_project(project_id: int, user: User = Depends(require_roles("operator")), db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    if p.operator_id is not None:
        raise HTTPException(status_code=400, detail="该项目已被承接")
    p.operator_id = user.id
    db.commit()
    return ok({"taken": True, "project_id": project_id})


@router.get("/me/projects", summary="我运营的项目")
def my_projects(user: User = Depends(require_roles("operator")), db: Session = Depends(get_db)):
    items = db.scalars(select(Project).where(Project.operator_id == user.id).order_by(Project.id.desc())).all()
    return ok([{"id": p.id, "title": p.title, "status": p.status, "price": float(p.price) if p.price else None,
                "created_at": p.created_at.isoformat() if p.created_at else None} for p in items])


@router.get("/me/settlements", summary="我的结算明细")
def my_settlements(user: User = Depends(require_roles("operator")), db: Session = Depends(get_db)):
    items = db.scalars(select(SettlementRecord).where(
        SettlementRecord.user_id == user.id, SettlementRecord.role == "operator").order_by(SettlementRecord.id.desc()).limit(100)).all()
    return ok([{"id": s.id, "settlement_id": s.settlement_id, "amount": float(s.amount),
                "tax_amount": float(s.tax_amount), "status": s.status, "created_at": s.created_at.isoformat() if s.created_at else None} for s in items])
