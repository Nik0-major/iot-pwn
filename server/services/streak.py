from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from server.models.checkin import CheckIn, Streak


def calculate_streak(session: Session) -> dict:
    """计算当前连续打卡天数和最长连续打卡天数"""
    checkin_dates = session.scalars(
        select(CheckIn.date).distinct().order_by(CheckIn.date.desc())
    ).all()

    if not checkin_dates:
        return {"current_streak": 0, "longest_streak": 0, "total_checkins": 0}

    # 计算当前 streak
    today = date.today()
    current_streak = 0
    check_date = today

    date_set = set(checkin_dates)
    while check_date in date_set:
        current_streak += 1
        check_date -= timedelta(days=1)

    # 如果今天没打卡，检查昨天开始的 streak
    if current_streak == 0:
        check_date = today - timedelta(days=1)
        while check_date in date_set:
            current_streak += 1
            check_date -= timedelta(days=1)

    # 计算最长 streak
    sorted_dates = sorted(date_set)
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

    total_checkins = session.scalar(select(func.count(CheckIn.id))) or 0

    # 更新 Streak 表
    _update_streak_record(session, current_streak, longest_streak, today, date_set)

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "total_checkins": total_checkins,
    }


def _update_streak_record(session: Session, current: int, longest: int, today: date, date_set: set) -> None:
    # 将旧的 current streak 标记为非当前
    session.execute(
        Streak.__table__.update().where(Streak.is_current == True).values(is_current=False)
    )

    if current > 0:
        start = today - timedelta(days=current - 1)
        if today not in date_set:
            start = today - timedelta(days=current)
            end = today - timedelta(days=1)
        else:
            end = today

        streak = Streak(
            start_date=start,
            end_date=end,
            length=current,
            is_current=True,
        )
        session.add(streak)
        session.commit()
