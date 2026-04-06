from datetime import datetime

from pydantic import BaseModel


class BadgeOut(BaseModel):
    id: int
    name: str
    description: str
    icon: str
    category: str
    earned: bool = False
    earned_at: datetime | None = None

    model_config = {"from_attributes": True}


class StatsOverview(BaseModel):
    current_streak: int = 0
    longest_streak: int = 0
    total_checkins: int = 0
    total_points: int = 0
    completed_points: int = 0
    total_tasks: int = 0
    solved_tasks: int = 0
    badges_earned: int = 0
    total_badges: int = 0


class WeeklyActivity(BaseModel):
    date: str
    study: int = 0
    practice: int = 0
    tool_exploration: int = 0
    review: int = 0
    total: int = 0


class SkillNodeOut(BaseModel):
    id: int
    title: str
    domain: str
    stage: str
    difficulty: int
    status: str  # not_started / in_progress / completed
    x: float = 0
    y: float = 0


class ToolOut(BaseModel):
    id: int
    name: str
    category: str
    description: str
    install_cmd: str
    usage_example: str
    documentation_url: str
    related_points: list = []

    model_config = {"from_attributes": True}
