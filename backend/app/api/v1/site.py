"""站点内容配置 API：游客端读取（公开），图片等均由系统后台配置。"""
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.cache import ttl_cache
from app.core.database import get_db
from app.schemas.common import ok

router = APIRouter(prefix="/site", tags=["站点配置"])


@router.get("/config/{key}", summary="读取站点配置（公开）")
@ttl_cache(30, lambda key, db: f"site:{key}")
def get_config(key: str, db: Session = Depends(get_db)):
    from sqlalchemy import text as sa_text

    try:
        row = db.execute(sa_text("SELECT value FROM site_configs WHERE key=:k"), {"k": key}).first()
    except Exception:
        db.rollback()
        db.execute(sa_text("CREATE TABLE IF NOT EXISTS site_configs (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT DEFAULT (datetime('now')))"))
        db.commit()
        row = None
    if not row:
        raise HTTPException(status_code=404, detail="配置不存在")
    # 系统后台以 JSON 字符串存储，读取时反序列化为对象供前端直接消费
    raw = row[0]
    try:
        return ok(json.loads(raw))
    except (TypeError, json.JSONDecodeError):
        return ok(raw)
