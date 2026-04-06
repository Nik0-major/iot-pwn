from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from server.database import get_session
from server.models.tool import SecurityTool
from server.schemas.stats import ToolOut

router = APIRouter(prefix="/api/tools", tags=["tools"])


@router.get("", response_model=list[ToolOut])
async def list_tools(category: str | None = None, session: AsyncSession = Depends(get_session)):
    query = select(SecurityTool).order_by(SecurityTool.category, SecurityTool.name)
    if category:
        query = query.where(SecurityTool.category == category)
    result = await session.execute(query)
    return result.scalars().all()


@router.get("/{tool_id}", response_model=ToolOut)
async def get_tool(tool_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(SecurityTool).where(SecurityTool.id == tool_id))
    return result.scalar_one()
