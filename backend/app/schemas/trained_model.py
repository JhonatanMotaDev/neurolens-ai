from datetime import datetime
from typing import Any

from app.schemas.common import ORMBase


class TrainedModelRead(ORMBase):
    id: int
    training_session_id: int
    name: str
    version: str
    classifier_type: str
    metrics: dict[str, Any] | None = None
    is_active: bool
    created_at: datetime
