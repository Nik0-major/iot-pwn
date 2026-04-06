from datetime import datetime

from sqlalchemy import JSON, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from server.database import Base


class LearningPath(Base):
    __tablename__ = "learning_paths"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    domain: Mapped[str] = mapped_column(String(50), nullable=False)  # iot / pwn
    description: Mapped[str] = mapped_column(Text, default="")
    icon: Mapped[str] = mapped_column(String(10), default="")
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    stages: Mapped[list["Stage"]] = relationship(back_populates="path", cascade="all, delete-orphan", order_by="Stage.order_index")


class Stage(Base):
    __tablename__ = "stages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    path_id: Mapped[int] = mapped_column(ForeignKey("learning_paths.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    level: Mapped[str] = mapped_column(String(20), nullable=False)  # beginner / intermediate / advanced
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    description: Mapped[str] = mapped_column(Text, default="")

    path: Mapped["LearningPath"] = relationship(back_populates="stages")
    knowledge_points: Mapped[list["KnowledgePoint"]] = relationship(
        back_populates="stage", cascade="all, delete-orphan", order_by="KnowledgePoint.id"
    )


class KnowledgePoint(Base):
    __tablename__ = "knowledge_points"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    stage_id: Mapped[int] = mapped_column(ForeignKey("stages.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    principle: Mapped[str] = mapped_column(Text, default="")
    resources: Mapped[dict | list] = mapped_column(JSON, default=list)
    tools: Mapped[list] = mapped_column(JSON, default=list)
    difficulty: Mapped[int] = mapped_column(Integer, default=1)  # 1-5
    estimated_hours: Mapped[int] = mapped_column(Integer, default=2)

    stage: Mapped["Stage"] = relationship(back_populates="knowledge_points")
