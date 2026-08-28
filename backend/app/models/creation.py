"""共创域 ORM 模型：创意、支持记录、评论。"""
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, SmallInteger, String, Text, UniqueConstraint, func
from app.core.compat import FlexibleJSON as JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Creation(Base):
    __tablename__ = "creations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    scenic_area_id: Mapped[int | None] = mapped_column(ForeignKey("scenic_areas.id"))
    title: Mapped[str] = mapped_column(String(128))
    content: Mapped[str] = mapped_column(Text)
    exp_type: Mapped[str | None] = mapped_column(String(32))
    with_whom: Mapped[str | None] = mapped_column(String(32))
    price_min: Mapped[float | None] = mapped_column(Numeric(12, 2))
    price_max: Mapped[float | None] = mapped_column(Numeric(12, 2))
    duration_min: Mapped[int | None] = mapped_column(Integer)
    expect_date: Mapped[date | None] = mapped_column(Date)
    reference_urls: Mapped[list] = mapped_column(JSONB, default=list)
    internal_test_willing: Mapped[bool] = mapped_column(Boolean, default=False)
    refundable_deposit_willing: Mapped[bool] = mapped_column(Boolean, default=False)
    be_representative_willing: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_summary: Mapped[str | None] = mapped_column(Text)
    is_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(32), default="idea")
    support_count: Mapped[int] = mapped_column(Integer, default=0)
    intention_count: Mapped[int] = mapped_column(Integer, default=0)
    deposit_count: Mapped[int] = mapped_column(Integer, default=0)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    reject_reason: Mapped[str | None] = mapped_column(String(512))
    claimed_scenic_id: Mapped[int | None] = mapped_column(ForeignKey("scenic_areas.id"))
    audit_status: Mapped[int] = mapped_column(SmallInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class CreationSupport(Base):
    __tablename__ = "creation_supports"
    __table_args__ = (UniqueConstraint("creation_id", "user_id", "sup_type"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    creation_id: Mapped[int] = mapped_column(ForeignKey("creations.id", ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    sup_type: Mapped[int] = mapped_column(SmallInteger, default=1)  # 1支持 2收藏 3意向预约 4意向金 5内测
    amount: Mapped[float | None] = mapped_column(Numeric(12, 2))
    status: Mapped[int] = mapped_column(SmallInteger, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CreationComment(Base):
    __tablename__ = "creation_comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    creation_id: Mapped[int] = mapped_column(ForeignKey("creations.id", ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("creation_comments.id"))
    content: Mapped[str] = mapped_column(Text)
    audit_status: Mapped[int] = mapped_column(SmallInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
