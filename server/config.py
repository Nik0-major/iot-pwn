import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 数据库路径
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "iot_pwn.db"
DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"
DATABASE_URL_SYNC = f"sqlite:///{DB_PATH}"

# 种子数据目录
SEED_DIR = BASE_DIR / "seed"

# API 配置
API_HOST = os.getenv("IOT_PWN_HOST", "127.0.0.1")
API_PORT = int(os.getenv("IOT_PWN_PORT", "8000"))
