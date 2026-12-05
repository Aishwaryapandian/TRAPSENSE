from datetime import datetime, timezone
from typing import Any, Dict, List
from sqlalchemy import DateTime, Float, Integer, String, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class AttackerBehaviorProfile(Base):
    """Database model for analyzed attacker behavior profiles based on real decoy telemetry."""

    __tablename__ = "attacker_behavior_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_ip: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    first_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    total_requests: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    unique_paths: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    request_frequency_per_min: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    sensitive_path_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    repetition_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    classified_categories: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    classification_details: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<AttackerBehaviorProfile(ip='{self.source_ip}', "
            f"requests={self.total_requests}, categories={self.classified_categories})>"
        )
