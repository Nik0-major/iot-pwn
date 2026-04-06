from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from server.database import get_session
from server.models.checkin import CheckIn, DailyTask
from server.schemas.checkin import CheckInCreate, CheckInOut, DailyTaskOut, StreakOut

router = APIRouter(prefix="/api/checkin", tags=["checkin"])


@router.get("/today", response_model=list[DailyTaskOut])
async def get_today_tasks(session: AsyncSession = Depends(get_session)):
    from server.services.daily_task import generate_daily_tasks

    # 使用同步方式运行（需要在async上下文中）
    today = date.today()
    result = await session.execute(
        select(DailyTask).where(DailyTask.date == today)
    )
    tasks = result.scalars().all()

    if not tasks:
        # 在异步上下文中生成每日任务
        tasks = await _async_generate_tasks(session, today)

    return tasks


async def _async_generate_tasks(session: AsyncSession, today: date) -> list[DailyTask]:
    """异步生成每日任务"""
    import random
    from server.models.learning import KnowledgePoint
    from server.models.practice import PracticeTask, PracticeAttempt
    from server.models.progress import UserProgress

    tasks = []

    # 1. 学习任务
    completed_ids_result = await session.execute(
        select(UserProgress.point_id).where(UserProgress.status == "completed")
    )
    completed_ids = set(completed_ids_result.scalars().all())

    points_result = await session.execute(
        select(KnowledgePoint).order_by(KnowledgePoint.difficulty, KnowledgePoint.id)
    )
    all_points = points_result.scalars().all()

    target_point = None
    for point in all_points:
        if point.id not in completed_ids:
            target_point = point
            break

    if target_point:
        tasks.append(DailyTask(
            date=today, point_id=target_point.id, task_type="study",
            title=f"学习: {target_point.title}",
            description=f"学习知识点「{target_point.title}」- 难度: {'*' * target_point.difficulty}",
        ))
    elif all_points:
        point = random.choice(all_points)
        tasks.append(DailyTask(
            date=today, point_id=point.id, task_type="study",
            title=f"复习: {point.title}",
            description=f"复习知识点「{point.title}」，巩固已学内容",
        ))

    # 2. 实战任务
    solved_result = await session.execute(
        select(PracticeAttempt.task_id).where(PracticeAttempt.solved == True).distinct()
    )
    solved_ids = set(solved_result.scalars().all())

    ptasks_result = await session.execute(
        select(PracticeTask).order_by(PracticeTask.difficulty, PracticeTask.id)
    )
    all_ptasks = ptasks_result.scalars().all()
    unsolved = [t for t in all_ptasks if t.id not in solved_ids]

    if unsolved:
        task = unsolved[0]
        tasks.append(DailyTask(
            date=today, task_id=task.id, task_type="practice",
            title=f"实战: {task.title}",
            description=f"挑战练习「{task.title}」- 难度: {'*' * task.difficulty} - 分类: {task.category}",
        ))

    # 3. 工具任务
    if random.random() < 0.5:
        tool_options = [
            ("pwndbg", "安装并熟悉 pwndbg 的常用命令"),
            ("binwalk", "使用 binwalk 分析固件文件"),
            ("ROPgadget", "使用 ROPgadget 搜索 gadgets"),
            ("Ghidra", "使用 Ghidra 反编译二进制文件"),
        ]
        name, desc = random.choice(tool_options)
        tasks.append(DailyTask(
            date=today, task_type="tool_exploration",
            title=f"工具探索: {name}", description=desc,
        ))

    session.add_all(tasks)
    await session.commit()
    return tasks


@router.post("", response_model=CheckInOut)
async def create_checkin(data: CheckInCreate, session: AsyncSession = Depends(get_session)):
    checkin = CheckIn(
        date=date.today(),
        activity=data.activity,
        point_id=data.point_id,
        task_id=data.task_id,
        notes=data.notes,
    )
    session.add(checkin)
    await session.commit()
    await session.refresh(checkin)
    return checkin


@router.get("/streak", response_model=StreakOut)
async def get_streak(session: AsyncSession = Depends(get_session)):
    from datetime import timedelta
    from sqlalchemy import func

    # 获取所有打卡日期
    result = await session.execute(
        select(CheckIn.date).distinct().order_by(CheckIn.date.desc())
    )
    checkin_dates = set(result.scalars().all())
    today = date.today()

    # 计算当前 streak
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

    # 计算最长 streak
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

    total = await session.scalar(select(func.count(CheckIn.id))) or 0

    return StreakOut(current_streak=current_streak, longest_streak=longest_streak, total_checkins=total)


@router.get("/history", response_model=list[CheckInOut])
async def get_history(days: int = 90, session: AsyncSession = Depends(get_session)):
    from datetime import timedelta
    since = date.today() - timedelta(days=days)
    result = await session.execute(
        select(CheckIn).where(CheckIn.date >= since).order_by(CheckIn.date.desc())
    )
    return result.scalars().all()


@router.patch("/daily/{task_id}/complete")
async def complete_daily_task(task_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(DailyTask).where(DailyTask.id == task_id))
    task = result.scalar_one()
    task.completed = True
    await session.commit()
    return {"status": "ok"}
