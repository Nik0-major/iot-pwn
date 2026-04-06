from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from server.database import Base


class PracticeTask(Base):
    __tablename__ = "practice_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # pwn / reverse / firmware / iot_protocol
    difficulty: Mapped[int] = mapped_column(Integer, default=1)  # 1-5
    hints: Mapped[list] = mapped_column(JSON, default=list)
    flag_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    binary_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    point_id: Mapped[int | None] = mapped_column(ForeignKey("knowledge_points.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    attempts: Mapped[list["PracticeAttempt"]] = relationship(back_populates="task", cascade="all, delete-orphan")


class PracticeAttempt(Base):
    __tablename__ = "practice_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("practice_tasks.id"), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    solved: Mapped[bool] = mapped_column(Boolean, default=False)
    solve_time_sec: Mapped[int | None] = mapped_column(Integer, nullable=True)
    techniques: Mapped[list] = mapped_column(JSON, default=list)
    notes: Mapped[str] = mapped_column(Text, default="")

    task: Mapped["PracticeTask"] = relationship(back_populates="attempts")
