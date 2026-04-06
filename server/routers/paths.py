from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from server.database import get_session
from server.models.learning import KnowledgePoint, LearningPath, Stage
from server.models.progress import UserProgress
from server.schemas.learning import (
    LearningPathOut,
    LearningPathSummary,
    KnowledgePointOut,
    ProgressOut,
    ProgressUpdate,
)

router = APIRouter(prefix="/api/paths", tags=["paths"])


@router.get("", response_model=list[LearningPathSummary])
async def list_paths(session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(LearningPath).options(selectinload(LearningPath.stages).selectinload(Stage.knowledge_points))
    )
    paths = result.scalars().unique().all()

    summaries = []
    for path in paths:
        total = sum(len(s.knowledge_points) for s in path.stages)
        point_ids = [p.id for s in path.stages for p in s.knowledge_points]

        completed = 0
        if point_ids:
            completed = await session.scalar(
                select(func.count(UserProgress.id))
                .where(UserProgress.point_id.in_(point_ids), UserProgress.status == "completed")
            ) or 0

        summaries.append(LearningPathSummary(
            id=path.id,
            name=path.name,
            domain=path.domain,
            description=path.description,
            icon=path.icon,
            total_points=total,
            completed_points=completed,
            completion_percent=round(completed / total * 100, 1) if total > 0 else 0,
        ))

    return summaries


@router.get("/{path_id}", response_model=LearningPathOut)
async def get_path(path_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(LearningPath)
        .where(LearningPath.id == path_id)
        .options(selectinload(LearningPath.stages).selectinload(Stage.knowledge_points))
    )
    path = result.scalar_one()

    # 获取所有知识点的进度
    point_ids = [p.id for s in path.stages for p in s.knowledge_points]
    progress_map = {}
    if point_ids:
        progress_result = await session.execute(
            select(UserProgress).where(UserProgress.point_id.in_(point_ids))
        )
        for p in progress_result.scalars().all():
            progress_map[p.point_id] = p.status

    # 构建带进度的响应
    stages_out = []
    total_points = 0
    completed_points = 0
    for stage in path.stages:
        points_out = []
        for kp in stage.knowledge_points:
            status = progress_map.get(kp.id, "not_started")
            total_points += 1
            if status == "completed":
                completed_points += 1
            points_out.append(KnowledgePointOut(
                id=kp.id, title=kp.title, principle=kp.principle,
                resources=kp.resources, tools=kp.tools,
                difficulty=kp.difficulty, estimated_hours=kp.estimated_hours,
                status=status,
            ))
        stages_out.append({
            "id": stage.id, "name": stage.name, "level": stage.level,
            "order_index": stage.order_index, "description": stage.description,
            "knowledge_points": points_out,
        })

    return LearningPathOut(
        id=path.id, name=path.name, domain=path.domain,
        description=path.description, icon=path.icon,
        stages=stages_out,
        completion_percent=round(completed_points / total_points * 100, 1) if total_points > 0 else 0,
    )


@router.patch("/progress/{point_id}", response_model=ProgressOut)
async def update_progress(point_id: int, data: ProgressUpdate, session: AsyncSession = Depends(get_session)):
    from datetime import datetime

    result = await session.execute(
        select(UserProgress).where(UserProgress.point_id == point_id)
    )
    progress = result.scalar_one_or_none()

    if progress is None:
        progress = UserProgress(point_id=point_id, status=data.status, notes=data.notes)
        if data.status == "completed":
            progress.completed_at = datetime.now()
        session.add(progress)
    else:
        progress.status = data.status
        progress.notes = data.notes
        if data.status == "completed" and progress.completed_at is None:
            progress.completed_at = datetime.now()
        progress.updated_at = datetime.now()

    await session.commit()
    await session.refresh(progress)
    return progress
