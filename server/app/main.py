from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.api import router as api_router
from app.services.data_repository import repository

app = FastAPI(title='WidgetCo Incident WarRoom API', version='0.1.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(api_router)


@app.on_event('startup')
async def startup_event() -> None:
    repository.load()


@app.get('/')
def root() -> dict:
    return {
        'message': 'WidgetCo Incident WarRoom API',
        'events': len(repository.events),
        'iocs': len(repository.iocs),
    }
