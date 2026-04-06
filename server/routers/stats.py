from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from server.database import get_session
from server.models.badge import Badge, UserBadge
from server.models.checkin import CheckIn
from server.models.learning import KnowledgePoint, LearningPath, Stage
from server.models.practice import PracticeAttempt, PracticeTask
from server.models.progress import UserProgress
from server.models.tool import SecurityTool
from server.schemas.stats import BadgeOut, SkillNodeOut, StatsOverview, ToolOut, WeeklyActivity

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/overview", response_model=StatsOverview)
async def get_overview(session: AsyncSession = Depends(get_session)):
    # streak
    checkin_dates_result = await session.execute(
        select(CheckIn.date).distinct().order_by(CheckIn.date.desc())
    )
    checkin_dates = set(checkin_dates_result.scalars().all())
    today = date.today()

    current_streak = 0
    check_date = today
    while check_date in checkin_dates:
        current_streak += 1
        check_date -= timedelta(days=1)
    if current_streak == 0:
        check_date = today - timedelta(days=1)
        while check_date in checkin_dates:
            current_streak += 1
            check_date -= timedelta(days=1)

    sorted_dates = sorted(checkin_dates)
    longest_streak = 0
    if sorted_dates:
        streak = 1
        for i in range(1, len(sorted_dates)):
            if sorted_dates[i] - sorted_dates[i - 1] == timedelta(days=1):
                streak += 1
            else:
                longest_streak = max(longest_streak, streak)
                streak = 1
        longest_streak = max(longest_streak, streak)

    total_checkins = await session.scalar(select(func.count(CheckIn.id))) or 0
    total_points = await session.scalar(select(func.count(KnowledgePoint.id))) or 0
    completed_points = await session.scalar(
        select(func.count(UserProgress.id)).where(UserProgress.status == "completed")
    ) or 0
    total_tasks = await session.scalar(select(func.count(PracticeTask.id))) or 0
    solved_tasks = await session.scalar(
        select(func.count(PracticeAttempt.task_id.distinct())).where(PracticeAttempt.solved == True)
    ) or 0
    badges_earned = await session.scalar(select(func.count(UserBadge.id))) or 0
    total_badges = await session.scalar(select(func.count(Badge.id))) or 0

    return StatsOverview(
        current_streak=current_streak,
        longest_streak=longest_streak,
        total_checkins=total_checkins,
        total_points=total_points,
        completed_points=completed_points,
        total_tasks=total_tasks,
        solved_tasks=solved_tasks,
        badges_earned=badges_earned,
        total_badges=total_badges,
    )


@router.get("/weekly", response_model=list[WeeklyActivity])
async def get_weekly(session: AsyncSession = Depends(get_session)):
    today = date.today()
    activities = []

    for i in range(27, -1, -1):  # 最近 4 周
        d = today - timedelta(days=i)
        result = await session.execute(
            select(CheckIn.activity, func.count(CheckIn.id))
            .where(CheckIn.date == d)
            .group_by(CheckIn.activity)
        )
        counts = dict(result.all())
        total = sum(counts.values())

        activities.append(WeeklyActivity(
            date=d.isoformat(),
            study=counts.get("study", 0),
            practice=counts.get("practice", 0),
            tool_exploration=counts.get("tool_exploration", 0),
            review=counts.get("review", 0),
            total=total,
        ))

    return activities


@router.get("/skill-tree", response_model=list[SkillNodeOut])
async def get_skill_tree(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(KnowledgePoint)
        .join(Stage)
        .join(LearningPath)
        .options(selectinload(KnowledgePoint.stage).selectinload(Stage.path))
        .order_by(LearningPath.domain, Stage.order_index, KnowledgePoint.id)
    )
    points = result.scalars().unique().all()

    # 获取进度
    progress_result = await session.execute(select(UserProgress))
    progress_map = {p.point_id: p.status for p in progress_result.scalars().all()}

    nodes = []
    iot_idx = 0
    pwn_idx = 0
    for point in points:
        domain = point.stage.path.domain
        if domain == "iot":
            x = 100 + (iot_idx % 5) * 180
            y = 80 + (iot_idx // 5) * 140
            iot_idx += 1
        else:
            x = 100 + (pwn_idx % 5) * 180
            y = 80 + (pwn_idx // 5) * 140
            pwn_idx += 1

        nodes.append(SkillNodeOut(
            id=point.id,
            title=point.title,
            domain=domain,
            stage=point.stage.level,
            difficulty=point.difficulty,
            status=progress_map.get(point.id, "not_started"),
            x=x, y=y,
        ))

    return nodes


@router.get("/badges", response_model=list[BadgeOut])
async def get_badges(session: AsyncSession = Depends(get_session)):
    badges_result = await session.execute(select(Badge))
    badges = badges_result.scalars().all()

    earned_result = await session.execute(select(UserBadge))
    earned_map = {ub.badge_id: ub.earned_at for ub in earned_result.scalars().all()}

    return [
        BadgeOut(
            id=b.id, name=b.name, description=b.description,
            icon=b.icon, category=b.category,
            earned=b.id in earned_map,
            earned_at=earned_map.get(b.id),
        )
        for b in badges
    ]


@router.get("/heatmap")
async def get_heatmap(session: AsyncSession = Depends(get_session)):
    today = date.today()
    since = today - timedelta(days=365)
    result = await session.execute(
        select(CheckIn.date, func.count(CheckIn.id))
        .where(CheckIn.date >= since)
        .group_by(CheckIn.date)
    )
    return [{"date": d.isoformat(), "count": c} for d, c in result.all()]
