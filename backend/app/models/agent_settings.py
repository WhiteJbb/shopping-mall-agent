from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database import Base


class AgentSettings(Base):
    """관리자 페이지에서 조정하는 문의 파이프라인 설정. 단일 row(id=1)만 사용한다."""

    __tablename__ = "agent_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    active_mode: Mapped[str] = mapped_column(String(20), nullable=False, default="mixed")
    classifier_provider: Mapped[str] = mapped_column(String(20), nullable=False, default="skt_ax_k1")
    handler_provider: Mapped[str] = mapped_column(String(20), nullable=False, default="claude")
    reviewer_provider: Mapped[str] = mapped_column(String(20), nullable=False, default="gpt")
