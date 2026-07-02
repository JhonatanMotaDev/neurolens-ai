from fastapi import APIRouter

from app.core.dependencies import DbSession
from app.schemas.trained_model import TrainedModelRead
from app.services.model_service import ModelService

router = APIRouter()


@router.get("", response_model=list[TrainedModelRead])
async def list_models(db: DbSession) -> list[TrainedModelRead]:
    service = ModelService(db)
    models = await service.list_models()
    return [service.to_read(m) for m in models]


@router.get("/active", response_model=TrainedModelRead | None)
async def get_active_model(db: DbSession) -> TrainedModelRead | None:
    service = ModelService(db)
    model = await service.get_active()
    return service.to_read(model) if model else None


@router.get("/{model_id}", response_model=TrainedModelRead)
async def get_model(db: DbSession, model_id: int) -> TrainedModelRead:
    service = ModelService(db)
    return service.to_read(await service.get_by_id(model_id))


@router.post("/{model_id}/activate", response_model=TrainedModelRead)
async def activate_model(db: DbSession, model_id: int) -> TrainedModelRead:
    service = ModelService(db)
    return service.to_read(await service.activate(model_id))
