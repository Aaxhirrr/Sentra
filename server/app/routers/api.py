from __future__ import annotations

from fastapi import APIRouter, HTTPException
from typing import Dict, List

from app.schemas.models import (
    EventModel,
    GraphResponse,
    IOCModel,
    ReportResponse,
    TimelineEntry,
)
from app.services.data_repository import repository

router = APIRouter(prefix='/api', tags=['investigation'])


@router.post('/reload')
def reload_data() -> dict:
    try:
        repository.load()
        return {'status': 'reloaded', 'events': len(repository.events)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reload data: {e}")


@router.get('/status')
def status() -> dict:
    return repository.get_status()


@router.get('/events', response_model=List[EventModel])
def events() -> List[EventModel]:
    return repository.get_events()


@router.get('/timeline', response_model=List[TimelineEntry])
def timeline() -> List[TimelineEntry]:
    return repository.get_timeline()


@router.get('/graph', response_model=GraphResponse)
def graph() -> GraphResponse:
    return repository.get_graph()


@router.get('/iocs', response_model=List[IOCModel])
def iocs() -> List[IOCModel]:
    return repository.get_iocs()


@router.get('/report', response_model=ReportResponse)
def report() -> ReportResponse:
    return repository.generate_report()

