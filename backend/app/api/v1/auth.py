"""认证 API：发送验证码、注册、登录（验证码/密码）、刷新、当前用户。"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.cache import invalidate_user
from app.core.config import settings
from app.core.database import get_db
from app.core.idcard import mask_id_card
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models import Role, User
from app.schemas.auth import LoginReq, PasswordLoginReq, RegisterReq, SendCodeReq, TokenOut, UpdateProfileReq, UserOut
from app.schemas.common import ok

router = APIRouter(prefix="/auth", tags=["认证"])

# 速率限制器
_limiter = Limiter(key_func=get_remote_address)

# 开发环境固定验证码；生产环境必须接入短信服务
DEV_CODE = "123456"


def _verify_code(phone: str, code: str) -> bool:
    """验证码校验：开发环境固定码，生产环境需接入短信服务。"""
    if settings.DEBUG:
        return code == DEV_CODE
    # TODO: 生产环境接入短信验证码校验（Redis 存储 + 过期）
    return False


@router.post("/send-code", summary="发送短信验证码")
@_limiter.limit("3/minute" if not settings.DEBUG else "1000/minute")
def send_code(req: SendCodeReq, request: Request):
    if settings.DEBUG:
        return ok(message=f"验证码已发送（开发环境固定 {DEV_CODE}）")
    # TODO: 接入短信服务发送验证码
    return ok(message="验证码已发送")


@router.post("/register", summary="验证码注册")
@_limiter.limit("5/minute" if not settings.DEBUG else "1000/minute")
def register(req: RegisterReq, request: Request, db: Session = Depends(get_db)):
    if not _verify_code(req.phone, req.code):
        raise HTTPException(status_code=400, detail="验证码错误")
    if db.scalar(select(User).where(User.phone == req.phone)):
        raise HTTPException(status_code=400, detail="该手机号已注册")

    user = User(
        phone=req.phone,
        nickname=req.nickname or "游客",
        password_hash=hash_password(req.password) if req.password else None,
    )
    tourist_role = db.scalar(select(Role).where(Role.code == "tourist"))
    if tourist_role:
        user.roles.append(tourist_role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok({"user_id": user.id, "message": "注册成功"})


@router.post("/login", summary="验证码登录")
@_limiter.limit("10/minute" if not settings.DEBUG else "1000/minute")
def login(req: LoginReq, request: Request, db: Session = Depends(get_db)):
    if not _verify_code(req.phone, req.code):
        raise HTTPException(status_code=400, detail="验证码错误")
    return _issue_tokens(db, req.phone)


@router.post("/login/password", summary="密码登录")
def login_password(req: PasswordLoginReq, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.phone == req.phone))
    if not user or not user.password_hash or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=400, detail="手机号或密码错误")
    return _issue_tokens(db, req.phone)


@router.post("/refresh", summary="刷新令牌")
def refresh(refresh_token: str, db: Session = Depends(get_db)):
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="令牌类型错误")
        user = db.get(User, int(payload["sub"]))
        if not user or user.status != 1:
            raise HTTPException(status_code=401, detail="用户不存在或已禁用")
    except Exception:
        raise HTTPException(status_code=401, detail="刷新令牌无效")
    return _tokens(user)


@router.get("/me", summary="当前用户信息")
def me(user: User = Depends(get_current_user)):
    return ok(_user_out(user))


@router.put("/me", summary="更新个人资料")
def update_me(req: UpdateProfileReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if req.nickname is not None:
        user.nickname = req.nickname
    if req.avatar_url is not None:
        user.avatar_url = req.avatar_url
    db.add(user)
    db.commit()
    db.refresh(user)
    invalidate_user(user.id)
    return ok(_user_out(user))


def _user_out(user: User) -> dict:
    """序列化用户：roles 为 ORM 关联对象，需映射为角色 code 列表。"""
    return {
        "id": user.id,
        "phone": user.phone,
        "nickname": user.nickname,
        "avatar_url": user.avatar_url,
        "real_name_verified": user.real_name_verified,
        "real_name": user.real_name,
        "id_card_no_masked": mask_id_card(user.id_card_no),
        "status": user.status,
        "roles": [r.code for r in user.roles],
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def _issue_tokens(db: Session, phone: str):
    user = db.scalar(select(User).where(User.phone == phone))
    if not user:
        raise HTTPException(status_code=400, detail="该手机号未注册")
    if user.status != 1:
        raise HTTPException(status_code=403, detail="账号已禁用")
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    return _tokens(user)


def _tokens(user: User):
    role_codes = [r.code for r in user.roles]
    return ok(TokenOut(
        access_token=create_access_token(user.id, role_codes),
        refresh_token=create_refresh_token(user.id, role_codes),
    ).model_dump())
