from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.prediction import Prediction
    from app.models.training_session import TrainingSession


class TrainedModel(Base):
    __tablename__ = "trained_models"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    training_session_id: Mapped[int] = mapped_column(
        ForeignKey("training_sessions.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    version: Mapped[str] = mapped_column(String(64), nullable=False, default="1.0.0")
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    classifier_type: Mapped[str] = mapped_column(String(64), nullable=False)
    metrics_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    feature_config_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    label_classes_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    training_session: Mapped["TrainingSession"] = relationship(
        "TrainingSession", back_populates="trained_models"
    )
    predictions: Mapped[list["Prediction"]] = relationship(
        "Prediction", back_populates="trained_model"
    )
