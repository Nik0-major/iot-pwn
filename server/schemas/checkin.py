from datetime import date, datetime

from pydantic import BaseModel


class CheckInCreate(BaseModel):
    activity: str = "study"  # study / practice / tool_exploration / review
    point_id: int | None = None
    task_id: int | None = None
    notes: str = ""


class CheckInOut(BaseModel):
    id: int
    date: date
    activity: str
    point_id: int | None
    task_id: int | None
    notes: str
    created_at: datetime

    model_config = {"from_attributes": True}


class StreakOut(BaseModel):
    current_streak: int
    longest_streak: int
    total_checkins: int


class DailyTaskOut(BaseModel):
    id: int
    date: date
    point_id: int | None
    task_id: int | None
    task_type: str
    title: str
    description: str
    completed: bool

    model_config = {"from_attributes": True}
