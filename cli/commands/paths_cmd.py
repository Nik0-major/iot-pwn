import click

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from cli.db import get_session
from cli.display import print_paths, print_info, console
from server.models.learning import KnowledgePoint, LearningPath, Stage
from server.models.progress import UserProgress


@click.command(name="paths")
@click.option("--detail", "-d", type=int, default=None, help="Show detailed path info by ID")
def paths(detail):
    """List learning paths and progress."""
    session = get_session()
    try:
        if detail:
            _show_path_detail(session, detail)
        else:
            _show_paths_summary(session)
    finally:
        session.close()


def _show_paths_summary(session):
    all_paths = session.scalars(
        select(LearningPath).options(
            selectinload(LearningPath.stages).selectinload(Stage.knowledge_points)
        )
    ).unique().all()

    if not all_paths:
        print_info("No learning paths found. Run 'iot-pwn start' first.")
        return

    paths_data = []
    for path in all_paths:
        total = sum(len(s.knowledge_points) for s in path.stages)
        point_ids = [p.id for s in path.stages for p in s.knowledge_points]
        completed = 0
        if point_ids:
            completed = session.scalar(
                select(func.count(UserProgress.id))
                .where(UserProgress.point_id.in_(point_ids), UserProgress.status == "completed")
            ) or 0
        pct = round(completed / total * 100, 1) if total > 0 else 0

        paths_data.append({
            "id": path.id, "name": path.name, "domain": path.domain,
            "description": path.description, "icon": path.icon,
            "total_points": total, "completed_points": completed,
            "completion_percent": pct,
        })

    print_paths(paths_data)


def _show_path_detail(session, path_id):
    path = session.scalar(
        select(LearningPath)
        .where(LearningPath.id == path_id)
        .options(selectinload(LearningPath.stages).selectinload(Stage.knowledge_points))
    )
    if not path:
        print_info(f"Path {path_id} not found.")
        return

    # 获取进度
    point_ids = [p.id for s in path.stages for p in s.knowledge_points]
    progress_map = {}
    if point_ids:
        for prog in session.scalars(select(UserProgress).where(UserProgress.point_id.in_(point_ids))):
            progress_map[prog.point_id] = prog.status

    console.print(f"\n  {path.icon} [bold cyan]{path.name}[/]")
    console.print(f"  {path.description}\n")

    for stage in path.stages:
        level_colors = {"beginner": "green", "intermediate": "yellow", "advanced": "red"}
        color = level_colors.get(stage.level, "white")
        console.print(f"  [{color}]{'=' * 50}[/]")
        console.print(f"  [{color}][bold]{stage.name}[/bold][/] ({stage.level})")
        console.print(f"  {stage.description}\n")

        for kp in stage.knowledge_points:
            status = progress_map.get(kp.id, "not_started")
            status_icons = {"not_started": "[dim][ ][/]", "in_progress": "[yellow][~][/]", "completed": "[green][x][/]"}
            icon = status_icons.get(status, "[ ]")
            diff = "*" * kp.difficulty
            console.print(f"    {icon} [bold]{kp.title}[/] [dim]({diff})[/]")
