"""景区域 ORM 模型。"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, SmallInteger, String, Text, func
from app.core.compat import FlexibleJSON as JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ScenicArea(Base):
    __tablename__ = "scenic_areas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    admin_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String(128))
    province: Mapped[str | None] = mapped_column(String(32))
    city: Mapped[str | None] = mapped_column(String(32))
    district: Mapped[str | None] = mapped_column(String(32))
    address: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    cover_url: Mapped[str | None] = mapped_column(String(512))
    business_hours: Mapped[str | None] = mapped_column(String(128))
    ticket_info: Mapped[str | None] = mapped_column(Text)
    map_url: Mapped[str | None] = mapped_column(String(512))
    lng: Mapped[float | None] = mapped_column(Numeric(10, 6))
    lat: Mapped[float | None] = mapped_column(Numeric(10, 6))
    cert_status: Mapped[int] = mapped_column(SmallInteger, default=0)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ScenicAuthMaterial(Base):
    __tablename__ = "scenic_auth_materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scenic_area_id: Mapped[int] = mapped_column(ForeignKey("scenic_areas.id", ondelete="CASCADE"))
    business_license_url: Mapped[str | None] = mapped_column(String(512))
    qualification_url: Mapped[str | None] = mapped_column(String(512))
    authorization_file_url: Mapped[str | None] = mapped_column(String(512))
    bank_account: Mapped[str | None] = mapped_column(String(128))
    contract_subject: Mapped[str | None] = mapped_column(String(128))
    agent_name: Mapped[str | None] = mapped_column(String(64))
    review_status: Mapped[int] = mapped_column(SmallInteger, default=0)
    reviewer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    review_comment: Mapped[str | None] = mapped_column(String(512))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ScenicResource(Base):
    __tablename__ = "scenic_resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scenic_area_id: Mapped[int] = mapped_column(ForeignKey("scenic_areas.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128))
    res_type: Mapped[str] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)
    rights_owner: Mapped[str | None] = mapped_column(String(128))
    usage_scope: Mapped[str | None] = mapped_column(Text)
    open_start: Mapped[date | None] = mapped_column(Date)
    open_end: Mapped[date | None] = mapped_column(Date)
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    capacity: Mapped[int | None] = mapped_column(Integer)
    restrictions: Mapped[str | None] = mapped_column(String(512))
    safety_requirements: Mapped[str | None] = mapped_column(String(512))
    images: Mapped[list] = mapped_column(JSONB, default=list)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
