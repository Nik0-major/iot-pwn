import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from server.database import engine, init_db
from server.models import *  # noqa: F401,F403 - 确保所有模型注册
from server.routers import checkin, paths, practice, stats, tools

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动：初始化数据库和种子数据
    await init_db()
    logger.info("Database initialized")

    # 使用同步 session 加载种子数据
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from server.config import DATABASE_URL_SYNC
    from server.services.seed import run_all_seeds

    sync_engine = create_engine(DATABASE_URL_SYNC)
    with Session(sync_engine) as session:
        run_all_seeds(session)
    sync_engine.dispose()
    logger.info("Seed data loaded")

    yield

    # 关闭
    await engine.dispose()


app = FastAPI(
    title="IoT Security + PWN Learning Tracker",
    description="物联网安全与PWN学习打卡工具 API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(paths.router)
app.include_router(checkin.router)
app.include_router(practice.router)
app.include_router(stats.router)
app.include_router(tools.router)

# 静态文件（前端构建产物）
static_dir = Path(__file__).parent.parent / "web" / "dist"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "IoT-PWN Learning Tracker"}
