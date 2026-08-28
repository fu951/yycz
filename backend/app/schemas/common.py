"""通用 Pydantic 模型：统一响应结构、分页。"""
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """统一响应结构 {code, message, data}。"""
    code: int = 0          # 0 成功，非 0 业务错误码
    message: str = "ok"
    data: T | None = None


class PageParams(BaseModel):
    page: int = 1
    page_size: int = 10


class PageResult(BaseModel, Generic[T]):
    total: int
    items: list[T]
    page: int
    page_size: int


def ok(data=None, message: str = "ok") -> ApiResponse:
    return ApiResponse(code=0, message=message, data=data)


def fail(code: int, message: str) -> ApiResponse:
    return ApiResponse(code=code, message=message, data=None)
