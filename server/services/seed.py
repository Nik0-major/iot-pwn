import json
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from server.config import SEED_DIR
from server.models.badge import Badge
from server.models.learning import KnowledgePoint, LearningPath, Stage
from server.models.practice import PracticeTask
from server.models.tool import SecurityTool

logger = logging.getLogger(__name__)


def seed_learning_paths(session: Session) -> None:
    existing = session.scalar(select(LearningPath.id).limit(1))
    if existing is not None:
        return

    path_file = SEED_DIR / "learning_paths.json"
    if not path_file.exists():
        logger.warning("Seed file not found: %s", path_file)
        return

    data = json.loads(path_file.read_text(encoding="utf-8"))
    for path_data in data:
        path = LearningPath(
            name=path_data["name"],
            domain=path_data["domain"],
            description=path_data.get("description", ""),
            icon=path_data.get("icon", ""),
        )
        session.add(path)
        session.flush()

        for stage_data in path_data.get("stages", []):
            stage = Stage(
                path_id=path.id,
                name=stage_data["name"],
                level=stage_data["level"],
                order_index=stage_data.get("order_index", 0),
                description=stage_data.get("description", ""),
            )
            session.add(stage)
            session.flush()

            for point_data in stage_data.get("knowledge_points", []):
                point = KnowledgePoint(
                    stage_id=stage.id,
                    title=point_data["title"],
                    principle=point_data.get("principle", ""),
                    resources=point_data.get("resources", []),
                    tools=point_data.get("tools", []),
                    difficulty=point_data.get("difficulty", 1),
                    estimated_hours=point_data.get("estimated_hours", 2),
                )
                session.add(point)

    session.commit()
    logger.info("Seeded learning paths successfully")


def seed_practice_tasks(session: Session) -> None:
    existing = session.scalar(select(PracticeTask.id).limit(1))
    if existing is not None:
        return

    task_file = SEED_DIR / "practice_tasks.json"
    if not task_file.exists():
        logger.warning("Seed file not found: %s", task_file)
        return

    data = json.loads(task_file.read_text(encoding="utf-8"))
    for task_data in data:
        # 尝试关联知识点
        point_id = None
        related_title = task_data.get("related_point_title")
        if related_title:
            point = session.scalar(select(KnowledgePoint).where(KnowledgePoint.title == related_title))
            if point:
                point_id = point.id

        task = PracticeTask(
            title=task_data["title"],
            description=task_data.get("description", ""),
            category=task_data.get("category", "pwn"),
            difficulty=task_data.get("difficulty", 1),
            hints=task_data.get("hints", []),
            flag_hash=task_data.get("flag_hash"),
            point_id=point_id,
        )
        session.add(task)

    session.commit()
    logger.info("Seeded practice tasks successfully")


def seed_tools(session: Session) -> None:
    existing = session.scalar(select(SecurityTool.id).limit(1))
    if existing is not None:
        return

    tool_file = SEED_DIR / "tools.json"
    if not tool_file.exists():
        logger.warning("Seed file not found: %s", tool_file)
        return

    data = json.loads(tool_file.read_text(encoding="utf-8"))
    for tool_data in data:
        tool = SecurityTool(
            name=tool_data["name"],
            category=tool_data.get("category", ""),
            description=tool_data.get("description", ""),
            install_cmd=tool_data.get("install_cmd", ""),
            usage_example=tool_data.get("usage_example", ""),
            documentation_url=tool_data.get("documentation_url", ""),
            related_points=tool_data.get("related_points", []),
        )
        session.add(tool)

    session.commit()
    logger.info("Seeded security tools successfully")


def seed_badges(session: Session) -> None:
    existing = session.scalar(select(Badge.id).limit(1))
    if existing is not None:
        return

    badge_file = SEED_DIR / "badges.json"
    if not badge_file.exists():
        logger.warning("Seed file not found: %s", badge_file)
        return

    data = json.loads(badge_file.read_text(encoding="utf-8"))
    for badge_data in data:
        badge = Badge(
            name=badge_data["name"],
            description=badge_data.get("description", ""),
            icon=badge_data.get("icon", ""),
            category=badge_data.get("category", "milestone"),
            criteria=badge_data.get("criteria", {}),
        )
        session.add(badge)

    session.commit()
    logger.info("Seeded badges successfully")


def run_all_seeds(session: Session) -> None:
    seed_learning_paths(session)
    seed_practice_tasks(session)
    seed_tools(session)
    seed_badges(session)
