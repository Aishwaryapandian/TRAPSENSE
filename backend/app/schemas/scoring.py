
"""Pydantic schemas for deception engagement scoring."""

from typing import Dict

from pydantic import BaseModel, Field


class ScoringResponse(BaseModel):
    source_ip: str
    score: float = Field(ge=0, le=100)
    components: Dict[str, float]
    interpretation: str
    metric_note: str
