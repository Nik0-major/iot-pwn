import random
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from server.models.checkin import DailyTask
from server.models.learning import KnowledgePoint
from server.models.practice import PracticeTask, PracticeAttempt
from server.models.progress import UserProgress


def generate_daily_tasks(session: Session) -> list[DailyTask]:
    """生成今日学习任务。如果今天已有任务则直接返回。"""
    today = date.today()

    existing = session.scalars(
        select(DailyTask).where(DailyTask.date == today)
    ).all()
    if existing:
        return list(existing)

    tasks = []

    # 1. 选择一个知识点学习任务
    study_task = _generate_study_task(session, today)
    if study_task:
        tasks.append(study_task)

    # 2. 选择一个实战练习任务
    practice_task = _generate_practice_task(session, today)
    if practice_task:
        tasks.append(practice_task)

    # 3. 50% 概率生成工具探索任务
    if random.random() < 0.5:
        tool_task = _generate_tool_task(session, today)
        if tool_task:
            tasks.append(tool_task)

    session.add_all(tasks)
    session.commit()
    return tasks


def _generate_study_task(session: Session, today: date) -> DailyTask | None:
    """选择下一个未完成的知识点作为学习任务"""
    # 获取已完成的知识点ID
    completed_ids = set(session.scalars(
        select(UserProgress.point_id).where(UserProgress.status == "completed")
    ).all())

    # 获取所有知识点，按难度排序
    all_points = session.scalars(
        select(KnowledgePoint).order_by(KnowledgePoint.difficulty, KnowledgePoint.id)
    ).all()

    # 找第一个未完成的
    for point in all_points:
        if point.id not in completed_ids:
            return DailyTask(
                date=today,
                point_id=point.id,
                task_type="study",
                title=f"学习: {point.title}",
                description=f"学习知识点「{point.title}」- 难度: {'*' * point.difficulty}",
            )

    # 所有都完成了，随机选一个复习
    if all_points:
        point = random.choice(all_points)
        return DailyTask(
            date=today,
            point_id=point.id,
            task_type="study",
            title=f"复习: {point.title}",
            description=f"复习知识点「{point.title}」，巩固已学内容",
        )

    return None


def _generate_practice_task(session: Session, today: date) -> DailyTask | None:
    """选择一个未解决的练习任务"""
    # 获取已解决的任务ID
    solved_ids = set(session.scalars(
        select(PracticeAttempt.task_id).where(PracticeAttempt.solved == True).distinct()
    ).all())

    # 获取未解决的任务
    all_tasks = session.scalars(
        select(PracticeTask).order_by(PracticeTask.difficulty, PracticeTask.id)
    ).all()

    unsolved = [t for t in all_tasks if t.id not in solved_ids]
    if unsolved:
        task = unsolved[0]  # 选择难度最低的未解决任务
        return DailyTask(
            date=today,
            task_id=task.id,
            task_type="practice",
            title=f"实战: {task.title}",
            description=f"挑战练习「{task.title}」- 难度: {'*' * task.difficulty} - 分类: {task.category}",
        )

    return None


def _generate_tool_task(session: Session, today: date) -> DailyTask | None:
    """生成工具探索任务"""
    tools = [
        ("pwndbg", "安装并熟悉 pwndbg 的常用命令：checksec, vmmap, heap, bins"),
        ("binwalk", "使用 binwalk 分析一个固件文件，了解其文件系统结构"),
        ("ROPgadget", "使用 ROPgadget 搜索一个二进制文件中的可用 gadgets"),
        ("Ghidra", "使用 Ghidra 打开并反编译一个简单的二进制文件"),
        ("Wireshark", "使用 Wireshark 捕获并分析本地网络流量"),
        ("radare2", "使用 radare2 的基本命令分析一个 ELF 文件"),
        ("QEMU", "使用 QEMU 模拟运行一个 ARM 二进制文件"),
        ("Nmap", "使用 Nmap 扫描本地网络，了解开放端口和服务"),
    ]
    name, desc = random.choice(tools)
    return DailyTask(
        date=today,
        task_type="tool_exploration",
        title=f"工具探索: {name}",
        description=desc,
    )
