from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from server.models.badge import Badge, UserBadge
from server.models.checkin import CheckIn
from server.models.practice import PracticeAttempt, PracticeTask
from server.models.progress import UserProgress
from server.services.streak import calculate_streak


def evaluate_badges(session: Session) -> list[Badge]:
    """评估并颁发新徽章。返回新获得的徽章列表。"""
    # 获取已获得的徽章ID
    earned_ids = set(session.scalars(
        select(UserBadge.badge_id)
    ).all())

    # 获取所有未获得的徽章
    all_badges = session.scalars(select(Badge)).all()
    unearned = [b for b in all_badges if b.id not in earned_ids]

    newly_earned = []
    for badge in unearned:
        if _check_criteria(session, badge.criteria):
            user_badge = UserBadge(badge_id=badge.id, earned_at=datetime.now())
            session.add(user_badge)
            newly_earned.append(badge)

    if newly_earned:
        session.commit()

    return newly_earned


def _check_criteria(session: Session, criteria: dict) -> bool:
    """根据 criteria JSON 检查是否满足条件"""
    ctype = criteria.get("type", "")

    if ctype == "checkin_count":
        count = session.scalar(select(func.count(CheckIn.id))) or 0
        return count >= criteria.get("min_count", 1)

    elif ctype == "streak":
        streak_info = calculate_streak(session)
        return streak_info["current_streak"] >= criteria.get("min_days", 1)

    elif ctype == "tasks_solved":
        category = criteria.get("category")
        min_count = criteria.get("min_count", 1)
        query = (
            select(func.count(PracticeAttempt.id.distinct()))
            .where(PracticeAttempt.solved == True)
        )
        if category:
            query = query.join(PracticeTask).where(PracticeTask.category == category)
        count = session.scalar(query) or 0
        return count >= min_count

    elif ctype == "points_completed":
        min_count = criteria.get("min_count", 1)
        domain = criteria.get("domain")
        query = select(func.count(UserProgress.id)).where(UserProgress.status == "completed")
        count = session.scalar(query) or 0
        return count >= min_count

    elif ctype == "tool_exploration":
        min_count = criteria.get("min_count", 1)
        count = session.scalar(
            select(func.count(CheckIn.id)).where(CheckIn.activity == "tool_exploration")
        ) or 0
        return count >= min_count

    elif ctype == "dual_path":
        # 检查两条路径都有进展
        from server.models.learning import KnowledgePoint, Stage, LearningPath
        iot_progress = session.scalar(
            select(func.count(UserProgress.id))
            .join(KnowledgePoint, UserProgress.point_id == KnowledgePoint.id)
            .join(Stage)
            .join(LearningPath)
            .where(LearningPath.domain == "iot", UserProgress.status == "completed")
        ) or 0
        pwn_progress = session.scalar(
            select(func.count(UserProgress.id))
            .join(KnowledgePoint, UserProgress.point_id == KnowledgePoint.id)
            .join(Stage)
            .join(LearningPath)
            .where(LearningPath.domain == "pwn", UserProgress.status == "completed")
        ) or 0
        return iot_progress >= 1 and pwn_progress >= 1

    return False
