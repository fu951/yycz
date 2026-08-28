"""举报与屏蔽 ORM 模型：内容举报（社区/社交）+ 拉黑用户。"""
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, SmallInteger, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    reporter_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    target_type: Mapped[str] = mapped_column(String(32))   # post / comment / message / user
    target_id: Mapped[int] = mapped_column(BigInteger)
    target_owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))  # 被举报内容/用户的所有者
    reason: Mapped[str] = mapped_column(String(500))
    status: Mapped[int] = mapped_column(SmallInteger, default=0)  # 0待处理 1已处理 2已驳回
    handled_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class BlockedUser(Base):
    __tablename__ = "blocked_users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    blocker_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    blocked_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
