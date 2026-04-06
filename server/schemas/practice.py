from datetime import datetime

from pydantic import BaseModel


class PracticeTaskOut(BaseModel):
    id: int
    title: str
    description: str
    category: str
    difficulty: int
    hints: list = []
    binary_path: str | None = None
    point_id: int | None = None
    solved: bool = False
    attempt_count: int = 0

    model_config = {"from_attributes": True}


class AttemptCreate(BaseModel):
    pass


class AttemptComplete(BaseModel):
    solved: bool = False
    techniques: list[str] = []
    notes: str = ""


class AttemptOut(BaseModel):
    id: int
    task_id: int
    started_at: datetime
    completed_at: datetime | None = None
    solved: bool
    solve_time_sec: int | None = None
    techniques: list = []
    notes: str = ""

    model_config = {"from_attributes": True}
