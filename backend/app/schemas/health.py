from datetime import datetime
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema for service health verification responses."""

    status: str = Field(..., description="Service status", examples=["ok"])
    service: str = Field(..., description="Service name", examples=["trapsense-backend"])
    version: str = Field(..., description="Semantic version string", examples=["0.1.0"])
    environment: str = Field(..., description="Current deployment environment", examples=["development"])
    timestamp: datetime = Field(..., description="Current UTC timestamp of response generation")
