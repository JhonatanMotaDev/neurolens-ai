import json

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trained_model import TrainedModel
from app.schemas.trained_model import TrainedModelRead


class ModelService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_models(self) -> list[TrainedModel]:
        result = await self.db.execute(
            select(TrainedModel).order_by(TrainedModel.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, model_id: int) -> TrainedModel:
        result = await self.db.execute(
            select(TrainedModel).where(TrainedModel.id == model_id)
        )
        record = result.scalar_one_or_none()
        if not record:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Model not found")
        return record

    async def get_active(self) -> TrainedModel | None:
        result = await self.db.execute(
            select(TrainedModel).where(TrainedModel.is_active.is_(True)).limit(1)
        )
        return result.scalar_one_or_none()

    async def activate(self, model_id: int) -> TrainedModel:
        await self.db.execute(update(TrainedModel).values(is_active=False))
        record = await self.get_by_id(model_id)
        record.is_active = True
        await self.db.flush()
        await self.db.refresh(record)
        return record

    @staticmethod
    def to_read(record: TrainedModel) -> TrainedModelRead:
        return TrainedModelRead(
            id=record.id,
            training_session_id=record.training_session_id,
            name=record.name,
            version=record.version,
            classifier_type=record.classifier_type,
            metrics=json.loads(record.metrics_json) if record.metrics_json else None,
            is_active=record.is_active,
            created_at=record.created_at,
        )
