from fastapi import APIRouter, Query

from app.core.dependencies import AppSettings, DbSession
from app.schemas.common import PaginatedResponse
from app.schemas.prediction import InferenceRequest, PredictionRead
from app.services.prediction_service import PredictionService

router = APIRouter()


@router.post("/infer", response_model=PredictionRead, status_code=201)
async def run_inference(
    db: DbSession,
    settings: AppSettings,
    payload: InferenceRequest,
) -> PredictionRead:
    service = PredictionService(db, settings)
    prediction = await service.run_inference(
        eeg_file_id=payload.eeg_file_id,
        trained_model_id=payload.trained_model_id,
    )
    return service.to_read(prediction)


@router.get("", response_model=PaginatedResponse[PredictionRead])
async def list_predictions(
    db: DbSession,
    settings: AppSettings,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    eeg_file_id: int | None = None,
) -> PaginatedResponse[PredictionRead]:
    service = PredictionService(db, settings)
    items, total = await service.list_predictions(
        page=page, page_size=page_size, eeg_file_id=eeg_file_id
    )
    return PaginatedResponse(
        items=[service.to_read(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )
