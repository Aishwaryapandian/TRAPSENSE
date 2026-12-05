from datetime import datetime, timezone
from sqlalchemy import DateTime, Integer, String, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class DecoyInteraction(Base):
    """Database model for recorded interactions with TRAPSENSE decoys."""

    __tablename__ = "decoy_interactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    decoy_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    source_ip: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source_port: Mapped[int] = mapped_column(Integer, nullable=True)
    http_method: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    requested_path: Mapped[str] = mapped_column(String(1024), nullable=False, index=True)
    query_params: Mapped[str] = mapped_column(String(2048), nullable=True)
    user_agent: Mapped[str] = mapped_column(String(512), nullable=True)
    request_metadata: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    response_status: Mapped[int] = mapped_column(Integer, default=200, nullable=False)

    def __repr__(self) -> str:
        return (
            f"<DecoyInteraction(id={self.id}, decoy='{self.decoy_id}', "
            f"method='{self.http_method}', path='{self.requested_path}', "
            f"ip='{self.source_ip}')>"
        )
