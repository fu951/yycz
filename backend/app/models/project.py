"""项目域 ORM 模型：项目、阶段流转、方案、场次。"""
from datetime import date, datetime, time

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, SmallInteger, String, Text, Time, func
from app.core.compat import FlexibleJSON as JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    creation_id: Mapped[int | None] = mapped_column(ForeignKey("creations.id"))
    title: Mapped[str] = mapped_column(String(128))
    description: Mapped[str | None] = mapped_column(Text)
    scenic_area_id: Mapped[int | None] = mapped_column(ForeignKey("scenic_areas.id"))
    creator_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    operator_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    target_users: Mapped[str | None] = mapped_column(String(255))
    price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    expected_launch: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(32), default="design")
    admission_checklist: Mapped[dict] = mapped_column(JSONB, default=dict)
    admission_passed: Mapped[bool] = mapped_column(Boolean, default=False)
    test_plan: Mapped[str | None] = mapped_column(Text)
    revenue_share_principle: Mapped[str | None] = mapped_column(Text)
    risk_refund_desc: Mapped[str | None] = mapped_column(Text)
    update_log: Mapped[str | None] = mapped_column(Text)
    audit_status: Mapped[int] = mapped_column(SmallInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ProjectStage(Base):
    __tablename__ = "project_stages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    from_status: Mapped[str | None] = mapped_column(String(32))
    to_status: Mapped[str] = mapped_column(String(32))
    operator_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    comment: Mapped[str | None] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ProjectPlan(Base):
    __tablename__ = "project_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    creator_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(128))
    experience_flow: Mapped[str | None] = mapped_column(Text)
    script: Mapped[str | None] = mapped_column(Text)
    team_resume: Mapped[str | None] = mapped_column(Text)
    dev_cycle: Mapped[str | None] = mapped_column(String(64))
    cost_budget: Mapped[str | None] = mapped_column(Text)
    revenue_suggestion: Mapped[str | None] = mapped_column(Text)
    ip_declaration: Mapped[str | None] = mapped_column(Text)
    risk_desc: Mapped[str | None] = mapped_column(Text)
    review_status: Mapped[int] = mapped_column(SmallInteger, default=0)
    review_comment: Mapped[str | None] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ProjectSession(Base):
    __tablename__ = "project_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    session_date: Mapped[date] = mapped_column(Date)
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)
    capacity: Mapped[int] = mapped_column(Integer, default=0)
    remaining: Mapped[int] = mapped_column(Integer, default=0)
    price: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
