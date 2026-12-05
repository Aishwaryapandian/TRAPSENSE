
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class DecoyInteractionRead(BaseModel):
    """Schema for serialized decoy interactions."""

    id: int
    decoy_id: str
    timestamp: datetime
    source_ip: str
    source_port: Optional[int] = None
    http_method: str
    requested_path: str
    query_params: Optional[str] = None
    user_agent: Optional[str] = None
    request_metadata: Dict[str, Any] = Field(default_factory=dict)
    response_status: int

    model_config = ConfigDict(from_attributes=True)


class DecoyInteractionListResponse(BaseModel):
    """Paginated history of recorded decoy interactions."""

    total: int
    items: List[DecoyInteractionRead]
    limit: int
    offset: int


class DecoyStartRequest(BaseModel):
    """Configuration for launching the local HTTP decoy."""

    host: str = Field(
        default="127.0.0.1",
        description="Local-only binding address",
    )
    port: int = Field(
        default=8080,
        ge=1024,
        le=65535,
        description="Port for the decoy listener",
    )
    decoy_id: str = Field(
        default="http-decoy-primary",
        description="Identifier tag for the decoy instance",
    )


class DecoyStatusResponse(BaseModel):
    """Runtime status of the local decoy service."""

    decoy_id: str
    host: str
    port: int
    is_running: bool
    total_recorded_interactions: int


class PublicDecoyStatusResponse(BaseModel):
    """Status of the publicly mounted HTTP decoy."""

    decoy_id: str
    public_url: str
    is_running: bool
    total_recorded_interactions: int
    deployment_type: str = "ASGI mounted public endpoint"
