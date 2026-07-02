from datetime import datetime
from typing import Any

from pydantic import Field

from app.schemas.common import ORMBase


class TrainingSessionCreate(ORMBase):
    name: str = Field(..., min_length=1, max_length=256)
    classifier_type: str = Field(default="random_forest")
    hyperparameters: dict[str, Any] | None = None
    min_samples_per_class: int = Field(default=1, ge=1)


class TrainingSessionRead(ORMBase):
    id: int
    name: str
    status: str
    classifier_type: str
    hyperparameters: dict[str, Any] | None = None
    metrics: dict[str, Any] | None = None
    n_samples: int | None
    n_features: int | None
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
