"""游愿后端应用入口。"""
import uuid
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.deps import get_current_user
from app.models import User

# ---- Windows 下 uvicorn/asyncio 偶发崩溃修复 ----
# 客户端异常断开时 _ProactorBasePipeTransport._call_connection_lost 会抛
# ConnectionResetError(WinError 10054)，未捕获将导致整个事件循环退出、服务终止。
# 此处打安全补丁：吞掉此类回调异常，不影响正常请求处理。
try:
    import asyncio  # noqa: F401
    from asyncio.proactor_events import _ProactorBasePipeTransport as _PBT

    _orig_call_connection_lost = _PBT._call_connection_lost

    def _safe_call_connection_lost(self, exc):
        try:
            _orig_call_connection_lost(self, exc)
        except (ConnectionResetError, OSError):
            pass

    _PBT._call_connection_lost = _safe_call_connection_lost
except Exception:  # 非 Windows 或版本差异时静默跳过
    pass

from app.api.v1.router import api_router
from app.core.config import settings
from app.schemas.common import fail, ok

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="智慧文旅共识平台后端 API（H5 首版）",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
)

# 速率限制（全局）
try:
    from slowapi import Limiter
    from slowapi.errors import RateLimitExceeded
    from slowapi.util import get_remote_address
    from slowapi.middleware import SlowAPIMiddleware

    _limiter = Limiter(key_func=get_remote_address)
    app.state.limiter = _limiter
    app.add_middleware(SlowAPIMiddleware)

    @app.exception_handler(RateLimitExceeded)
    async def rate_limit_handler(_: Request, exc: RateLimitExceeded):
        return JSONResponse(status_code=429, content=fail(code=429, message="请求过于频繁，请稍后再试").model_dump())
except ImportError:
    pass  # slowapi 未安装时跳过

# CORS：生产环境限制为具体域名，开发环境放开
_CORS_ORIGINS = (
    ["http://localhost:5173", "http://127.0.0.1:5173"]
    if settings.DEBUG
    else ["https://your-domain.com"]  # TODO: 替换为实际域名
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
)

# 本地文件上传目录（图片/资质材料等），静态托管于 /uploads
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

_ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".pdf", ".doc", ".docx"}
_MAX_SIZE = 8 * 1024 * 1024  # 8MB

# 文件魔数（magic bytes）校验：扩展名 -> 前 N 字节签名
_MAGIC_BYTES = {
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
    ".png": b"\x89PNG",
    ".gif": b"GIF8",
    ".webp": b"RIFF",
    ".pdf": b"%PDF",
}


def _check_magic(data: bytes, ext: str) -> bool:
    """校验文件头魔数是否与扩展名匹配。"""
    expected = _MAGIC_BYTES.get(ext)
    if expected is None:
        # .doc/.docx 等无法用简单魔数判断，放行
        return True
    return data[:len(expected)] == expected


@app.post(f"{settings.API_V1_PREFIX}/upload", summary="本地上传文件（图片/资质材料）")
async def upload_file(file: UploadFile = File(...), user: User = Depends(get_current_user)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in _ALLOWED_EXT:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型 {ext or '未知'}，支持：{', '.join(sorted(_ALLOWED_EXT))}")
    # 流式读取，限制内存占用
    chunks = []
    total = 0
    while chunk := await file.read(64 * 1024):
        total += len(chunk)
        if total > _MAX_SIZE:
            raise HTTPException(status_code=400, detail="文件不能超过 8MB")
        chunks.append(chunk)
    data = b"".join(chunks)
    # 魔数校验
    if ext in _MAGIC_BYTES and not _check_magic(data, ext):
        raise HTTPException(status_code=400, detail="文件内容与扩展名不匹配")
    name = f"{uuid.uuid4().hex[:16]}{ext}"
    (UPLOAD_DIR / name).write_bytes(data)
    return ok({"url": f"/uploads/{name}", "name": file.filename, "size": len(data), "mime": file.content_type})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    msg = f"{first.get('loc', '')[-1]}: {first.get('msg', '参数错误')}"
    return JSONResponse(status_code=422, content=fail(code=422, message=msg).model_dump())


@app.exception_handler(Exception)
async def global_exception_handler(_: Request, exc: Exception):
    """全局异常兜底：捕获未处理的 500 错误，返回统一格式。"""
    import logging
    logger = logging.getLogger(__name__)
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content=fail(code=500, message="服务器内部错误" if not settings.DEBUG else str(exc)).model_dump(),
    )


@app.get("/health", summary="健康检查")
def health():
    return {"status": "ok", "app": settings.APP_NAME}


app.include_router(api_router, prefix=settings.API_V1_PREFIX)
