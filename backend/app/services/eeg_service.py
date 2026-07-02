import json
from pathlib import Path

import aiofiles
from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models.eeg_file import EEGFile
from app.schemas.eeg import EEGFileRead, EEGMetadataVisualization
from app.utils.file_utils import generate_storage_filename, validate_extension
from ml.preprocessing.loader import extract_metadata, load_eeg_raw
from ml.preprocessing.pipeline import get_channel_statistics, preprocess_raw


class EEGService:
    def __init__(self, db: AsyncSession, settings: Settings):
        self.db = db
        self.settings = settings

    async def upload(
        self,
        file: UploadFile,
        *,
        label: str | None = None,
        subject_id: str | None = None,
        uploaded_by: str | None = None,
    ) -> EEGFile:
        if not file.filename:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Filename is required")

        try:
            file_format = validate_extension(
                file.filename, self.settings.allowed_eeg_extensions
            )
        except ValueError as e:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e)) from e

        content = await file.read()
        if len(content) > self.settings.max_upload_bytes:
            raise HTTPException(
                status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                f"File exceeds {self.settings.max_upload_size_mb}MB limit",
            )

        stored_name = generate_storage_filename(file.filename)
        dest_path = self.settings.eeg_upload_dir / stored_name

        async with aiofiles.open(dest_path, "wb") as f:
            await f.write(content)

        metadata: dict = {}
        try:
            raw = load_eeg_raw(dest_path)
            raw = preprocess_raw(raw)
            metadata = extract_metadata(raw)
            channel_stats = get_channel_statistics(raw)
            metadata["channel_stats_preview"] = channel_stats[:8]
        except Exception as e:
            dest_path.unlink(missing_ok=True)
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                f"Failed to parse EEG file: {e}",
            ) from e

        record = EEGFile(
            filename=stored_name,
            original_filename=file.filename,
            file_path=str(dest_path),
            file_format=file_format,
            file_size_bytes=len(content),
            label=label,
            subject_id=subject_id,
            sampling_rate_hz=metadata.get("sampling_rate_hz"),
            n_channels=metadata.get("n_channels"),
            duration_seconds=metadata.get("duration_seconds"),
            channel_names_json=json.dumps(metadata.get("channel_names", [])),
            metadata_json=json.dumps(metadata),
            uploaded_by=uploaded_by,
        )
        self.db.add(record)
        await self.db.flush()
        await self.db.refresh(record)
        return record

    async def get_by_id(self, eeg_id: int) -> EEGFile:
        result = await self.db.execute(select(EEGFile).where(EEGFile.id == eeg_id))
        record = result.scalar_one_or_none()
        if not record:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "EEG file not found")
        return record

    async def list_files(
        self, *, page: int = 1, page_size: int = 20, label: str | None = None
    ) -> tuple[list[EEGFile], int]:
        query = select(EEGFile)
        count_query = select(func.count()).select_from(EEGFile)
        if label:
            query = query.where(EEGFile.label == label)
            count_query = count_query.where(EEGFile.label == label)
        query = query.order_by(EEGFile.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)

        total = (await self.db.execute(count_query)).scalar_one()
        items = (await self.db.execute(query)).scalars().all()
        return list(items), total

    async def update_label(self, eeg_id: int, label: str) -> EEGFile:
        record = await self.get_by_id(eeg_id)
        record.label = label
        await self.db.flush()
        await self.db.refresh(record)
        return record

    async def delete(self, eeg_id: int) -> None:
        record = await self.get_by_id(eeg_id)
        Path(record.file_path).unlink(missing_ok=True)
        await self.db.delete(record)

    async def get_metadata_viz(self, eeg_id: int) -> EEGMetadataVisualization:
        record = await self.get_by_id(eeg_id)
        channel_names = json.loads(record.channel_names_json or "[]")
        metadata = json.loads(record.metadata_json or "{}")
        channel_stats = metadata.get("channel_stats_preview", [])

        if not channel_stats and Path(record.file_path).exists():
            raw = load_eeg_raw(record.file_path)
            raw = preprocess_raw(raw)
            channel_stats = get_channel_statistics(raw)

        return EEGMetadataVisualization(
            eeg_file_id=record.id,
            sampling_rate_hz=record.sampling_rate_hz,
            n_channels=record.n_channels,
            duration_seconds=record.duration_seconds,
            channel_names=channel_names,
            channel_stats=channel_stats,
        )

    @staticmethod
    def to_read(record: EEGFile) -> EEGFileRead:
        channel_names = json.loads(record.channel_names_json) if record.channel_names_json else None
        metadata = json.loads(record.metadata_json) if record.metadata_json else None
        return EEGFileRead(
            id=record.id,
            filename=record.filename,
            original_filename=record.original_filename,
            file_format=record.file_format,
            file_size_bytes=record.file_size_bytes,
            label=record.label,
            subject_id=record.subject_id,
            sampling_rate_hz=record.sampling_rate_hz,
            n_channels=record.n_channels,
            duration_seconds=record.duration_seconds,
            channel_names=channel_names,
            metadata=metadata,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
