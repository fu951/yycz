"""项目 API：列表、详情、方案提交、场次。"""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.cache import invalidate, ttl_cache
from app.core.database import get_db
from app.models import Project, ProjectPlan, ProjectSession, ProjectStage, User
from app.schemas.common import ok
from app.schemas.models import ProjectOut, ProjectPlanCreate, ProjectPlanOut, SessionOut

router = APIRouter(prefix="/project", tags=["项目"])

# 合法阶段流转（对应 APP功能大纲状态机）
_STAGE_FLOW = {
    "idea": ["validating"], "validating": ["scenic_review"], "scenic_review": ["design"],
    "design": ["develop"], "develop": ["beta"], "beta": ["operating"],
    "operating": ["review"], "review": ["operating", "paused"], "paused": ["operating", "ended"], "ended": [],
}


@router.get("", summary="项目列表")
@ttl_cache(3, lambda status, page, page_size, db: f"project:{status}:{page}:{page_size}")
def list_projects(status: str | None = None, page: int = 1, page_size: int = 10, db: Session = Depends(get_db)):
    stmt = select(Project).where(Project.audit_status == 1)
    if status:
        stmt = stmt.where(Project.status == status)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    # 正式运营项目优先展示（可购买优先）
    operating_first = case((Project.status == "operating", 0), (Project.status == "beta", 1), else_=2)
    items = db.scalars(stmt.order_by(operating_first, Project.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return ok({"total": total, "items": [ProjectOut.model_validate(p).model_dump() for p in items]})


@router.get("/{project_id}", summary="项目详情")
def project_detail(project_id: int, db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    sessions = db.scalars(select(ProjectSession).where(ProjectSession.project_id == project_id).order_by(ProjectSession.session_date)).all()
    return ok({
        **ProjectOut.model_validate(p).model_dump(),
        "sessions": [SessionOut.model_validate(s).model_dump() for s in sessions],
    })


@router.get("/{project_id}/sessions", summary="场次列表")
def list_sessions(project_id: int, db: Session = Depends(get_db)):
    items = db.scalars(select(ProjectSession).where(
        ProjectSession.project_id == project_id, ProjectSession.status.in_([1, 2])
    ).order_by(ProjectSession.session_date, ProjectSession.start_time)).all()
    return ok([SessionOut.model_validate(s).model_dump() for s in items])


@router.post("/{project_id}/stage", summary="推进项目阶段")
def advance_stage(project_id: int, to_status: str, comment: str | None = None,
                  user: User = Depends(require_roles("scenic", "creator", "operator", "platform")), db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    if to_status not in _STAGE_FLOW.get(p.status, []):
        raise HTTPException(status_code=400, detail=f"状态 {p.status} 不能直接流转到 {to_status}")
    db.add(ProjectStage(project_id=project_id, from_status=p.status, to_status=to_status, operator_id=user.id, comment=comment))
    p.status = to_status
    db.commit()
    return ok({"project_id": project_id, "status": to_status})


@router.post("/plans", summary="创作者提交方案")
def submit_plan(req: ProjectPlanCreate, user: User = Depends(require_roles("creator")), db: Session = Depends(get_db)):
    if not db.get(Project, req.project_id):
        raise HTTPException(status_code=404, detail="项目不存在")
    plan = ProjectPlan(**req.model_dump(), creator_id=user.id)
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return ok(ProjectPlanOut.model_validate(plan).model_dump())


@router.get("/{project_id}/stages", summary="项目阶段流转记录")
def list_stages(project_id: int, db: Session = Depends(get_db)):
    items = db.scalars(select(ProjectStage).where(ProjectStage.project_id == project_id).order_by(ProjectStage.id.desc())).all()
    return ok([{
        "id": s.id, "from_status": s.from_status, "to_status": s.to_status,
        "comment": s.comment, "operator_id": s.operator_id,
        "created_at": s.created_at.isoformat() if s.created_at else None,
    } for s in items])


@router.post("/{project_id}/update-log", summary="追加项目更新日志")
def append_update_log(project_id: int, content: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = db.get(Project, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    entry = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {content}"
    p.update_log = (p.update_log + "\n" + entry) if p.update_log else entry
    db.add(p)
    db.commit()
    return ok({"updated": True, "log": p.update_log})


@router.get("/{project_id}/plans", summary="项目方案列表")
def list_plans(project_id: int, db: Session = Depends(get_db)):
    items = db.scalars(select(ProjectPlan).where(ProjectPlan.project_id == project_id).order_by(ProjectPlan.id.desc())).all()
    return ok([ProjectPlanOut.model_validate(p).model_dump() for p in items])
