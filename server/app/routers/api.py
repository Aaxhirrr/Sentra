from __future__ import annotations

from fastapi import APIRouter
from typing import List

from app.schemas.models import (
    EventModel,
    GraphResponse,
    IOCModel,
    ReportResponse,
    ScaleMetricsModel,
    ScaleRequest,
    StylometryProfile,
    TimelineEntry,
)
from app.services.data_repository import repository
from app.services.scale import scale_harness

router = APIRouter(prefix='/api', tags=['investigation'])


@router.post('/reload')
def reload_data() -> dict:
    repository.load()
    return {'status': 'reloaded', 'events': len(repository.events)}


@router.get('/status')
def status() -> dict:
    return {
        'loaded_at': repository.loaded_at,
        'events': len(repository.events),
        'iocs': len(repository.iocs),
        'timeline_entries': len(repository.timeline),
    }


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


@router.get('/stylometry', response_model=List[StylometryProfile])
def stylometry() -> List[StylometryProfile]:
    return repository.get_stylometry()


@router.post('/scale/start', response_model=ScaleMetricsModel)
def start_scale(request: ScaleRequest) -> ScaleMetricsModel:
    metrics = scale_harness.start(request.rate_per_second)
    return ScaleMetricsModel(**metrics.__dict__)


@router.post('/scale/stop')
def stop_scale() -> dict:
    scale_harness.stop()
    return {'status': 'stopped'}


@router.get('/scale/metrics', response_model=ScaleMetricsModel)
def scale_metrics() -> ScaleMetricsModel:
    metrics = scale_harness.current()
    return ScaleMetricsModel(**metrics.__dict__)
