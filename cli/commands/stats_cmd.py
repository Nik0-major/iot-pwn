import click

from sqlalchemy import func, select

from cli.db import get_session
from cli.display import print_stats, print_streak, print_badges
from server.models.badge import Badge, UserBadge
from server.models.checkin import CheckIn
from server.models.learning import KnowledgePoint
from server.models.practice import PracticeAttempt, PracticeTask
from server.models.progress import UserProgress
from server.services.streak import calculate_streak


@click.command(name="stats")
@click.option("--week", "-w", is_flag=True, help="Show weekly breakdown")
@click.option("--streak", "-s", is_flag=True, help="Show streak info only")
@click.option("--badges", "-b", is_flag=True, help="Show badges only")
def stats(week, streak, badges):
    """Show learning progress and statistics."""
    session = get_session()
    try:
        if streak:
            streak_info = calculate_streak(session)
            print_streak(streak_info)
            return

        if badges:
            all_badges = session.scalars(select(Badge)).all()
            earned_ids = set(session.scalars(select(UserBadge.badge_id)).all())
            badge_list = [
                {
                    "icon": b.icon, "name": b.name,
                    "description": b.description,
                    "earned": b.id in earned_ids,
                }
                for b in all_badges
            ]
            print_badges(badge_list)
            return

        # 完整统计
        streak_info = calculate_streak(session)
        total_points = session.scalar(select(func.count(KnowledgePoint.id))) or 0
        completed_points = session.scalar(
            select(func.count(UserProgress.id)).where(UserProgress.status == "completed")
        ) or 0
        total_tasks = session.scalar(select(func.count(PracticeTask.id))) or 0
        solved_tasks = session.scalar(
            select(func.count(PracticeAttempt.task_id.distinct())).where(PracticeAttempt.solved == True)
        ) or 0
        badges_earned = session.scalar(select(func.count(UserBadge.id))) or 0
        total_badges = session.scalar(select(func.count(Badge.id))) or 0

        stats_data = {
            **streak_info,
            "total_points": total_points,
            "completed_points": completed_points,
            "total_tasks": total_tasks,
            "solved_tasks": solved_tasks,
            "badges_earned": badges_earned,
            "total_badges": total_badges,
        }
        print_stats(stats_data)

    finally:
        session.close()
