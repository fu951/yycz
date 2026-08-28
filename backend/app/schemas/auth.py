"""认证与用户 Pydantic 模型。"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SendCodeReq(BaseModel):
    phone: str = Field(pattern=r"^1\d{10}$", description="手机号")


class LoginReq(BaseModel):
    phone: str = Field(pattern=r"^1\d{10}$")
    code: str = Field(min_length=4, max_length=6, description="短信验证码")


class PasswordLoginReq(BaseModel):
    phone: str = Field(pattern=r"^1\d{10}$")
    password: str = Field(min_length=6, max_length=64)


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RegisterReq(BaseModel):
    phone: str = Field(pattern=r"^1\d{10}$")
    code: str = Field(min_length=4, max_length=6)
    nickname: str | None = Field(default=None, max_length=64)
    password: str | None = Field(default=None, min_length=6, max_length=64)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    phone: str
    nickname: str | None = None
    avatar_url: str | None = None
    real_name_verified: bool = False
    status: int = 1
    roles: list[str] = []
    created_at: datetime | None = None


class UpdateProfileReq(BaseModel):
    nickname: str | None = Field(default=None, max_length=64)
    avatar_url: str | None = None
