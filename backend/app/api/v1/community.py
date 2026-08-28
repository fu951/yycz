"""社区 API：游客讨论广场（发帖、列表、详情、点赞、评论）。"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.core.cache import invalidate, ttl_cache
from app.core.database import get_db
from app.models import CommunityComment, CommunityLike, CommunityPost, Report, User
from app.schemas.common import ok

router = APIRouter(prefix="/community", tags=["社区"])

CATEGORIES = {"闲聊", "游记攻略", "组队约伴", "求助问答", "体验分享", "官方公告"}


class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=128)
    content: str = Field(min_length=1, max_length=5000)
    category: str | None = Field(default=None, max_length=32)
    image_url: str | None = Field(default=None, max_length=512)


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)
    parent_id: int | None = None


class ReportReq(BaseModel):
    reason: str = Field(min_length=1, max_length=200)


def _author(user: User) -> dict:
    return {
        "id": user.id,
        "nickname": user.nickname,
        "avatar_url": user.avatar_url,
    }


def _post_out(post: CommunityPost, author: User, is_liked: bool, viewer_id: int) -> dict:
    return {
        "id": post.id,
        "user_id": post.user_id,
        "author": _author(author),
        "title": post.title,
        "content": post.content,
        "category": post.category,
        "image_url": post.image_url,
        "like_count": post.like_count,
        "comment_count": post.comment_count,
        "is_pinned": post.is_pinned,
        "is_liked": is_liked,
        "is_mine": post.user_id == viewer_id,
        "created_at": post.created_at.isoformat() if post.created_at else None,
    }


@router.post("/posts", summary="发布社区帖子")
def create_post(req: PostCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if req.category and req.category not in CATEGORIES:
        raise HTTPException(status_code=400, detail=f"话题分类不支持：{req.category}")
    post = CommunityPost(user_id=user.id, **req.model_dump())
    db.add(post)
    db.commit()
    db.refresh(post)
    invalidate("community:")
    return ok(_post_out(post, user, False, user.id))


@router.get("/posts", summary="社区帖子列表")
@ttl_cache(2, lambda category, sort, page, page_size, user, db: f"community:{user.id if user else 'anon'}:{category}:{sort}:{page}:{page_size}")
def list_posts(
    category: str | None = None,
    sort: str = "hot",  # hot / new
    page: int = 1,
    page_size: int = 10,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    stmt = select(CommunityPost).where(CommunityPost.status == 1)
    if category:
        stmt = stmt.where(CommunityPost.category == category)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    if sort == "new":
        stmt = stmt.order_by(CommunityPost.id.desc())
    else:
        stmt = stmt.order_by(
            (CommunityPost.like_count + CommunityPost.comment_count).desc(),
            CommunityPost.id.desc(),
        )
    posts = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()

    liked_ids = set()
    if posts and user:
        liked_ids = set(db.scalars(select(CommunityLike.post_id).where(
            CommunityLike.user_id == user.id,
            CommunityLike.post_id.in_([p.id for p in posts]),
        )).all())

    authors = {u.id: u for u in db.scalars(select(User).where(User.id.in_([p.user_id for p in posts]))).all()}
    uid = user.id if user else 0
    items = [_post_out(p, authors.get(p.user_id, user), p.id in liked_ids, uid) for p in posts]
    return ok({"total": total, "items": items, "page": page, "page_size": page_size})


@router.get("/posts/{post_id}", summary="社区帖子详情")
def post_detail(post_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.get(CommunityPost, post_id)
    if not post or post.status != 1:
        raise HTTPException(status_code=404, detail="帖子不存在")
    author = db.get(User, post.user_id) or user
    liked = bool(db.scalar(select(CommunityLike.id).where(
        CommunityLike.post_id == post_id, CommunityLike.user_id == user.id)))
    return ok(_post_out(post, author, liked, user.id))


@router.post("/posts/{post_id}/like", summary="点赞 / 取消点赞（切换）")
def toggle_like(post_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.get(CommunityPost, post_id)
    if not post or post.status != 1:
        raise HTTPException(status_code=404, detail="帖子不存在")
    existing = db.scalar(select(CommunityLike).where(
        CommunityLike.post_id == post_id, CommunityLike.user_id == user.id))
    if existing:
        db.delete(existing)
        post.like_count = max(0, post.like_count - 1)
        db.commit()
        invalidate("community:")
        return ok({"post_id": post_id, "liked": False, "like_count": post.like_count})
    db.add(CommunityLike(post_id=post_id, user_id=user.id))
    post.like_count += 1
    db.commit()
    invalidate("community:")
    return ok({"post_id": post_id, "liked": True, "like_count": post.like_count})


@router.get("/posts/{post_id}/comments", summary="帖子评论列表")
def list_comments(post_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not db.get(CommunityPost, post_id):
        raise HTTPException(status_code=404, detail="帖子不存在")
    comments = db.scalars(select(CommunityComment).where(
        CommunityComment.post_id == post_id, CommunityComment.status == 1
    ).order_by(CommunityComment.id.asc())).all()
    authors = {u.id: u for u in db.scalars(select(User).where(User.id.in_([c.user_id for c in comments]))).all()}
    return ok([{
        "id": c.id,
        "post_id": c.post_id,
        "user_id": c.user_id,
        "author": _author(authors.get(c.user_id, user)),
        "parent_id": c.parent_id,
        "content": c.content,
        "like_count": c.like_count,
        "is_mine": c.user_id == user.id,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    } for c in comments])


@router.post("/posts/{post_id}/report", summary="举报帖子")
def report_post(post_id: int, req: ReportReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.get(CommunityPost, post_id)
    if not post or post.status != 1:
        raise HTTPException(status_code=404, detail="帖子不存在")
    db.add(Report(reporter_id=user.id, target_type="post", target_id=post_id,
                  target_owner_id=post.user_id, reason=req.reason))
    db.commit()
    return ok({"reported": True, "post_id": post_id})


@router.post("/posts/{post_id}/comments/{comment_id}/report", summary="举报评论")
def report_comment(post_id: int, comment_id: int, req: ReportReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.get(CommunityPost, post_id)
    comment = db.get(CommunityComment, comment_id)
    if not post or post.status != 1 or not comment or comment.post_id != post_id or comment.status != 1:
        raise HTTPException(status_code=404, detail="评论不存在")
    db.add(Report(reporter_id=user.id, target_type="comment", target_id=comment_id,
                  target_owner_id=comment.user_id, reason=req.reason))
    db.commit()
    return ok({"reported": True, "comment_id": comment_id})


@router.delete("/posts/{post_id}", summary="删除帖子（本人 / 平台）")
def delete_post(post_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.get(CommunityPost, post_id)
    if not post or post.status != 1:
        raise HTTPException(status_code=404, detail="帖子不存在")
    is_platform = "platform" in {r.code for r in user.roles}
    if post.user_id != user.id and not is_platform:
        raise HTTPException(status_code=403, detail="无权删除该帖子")
    post.status = 0
    db.commit()
    invalidate("community:")
    return ok({"deleted": True, "post_id": post_id})


@router.post("/posts/{post_id}/comments", summary="发表评论")
def add_comment(post_id: int, req: CommentCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.get(CommunityPost, post_id)
    if not post or post.status != 1:
        raise HTTPException(status_code=404, detail="帖子不存在")
    c = CommunityComment(post_id=post_id, user_id=user.id, content=req.content, parent_id=req.parent_id)
    db.add(c)
    post.comment_count += 1
    db.commit()
    invalidate("community:")
    db.refresh(c)
    return ok({"comment_id": c.id, "comment_count": post.comment_count})