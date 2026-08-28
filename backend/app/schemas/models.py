"""景区、共创、项目、交易 Pydantic 模型。"""
from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator


# ---------- 景区 ----------
class ScenicAreaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    province: str | None = None
    city: str | None = None
    district: str | None = None
    address: str | None = None
    description: str | None = None
    cover_url: str | None = None
    business_hours: str | None = None
    ticket_info: str | None = None
    lng: float | None = None
    lat: float | None = None
    cert_status: int = 0
    status: int = 1


class ScenicAreaCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    province: str | None = None
    city: str | None = None
    district: str | None = None
    address: str | None = None
    description: str | None = None
    cover_url: str | None = None
    business_hours: str | None = None
    ticket_info: str | None = None
    lng: float | None = None
    lat: float | None = None


class ScenicAuthSubmit(BaseModel):
    scenic_area_id: int
    business_license_url: str | None = None
    qualification_url: str | None = None
    authorization_file_url: str | None = None
    bank_account: str | None = None
    contract_subject: str | None = None
    agent_name: str | None = None


class ScenicResourceCreate(BaseModel):
    scenic_area_id: int
    name: str
    res_type: str
    description: str | None = None
    rights_owner: str | None = None
    usage_scope: str | None = None
    open_start: date | None = None
    open_end: date | None = None
    price: float | None = None
    capacity: int | None = None
    restrictions: str | None = None
    safety_requirements: str | None = None
    images: list[str] = Field(default_factory=list)


class ScenicResourceUpdate(BaseModel):
    """景区资源部分更新；未提供的字段保持原值。"""

    name: str | None = None
    res_type: str | None = None
    description: str | None = None
    rights_owner: str | None = None
    usage_scope: str | None = None
    open_start: date | None = None
    open_end: date | None = None
    price: float | None = None
    capacity: int | None = None
    restrictions: str | None = None
    safety_requirements: str | None = None
    images: list[str] | None = None


class ScenicResourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scenic_area_id: int
    name: str
    res_type: str
    description: str | None = None
    rights_owner: str | None = None
    usage_scope: str | None = None
    price: float | None = None
    capacity: int | None = None
    images: list[str] = Field(default_factory=list)
    status: int = 1

    @field_validator("images", mode="before")
    @classmethod
    def _default_images(cls, value):
        return value or []


# ---------- 共创 ----------
class CreationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=128)
    content: str = Field(min_length=1)
    scenic_area_id: int | None = None
    exp_type: str | None = None
    with_whom: str | None = None
    price_min: float | None = None
    price_max: float | None = None
    duration_min: int | None = None
    expect_date: date | None = None
    reference_urls: list[str] = []
    internal_test_willing: bool = False
    refundable_deposit_willing: bool = False
    be_representative_willing: bool = False


class CreationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    scenic_area_id: int | None = None
    title: str
    content: str
    exp_type: str | None = None
    with_whom: str | None = None
    price_min: float | None = None
    price_max: float | None = None
    duration_min: int | None = None
    expect_date: date | None = None
    internal_test_willing: bool = False
    refundable_deposit_willing: bool = False
    be_representative_willing: bool = False
    status: str = "idea"
    support_count: int = 0
    intention_count: int = 0
    view_count: int = 0
    is_confirmed: bool = False
    reject_reason: str | None = None
    audit_status: int = 0
    created_at: datetime | None = None


class SupportCreate(BaseModel):
    sup_type: int = Field(ge=1, le=5, description="1支持 2收藏 3意向预约 4可退款意向金 5内测报名")
    amount: float | None = Field(default=None, gt=0)


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)
    parent_id: int | None = None


# ---------- 项目 ----------
class ProjectPlanCreate(BaseModel):
    project_id: int
    title: str
    experience_flow: str | None = None
    script: str | None = None
    team_resume: str | None = None
    dev_cycle: str | None = None
    cost_budget: str | None = None
    revenue_suggestion: str | None = None
    ip_declaration: str | None = None
    risk_desc: str | None = None


class ProjectPlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    creator_id: int
    title: str
    experience_flow: str | None = None
    dev_cycle: str | None = None
    cost_budget: str | None = None
    revenue_suggestion: str | None = None
    review_status: int = 0
    created_at: datetime | None = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    creation_id: int | None = None
    title: str
    description: str | None = None
    scenic_area_id: int | None = None
    creator_id: int | None = None
    operator_id: int | None = None
    target_users: str | None = None
    price: float | None = None
    expected_launch: date | None = None
    status: str = "design"
    admission_passed: bool = False
    test_plan: str | None = None
    revenue_share_principle: str | None = None
    risk_refund_desc: str | None = None
    update_log: str | None = None
    created_at: datetime | None = None


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    session_date: date
    start_time: time | None = None
    end_time: time | None = None
    capacity: int = 0
    remaining: int = 0
    price: float = 0
    status: int = 1

    @field_serializer("start_time", "end_time")
    def _ser_time(self, v: time | None) -> str | None:
        return v.strftime("%H:%M") if v else None


# ---------- 交易 ----------
class OrderCreate(BaseModel):
    project_id: int
    session_id: int
    quantity: int = Field(ge=1, le=20)
    holder_names: list[str] = Field(default_factory=list, description="实名信息")


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_no: str
    project_id: int | None = None
    session_id: int | None = None
    quantity: int = 1
    amount: float = 0
    payable_amount: float = 0
    status: int = 0
    pay_method: str | None = None
    paid_at: datetime | None = None
    created_at: datetime | None = None


class ReviewCreate(BaseModel):
    order_id: int
    fun_score: int = Field(ge=1, le=5)
    service_score: int = Field(ge=1, le=5)
    actor_score: int | None = Field(default=None, ge=1, le=5)
    price_score: int = Field(ge=1, le=5)
    safety_score: int = Field(ge=1, le=5)
    recommend: bool = True
    improvement: str | None = Field(default=None, max_length=512)
