from sqlalchemy import Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from server.database import Base


class SecurityTool(Base):
    __tablename__ = "security_tools"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    install_cmd: Mapped[str] = mapped_column(String(300), default="")
    usage_example: Mapped[str] = mapped_column(Text, default="")
    documentation_url: Mapped[str] = mapped_column(String(500), default="")
    related_points: Mapped[list] = mapped_column(JSON, default=list)
