"""Pydantic schemas for the Attacker Behavior Analysis subsystem."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class AttackerBehaviorProfileRead(BaseModel):
    """Serialisation schema for a single attacker behavior profile."""

    id: int
    source_ip: str
    first_seen: datetime
    last_seen: datetime
    total_requests: int
    unique_paths: int
    duration_seconds: float
    request_frequency_per_min: float
    sensitive_path_attempts: int
    repetition_ratio: float
    classified_categories: List[str] = Field(default_factory=list)
    classification_details: Dict[str, Any] = Field(default_factory=dict)
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AttackerBehaviorProfileListResponse(BaseModel):
    """Paginated list of attacker behavior profiles."""

    total: int
    items: List[AttackerBehaviorProfileRead]
    limit: int
    offset: int


class AnalysisRunResponse(BaseModel):
    """Summary returned after triggering a full analysis run."""

    source_ips_processed: int
    profiles_created: int
    profiles_updated: int
