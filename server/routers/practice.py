from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from server.database import get_session
from server.models.practice import PracticeAttempt, PracticeTask
from server.schemas.practice import AttemptComplete, AttemptOut, PracticeTaskOut

router = APIRouter(prefix="/api/practice", tags=["practice"])


@router.get("/tasks", response_model=list[PracticeTaskOut])
async def list_tasks(
    category: str | None = None,
    difficulty: int | None = None,
    solved: bool | None = None,
    session: AsyncSession = Depends(get_session),
):
    query = select(PracticeTask).order_by(PracticeTask.difficulty, PracticeTask.id)

    if category:
        query = query.where(PracticeTask.category == category)
    if difficulty:
        query = query.where(PracticeTask.difficulty == difficulty)

    result = await session.execute(query)
    tasks = result.scalars().all()

    # 获取每个任务的解决状态和尝试次数
    task_out = []
    for task in tasks:
        solved_result = await session.scalar(
            select(func.count(PracticeAttempt.id))
            .where(PracticeAttempt.task_id == task.id, PracticeAttempt.solved == True)
        )
        attempt_count = await session.scalar(
            select(func.count(PracticeAttempt.id))
            .where(PracticeAttempt.task_id == task.id)
        ) or 0

        is_solved = (solved_result or 0) > 0

        if solved is not None and is_solved != solved:
            continue

        task_out.append(PracticeTaskOut(
            id=task.id, title=task.title, description=task.description,
            category=task.category, difficulty=task.difficulty,
            hints=task.hints, binary_path=task.binary_path,
            point_id=task.point_id, solved=is_solved,
            attempt_count=attempt_count,
        ))

    return task_out


@router.get("/tasks/{task_id}", response_model=PracticeTaskOut)
async def get_task(task_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(PracticeTask).where(PracticeTask.id == task_id))
    task = result.scalar_one()

    solved_count = await session.scalar(
        select(func.count(PracticeAttempt.id))
        .where(PracticeAttempt.task_id == task.id, PracticeAttempt.solved == True)
    ) or 0
    attempt_count = await session.scalar(
        select(func.count(PracticeAttempt.id)).where(PracticeAttempt.task_id == task.id)
    ) or 0

    return PracticeTaskOut(
        id=task.id, title=task.title, description=task.description,
        category=task.category, difficulty=task.difficulty,
        hints=task.hints, binary_path=task.binary_path,
        point_id=task.point_id, solved=solved_count > 0,
        attempt_count=attempt_count,
    )


@router.post("/tasks/{task_id}/attempt", response_model=AttemptOut)
async def start_attempt(task_id: int, session: AsyncSession = Depends(get_session)):
    attempt = PracticeAttempt(task_id=task_id, started_at=datetime.now())
    session.add(attempt)
    await session.commit()
    await session.refresh(attempt)
    return attempt


@router.patch("/attempts/{attempt_id}", response_model=AttemptOut)
async def complete_attempt(attempt_id: int, data: AttemptComplete, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(PracticeAttempt).where(PracticeAttempt.id == attempt_id))
    attempt = result.scalar_one()

    attempt.completed_at = datetime.now()
    attempt.solved = data.solved
    attempt.techniques = data.techniques
    attempt.notes = data.notes

    if attempt.started_at:
        delta = attempt.completed_at - attempt.started_at
        attempt.solve_time_sec = int(delta.total_seconds())

    await session.commit()
    await session.refresh(attempt)
    return attempt


@router.get("/attempts", response_model=list[AttemptOut])
async def list_attempts(task_id: int | None = None, session: AsyncSession = Depends(get_session)):
    query = select(PracticeAttempt).order_by(PracticeAttempt.started_at.desc())
    if task_id:
        query = query.where(PracticeAttempt.task_id == task_id)
    result = await session.execute(query)
    return result.scalars().all()
