from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.eeg_file import EEGFile
    from app.models.trained_model import TrainedModel


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    eeg_file_id: Mapped[int] = mapped_column(
        ForeignKey("eeg_files.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trained_model_id: Mapped[int] = mapped_column(
        ForeignKey("trained_models.id", ondelete="SET NULL"), nullable=True
    )
    predicted_label: Mapped[str] = mapped_column(String(128), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    probabilities_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    eeg_file: Mapped["EEGFile"] = relationship("EEGFile", back_populates="predictions")
    trained_model: Mapped["TrainedModel | None"] = relationship(
        "TrainedModel", back_populates="predictions"
    )
