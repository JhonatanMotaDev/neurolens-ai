from datetime import datetime
from typing import Any

from pydantic import Field

from app.schemas.common import ORMBase


class PredictionCreate(ORMBase):
    eeg_file_id: int
    trained_model_id: int | None = None  # uses active model if omitted


class PredictionRead(ORMBase):
    id: int
    eeg_file_id: int
    trained_model_id: int | None
    predicted_label: str
    confidence: float
    probabilities: dict[str, float] | None = None
    created_at: datetime


class InferenceRequest(ORMBase):
    eeg_file_id: int = Field(..., description="EEG file to run inference on")
    trained_model_id: int | None = Field(
        default=None, description="Model ID; defaults to active model"
    )
