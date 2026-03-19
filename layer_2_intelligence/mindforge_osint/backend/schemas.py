from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class LocationData(BaseModel):
    lat: Optional[float] = None
    lon: Optional[float] = None
    name: Optional[str] = None


class EventNodeData(BaseModel):
    title: str
    summary: Optional[str] = None
    timestamp: Optional[datetime] = None
    location: Optional[LocationData] = None
    links: List[str] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    videos: List[str] = Field(default_factory=list)
    audio: List[str] = Field(default_factory=list)
    files: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class EventNodeCreate(BaseModel):
    id: str
    position: Dict[str, float]  # {x: float, y: float}
    data: EventNodeData


class EventNodeUpdate(BaseModel):
    position: Optional[Dict[str, float]] = None
    data: Optional[EventNodeData] = None


class EventNodeResponse(BaseModel):
    id: str
    position: Dict[str, float]
    data: EventNodeData
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GraphPayload(BaseModel):
    nodes: List[Dict[str, Any]] = Field(default_factory=list)
    edges: List[Dict[str, Any]] = Field(default_factory=list)


class GraphBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    graph: GraphPayload


class GraphCreate(GraphBase):
    pass


class GraphUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    graph: Optional[GraphPayload] = None


class GraphSummary(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GraphDetail(GraphSummary):
    graph: GraphPayload