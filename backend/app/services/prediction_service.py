import json
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.prediction import Prediction
from app.schemas.prediction import PredictionRead
from app.services.eeg_service import EEGService
from app.services.model_service import ModelService
from ml.inference.predictor import predict_from_file


class PredictionService:
    def __init__(self, db, settings):
        self.db = db
        self.settings = settings

    async def run_inference(
        self, *, eeg_file_id: int, trained_model_id: int | None = None
    ) -> Prediction:
        eeg_service = EEGService(self.db, self.settings)
        model_service = ModelService(self.db)

        eeg = await eeg_service.get_by_id(eeg_file_id)
        if trained_model_id:
            model = await model_service.get_by_id(trained_model_id)
        else:
            model = await model_service.get_active()
            if not model:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    "No active model. Train a model and activate it, or specify trained_model_id.",
                )

        if not Path(model.file_path).exists():
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Model file missing on disk")

        result = predict_from_file(model.file_path, eeg.file_path)

        prediction = Prediction(
            eeg_file_id=eeg.id,
            trained_model_id=model.id,
            predicted_label=result["predicted_label"],
            confidence=result["confidence"],
            probabilities_json=json.dumps(result.get("probabilities", {})),
        )
        self.db.add(prediction)
        await self.db.flush()
        await self.db.refresh(prediction)
        return prediction

    async def list_predictions(
        self, *, page: int = 1, page_size: int = 20, eeg_file_id: int | None = None
    ) -> tuple[list[Prediction], int]:
        query = select(Prediction)
        count_query = select(func.count()).select_from(Prediction)
        if eeg_file_id:
            query = query.where(Prediction.eeg_file_id == eeg_file_id)
            count_query = count_query.where(Prediction.eeg_file_id == eeg_file_id)
        query = query.order_by(Prediction.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)

        total = (await self.db.execute(count_query)).scalar_one()
        items = (await self.db.execute(query)).scalars().all()
        return list(items), total

    @staticmethod
    def to_read(record: Prediction) -> PredictionRead:
        return PredictionRead(
            id=record.id,
            eeg_file_id=record.eeg_file_id,
            trained_model_id=record.trained_model_id,
            predicted_label=record.predicted_label,
            confidence=record.confidence,
            probabilities=json.loads(record.probabilities_json)
            if record.probabilities_json
            else None,
            created_at=record.created_at,
        )
