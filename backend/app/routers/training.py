from fastapi import APIRouter, Query

from app.core.dependencies import AppSettings, DbSession
from app.schemas.common import PaginatedResponse
from app.schemas.training import TrainingSessionCreate, TrainingSessionRead
from app.services.training_service import TrainingService

router = APIRouter()


@router.post("", response_model=TrainingSessionRead, status_code=201)
async def start_training(
    db: DbSession,
    settings: AppSettings,
    payload: TrainingSessionCreate,
) -> TrainingSessionRead:
    service = TrainingService(db, settings)
    session = await service.create_and_run(payload)
    return service.to_read(session)


@router.get("", response_model=PaginatedResponse[TrainingSessionRead])
async def list_training_sessions(
    db: DbSession,
    settings: AppSettings,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> PaginatedResponse[TrainingSessionRead]:
    service = TrainingService(db, settings)
    items, total = await service.list_sessions(page=page, page_size=page_size)
    return PaginatedResponse(
        items=[service.to_read(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{session_id}", response_model=TrainingSessionRead)
async def get_training_session(
    db: DbSession, settings: AppSettings, session_id: int
) -> TrainingSessionRead:
    service = TrainingService(db, settings)
    session = await service.get_by_id(session_id)
    return service.to_read(session)
