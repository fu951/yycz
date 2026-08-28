"""FastAPI 依赖：认证、RBAC、当前用户。"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.cache import cache_user, cached_user
from app.core.database import get_db
from app.core.security import decode_token
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="登录已过期，请重新登录",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_exc
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise credentials_exc
        user_id = int(payload.get("sub"))
    except (JWTError, ValueError, TypeError):
        raise credentials_exc

    # 认证缓存命中则免远端库加载（消除 ~250ms/请求 的固定开销）
    cached = cached_user(user_id)
    if cached is not None:
        if cached.status != 1:
            raise credentials_exc
        return cached

    user = db.get(User, user_id)
    if user is None or user.status != 1:
        raise credentials_exc

    # 预热并缓存（确保 roles 已加载，避免缓存对象脱落后懒加载报错）
    _ = [r.code for r in user.roles]
    cache_user(user_id, user)
    return user


def get_optional_user(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User | None:
    """可选认证：未登录返回 None 而非 401（用于社区列表等公开接口）。"""
    if not token:
        return None
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            return None
        user_id = int(payload.get("sub"))
    except (JWTError, ValueError, TypeError):
        return None
    cached = cached_user(user_id)
    if cached is not None:
        if cached.status != 1:
            return None
        return cached
    user = db.get(User, user_id)
    if user is None or user.status != 1:
        return None
    _ = [r.code for r in user.roles]
    cache_user(user_id, user)
    return user


def get_roles(user: User) -> set[str]:
    return {r.code for r in user.roles}


def require_roles(*roles: str):
    """角色守卫：要求当前用户拥有指定角色之一。"""
    def checker(user: User = Depends(get_current_user)) -> User:
        if not (get_roles(user) & set(roles)):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权限执行该操作")
        return user
    return checker
