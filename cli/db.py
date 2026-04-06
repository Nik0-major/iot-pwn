from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from server.config import DATABASE_URL_SYNC
from server.database import Base


_engine = create_engine(DATABASE_URL_SYNC, echo=False)
_SessionFactory = sessionmaker(bind=_engine)


@event.listens_for(_engine, "connect")
def _set_sqlite_pragmas(dbapi_conn, _connection_record):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA busy_timeout=5000")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def get_session() -> Session:
    return _SessionFactory()


def init_db():
    """创建所有表"""
    # 确保所有模型已导入
    import server.models  # noqa: F401
    Base.metadata.create_all(_engine)
