from datetime import date

import click

from cli.db import get_session
from cli.display import print_new_badges, print_success, print_error
from server.models.checkin import CheckIn
from server.services.badge_engine import evaluate_badges


@click.command(name="checkin")
@click.option("--activity", "-a", type=click.Choice(["study", "practice", "tool_exploration", "review"]),
              default="study", help="Activity type")
@click.option("--notes", "-n", default="", help="Notes about what you learned")
@click.option("--point", "-p", type=int, default=None, help="Knowledge point ID")
@click.option("--task", "-t", type=int, default=None, help="Practice task ID")
def checkin(activity, notes, point, task):
    """Record a daily check-in."""
    session = get_session()
    try:
        record = CheckIn(
            date=date.today(),
            activity=activity,
            point_id=point,
            task_id=task,
            notes=notes,
        )
        session.add(record)
        session.commit()
        print_success(f"Check-in recorded! Activity: {activity}")

        if notes:
            print_success(f"Notes: {notes}")

        # 评估徽章
        new_badges = evaluate_badges(session)
        print_new_badges(new_badges)

    except Exception as e:
        print_error(f"Failed to check in: {e}")
        session.rollback()
    finally:
        session.close()
