from datetime import date, datetime

from pydantic import BaseModel


class ResourceItem(BaseModel):
    type: str = ""
    title: str = ""
    url: str = ""
    chapter: str = ""


class KnowledgePointOut(BaseModel):
    id: int
    title: str
    principle: str
    resources: list = []
    tools: list = []
    difficulty: int
    estimated_hours: int
    status: str = "not_started"

    model_config = {"from_attributes": True}


class StageOut(BaseModel):
    id: int
    name: str
    level: str
    order_index: int
    description: str
    knowledge_points: list[KnowledgePointOut] = []

    model_config = {"from_attributes": True}


class LearningPathOut(BaseModel):
    id: int
    name: str
    domain: str
    description: str
    icon: str
    stages: list[StageOut] = []
    completion_percent: float = 0.0

    model_config = {"from_attributes": True}


class LearningPathSummary(BaseModel):
    id: int
    name: str
    domain: str
    description: str
    icon: str
    total_points: int = 0
    completed_points: int = 0
    completion_percent: float = 0.0

    model_config = {"from_attributes": True}


class ProgressUpdate(BaseModel):
    status: str  # not_started / in_progress / completed
    notes: str = ""


class ProgressOut(BaseModel):
    id: int
    point_id: int
    status: str
    completed_at: datetime | None = None
    notes: str = ""

    model_config = {"from_attributes": True}
