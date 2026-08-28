"""平台后台：社区管理 API（帖子列表、删除帖子、评论列表、删除评论）。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.database import get_db
from app.models import CommunityComment, CommunityPost, User
from app.schemas.common import ok
from app.utils import simple_user as _simple_user

router = APIRouter(prefix="/admin/community", tags=["平台后台-社区管理"])


@router.get("/posts", summary="社区帖子管理列表（支持搜索）")
def list_posts(
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("platform")),
):
    stmt = select(CommunityPost)
    if keyword:
        # 转义 ilike 通配符，防止全表扫描
        safe = keyword.replace("%", "\\%").replace("_", "\\_")
        stmt = stmt.where(
            CommunityPost.title.ilike(f"%{safe}%", escape="\\")
            | CommunityPost.content.ilike(f"%{safe}%", escape="\\")
        )
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    posts = db.scalars(
        stmt.order_by(CommunityPost.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    # 批量获取作者
    author_ids = {p.user_id for p in posts}
    authors = {}
    if author_ids:
        authors = {u.id: u for u in db.scalars(select(User).where(User.id.in_(author_ids))).all()}

    items = [{
        "id": p.id,
        "user_id": p.user_id,
        "author": _simple_user(authors.get(p.user_id)),
        "title": p.title,
        "content": p.content[:200],
        "category": p.category,
        "image_url": p.image_url,
        "like_count": p.like_count,
        "comment_count": p.comment_count,
        "is_pinned": p.is_pinned,
        "status": p.status,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    } for p in posts]
    return ok({"total": total, "items": items})


@router.post("/posts/{post_id}/delete", summary="删除社区帖子（软删除）")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("platform")),
):
    post = db.get(CommunityPost, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    if post.status == 0:
        raise HTTPException(status_code=400, detail="帖子已被删除")
    post.status = 0
    db.commit()
    return ok({"deleted": True, "post_id": post_id})


@router.get("/posts/{post_id}/comments", summary="帖子评论列表")
def list_comments(
    post_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("platform")),
):
    post = db.get(CommunityPost, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    comments = db.scalars(
        select(CommunityComment)
        .where(CommunityComment.post_id == post_id)
        .order_by(CommunityComment.id.asc())
    ).all()

    author_ids = {c.user_id for c in comments}
    authors = {}
    if author_ids:
        authors = {u.id: u for u in db.scalars(select(User).where(User.id.in_(author_ids))).all()}

    items = [{
        "id": c.id,
        "post_id": c.post_id,
        "user_id": c.user_id,
        "author": _simple_user(authors.get(c.user_id)),
        "parent_id": c.parent_id,
        "content": c.content,
        "like_count": c.like_count,
        "status": c.status,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    } for c in comments]
    return ok(items)


@router.post("/posts/{post_id}/comments/{comment_id}/delete", summary="删除评论（软删除）")
def delete_comment(
    post_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("platform")),
):
    post = db.get(CommunityPost, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    comment = db.get(CommunityComment, comment_id)
    if not comment or comment.post_id != post_id:
        raise HTTPException(status_code=404, detail="评论不存在")
    if comment.status == 0:
        raise HTTPException(status_code=400, detail="评论已被删除")
    comment.status = 0
    if post.comment_count > 0:
        post.comment_count -= 1
    db.commit()
    return ok({"deleted": True, "comment_id": comment_id})
