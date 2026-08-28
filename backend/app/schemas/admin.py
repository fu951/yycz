"""管理/认证/权益/通知 Pydantic 模型。"""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


# ---------- 实名认证 ----------
class RealNameSubmit(BaseModel):
    real_name: str = Field(min_length=1, max_length=64)
    id_card_no: str = Field(min_length=1, max_length=32)


# ---------- 机构认证（创作者/运营方） ----------
class OrgAuthSubmit(BaseModel):
    org_type: str = Field(pattern="^(creator|operator)$")
    org_name: str = Field(min_length=1, max_length=128)
    materials: dict = Field(default_factory=dict, description="资质材料（营业执照/履历等）")


class OrgAuthOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    org_type: str
    org_name: str | None = None
    review_status: int = 0
    review_comment: str | None = None
    created_at: datetime | None = None


# ---------- 权益 ----------
class BenefitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    benefit_type: str
    title: str
    amount: float = 0
    status: int = 1
    valid_until: date | None = None
    issued_at: datetime | None = None


# ---------- 通知 ----------
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    notif_type: str
    title: str
    content: str | None = None
    link: str | None = None
    is_read: bool = False
    created_at: datetime | None = None


# ---------- 审核 ----------
class AuditItemOut(BaseModel):
    """通用审核条目（景区认证/内容/方案/评论/机构认证）。"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    target_type: str
    target_id: int
    summary: str | None = None
    submitter_name: str | None = None
    submitter_phone: str | None = None
    created_at: datetime | None = None


class AuditDecideReq(BaseModel):
    target_type: str = Field(description="scenic_auth / org_auth / creation / plan / review")
    target_id: int
    result: int = Field(ge=1, le=2, description="1通过 2驳回")
    comment: str | None = None


# ---------- 管理 ----------
class UserManageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    phone: str
    nickname: str | None = None
    status: int
    real_name_verified: bool = False
    created_at: datetime | None = None


class UserStatusReq(BaseModel):
    status: int = Field(ge=0, le=1, description="0禁用 1正常")


class UserCreateReq(BaseModel):
    phone: str = Field(min_length=1, max_length=20)
    nickname: str | None = None
    role_codes: list[str] = Field(default=["tourist"], description="角色 code 列表")
    real_name: str | None = None
    id_card_no: str | None = None


class RefundHandleReq(BaseModel):
    result: int = Field(ge=1, le=2, description="1同意退款 2驳回")
    reason: str | None = None


class ProjectCreateReq(BaseModel):
    title: str = Field(min_length=1, max_length=128)
    description: str | None = None
    scenic_area_id: int | None = None
    creation_id: int | None = None
    target_users: str | None = None
    price: float | None = None


class ContractCreateReq(BaseModel):
    project_id: int
    contract_type: str = Field(min_length=1, max_length=32)
    parties: list[dict] = Field(default_factory=list, description="合同主体（角色+名称）")
    content: str | None = None
    expire_at: str | None = None


# ---------- 统计 ----------
class StatsOut(BaseModel):
    user_total: int
    user_new_7d: int
    creation_total: int
    project_total: int
    project_operating: int
    order_total: int
    order_paid_amount: float
    refund_total: float
    gross_profit_total: float
