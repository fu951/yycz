# -*- coding: utf-8 -*-
"""进程内短 TTL 缓存：用于用户无关、变更低频、重复访问大的热读接口。

背景：后端数据库为远端 PostgreSQL，单次往返约 55~70ms；页面常含多个串行查询，
导致接口数百毫秒级。对热读接口施加短 TTL 缓存，可让重复导航「秒出」。

另含「认证用户缓存」：避免每次请求都经远端库加载当前用户（约 3~4 次往返、250ms+），
通过极短 TTL 消除这层固定开销，并在资料/实名/封禁变更时显式失效。
"""
import time
from functools import wraps

_MAX_CACHE_SIZE = 1024  # 缓存条目上限，防止内存无限增长

_cache: dict[str, tuple[float, object]] = {}

# ---- 认证用户缓存（按 user_id，角色已加载的 ORM 对象） ----
_AUTH_TTL = 20  # 秒
_auth: dict[int, tuple[float, object]] = {}


def ttl_cache(seconds: int, key_fn):
    """对无副作用函数做 TTL 缓存。key_fn(args...) 返回稳定字符串键（应排除 db 会话）。"""
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = key_fn(*args, **kwargs)
            now = time.monotonic()
            hit = _cache.get(key)
            if hit is not None and now - hit[0] < seconds:
                return hit[1]
            result = fn(*args, **kwargs)
            _cache[key] = (now, result)
            # 超出上限时淘汰最旧的 1/4 条目
            if len(_cache) > _MAX_CACHE_SIZE:
                sorted_keys = sorted(_cache, key=lambda k: _cache[k][0])
                for k in sorted_keys[: _MAX_CACHE_SIZE // 4]:
                    del _cache[k]
            return result
        return wrapper
    return deco


def invalidate(prefix: str | None = None):
    """失效响应缓存。prefix=None 清空全部；传前缀仅清匹配项。"""
    global _cache
    if not prefix:
        _cache.clear()
        return
    _cache = {k: v for k, v in _cache.items() if not k.startswith(prefix)}


def cache_user(user_id: int, user) -> None:
    _auth[user_id] = (time.monotonic(), user)


def cached_user(user_id: int):
    hit = _auth.get(user_id)
    if hit and time.monotonic() - hit[0] < _AUTH_TTL:
        return hit[1]
    return None


def invalidate_user(user_id: int) -> None:
    _auth.pop(user_id, None)
