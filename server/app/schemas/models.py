from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class IOCModel(BaseModel):
    value: str
    type: str
    source: str
    context: Optional[str] = None


class EventModel(BaseModel):
    id: str
    timestamp: datetime
    log_type: str
    host: Optional[str] = None
    user: Optional[str] = None
    process: Optional[str] = None
    command_line: Optional[str] = None
    summary: str
    details: Optional[str] = None
    risk_score: float = 0.0
    severity: str = 'info'
    tactics: List[str] = Field(default_factory=list)
    techniques: List[str] = Field(default_factory=list)
    related_iocs: List[IOCModel] = Field(default_factory=list)


class TimelineEntry(BaseModel):
    id: str
    timestamp: datetime
    title: str
    subtitle: Optional[str] = None
    category: str
    risk_score: float = 0.0
    severity: str = 'info'
    event_ids: List[str] = Field(default_factory=list)


class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    risk_score: float = 0.0
    properties: dict = Field(default_factory=dict)


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    relation: str
    risk_score: float = 0.0
    properties: dict = Field(default_factory=dict)


class GraphResponse(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]


class ReportSection(BaseModel):
    title: str
    body: str


class ReportResponse(BaseModel):
    sections: List[ReportSection]
    timeline: List[TimelineEntry]
    iocs: List[IOCModel]
    recommendations: List[str]
    control_gaps: List[str]

