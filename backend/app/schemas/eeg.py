from datetime import datetime

from pydantic import Field

from app.schemas.common import ORMBase


class EEGFileCreate(ORMBase):
    subject_id: str | None = None


class EEGFileLabelUpdate(ORMBase):
    label: str = Field(..., min_length=1, max_length=128)


class EEGFileSummary(ORMBase):
    id: int
    original_filename: str
    file_format: str
    label: str | None
    sampling_rate_hz: float | None
    n_channels: int | None
    duration_seconds: float | None
    created_at: datetime


class EEGFileRead(EEGFileSummary):
    filename: str
    file_size_bytes: int
    subject_id: str | None
    channel_names: list[str] | None = None
    metadata: dict | None = None
    updated_at: datetime


class EEGMetadataVisualization(ORMBase):
    eeg_file_id: int
    sampling_rate_hz: float | None
    n_channels: int | None
    duration_seconds: float | None
    channel_names: list[str]
    channel_stats: list[dict]
