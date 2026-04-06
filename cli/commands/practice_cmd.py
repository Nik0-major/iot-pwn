import click

from sqlalchemy import func, select

from cli.db import get_session
from cli.display import console, print_info, print_success
from server.models.practice import PracticeAttempt, PracticeTask


@click.command(name="practice")
@click.option("--list", "-l", "list_tasks", is_flag=True, help="List available tasks")
@click.option("--start", "-s", "start_id", type=int, default=None, help="Start a task attempt")
@click.option("--solve", type=int, default=None, help="Mark an attempt as solved")
@click.option("--category", "-c", default=None, help="Filter by category")
def practice(list_tasks, start_id, solve, category):
    """Manage practice tasks (CTF-style challenges)."""
    session = get_session()
    try:
        if start_id:
            _start_task(session, start_id)
        elif solve:
            _solve_attempt(session, solve)
        else:
            _list_tasks(session, category)
    finally:
        session.close()


def _list_tasks(session, category):
    query = select(PracticeTask).order_by(PracticeTask.difficulty, PracticeTask.id)
    if category:
        query = query.where(PracticeTask.category == category)

    tasks = session.scalars(query).all()
    if not tasks:
        print_info("No practice tasks found. Run 'iot-pwn start' first.")
        return

    # 获取解决状态
    solved_ids = set(session.scalars(
        select(PracticeAttempt.task_id).where(PracticeAttempt.solved == True).distinct()
    ).all())

    from rich.table import Table
    table = Table(title="[bold cyan]Practice Tasks[/]", border_style="cyan", show_lines=True)
    table.add_column("ID", width=4)
    table.add_column("Title", style="white")
    table.add_column("Category", style="cyan", width=12)
    table.add_column("Difficulty", width=10)
    table.add_column("Status", width=8, justify="center")

    for task in tasks:
        is_solved = task.id in solved_ids
        status = "[green]Solved[/]" if is_solved else "[yellow]Open[/]"
        diff = "[red]" + "*" * task.difficulty + "[/]" + "[dim]" + "*" * (5 - task.difficulty) + "[/]"
        table.add_row(str(task.id), task.title, task.category, diff, status)

    console.print(table)


def _start_task(session, task_id):
    from datetime import datetime

    task = session.scalar(select(PracticeTask).where(PracticeTask.id == task_id))
    if not task:
        print_info(f"Task {task_id} not found.")
        return

    attempt = PracticeAttempt(task_id=task_id, started_at=datetime.now())
    session.add(attempt)
    session.commit()

    console.print(f"\n  [bold cyan]>>> Starting Task: {task.title} <<<[/]")
    console.print(f"  Category: {task.category} | Difficulty: {'*' * task.difficulty}")
    console.print(f"  {task.description}\n")

    if task.hints:
        console.print("  [bold yellow]Hints:[/]")
        for i, hint in enumerate(task.hints, 1):
            console.print(f"    {i}. {hint}")

    print_success(f"Attempt #{attempt.id} started. Use 'iot-pwn practice --solve {attempt.id}' when done.")


def _solve_attempt(session, attempt_id):
    from datetime import datetime

    attempt = session.scalar(select(PracticeAttempt).where(PracticeAttempt.id == attempt_id))
    if not attempt:
        print_info(f"Attempt {attempt_id} not found.")
        return

    attempt.completed_at = datetime.now()
    attempt.solved = True
    if attempt.started_at:
        delta = attempt.completed_at - attempt.started_at
        attempt.solve_time_sec = int(delta.total_seconds())

    session.commit()

    minutes = (attempt.solve_time_sec or 0) // 60
    seconds = (attempt.solve_time_sec or 0) % 60
    print_success(f"Attempt #{attempt_id} marked as solved! Time: {minutes}m {seconds}s")

    # 评估徽章
    from server.services.badge_engine import evaluate_badges
    from cli.display import print_new_badges
    new_badges = evaluate_badges(session)
    print_new_badges(new_badges)
