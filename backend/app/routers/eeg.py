from fastapi import APIRouter, File, Form, Query, UploadFile

from app.core.dependencies import AppSettings, DbSession, OptionalUserId
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.eeg import EEGFileLabelUpdate, EEGFileRead, EEGFileSummary, EEGMetadataVisualization
from app.services.eeg_service import EEGService

router = APIRouter()


@router.post("", response_model=EEGFileRead, status_code=201)
async def upload_eeg(
    db: DbSession,
    settings: AppSettings,
    user_id: OptionalUserId,
    file: UploadFile = File(...),
    label: str | None = Form(default=None),
    subject_id: str | None = Form(default=None),
) -> EEGFileRead:
    service = EEGService(db, settings)
    record = await service.upload(
        file, label=label, subject_id=subject_id, uploaded_by=user_id
    )
    return service.to_read(record)


@router.get("", response_model=PaginatedResponse[EEGFileSummary])
async def list_eeg_files(
    db: DbSession,
    settings: AppSettings,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    label: str | None = None,
) -> PaginatedResponse[EEGFileSummary]:
    service = EEGService(db, settings)
    items, total = await service.list_files(page=page, page_size=page_size, label=label)
    return PaginatedResponse(
        items=[
            EEGFileSummary(
                id=i.id,
                original_filename=i.original_filename,
                file_format=i.file_format,
                label=i.label,
                sampling_rate_hz=i.sampling_rate_hz,
                n_channels=i.n_channels,
                duration_seconds=i.duration_seconds,
                created_at=i.created_at,
            )
            for i in items
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{eeg_id}", response_model=EEGFileRead)
async def get_eeg_file(db: DbSession, settings: AppSettings, eeg_id: int) -> EEGFileRead:
    service = EEGService(db, settings)
    record = await service.get_by_id(eeg_id)
    return service.to_read(record)


@router.patch("/{eeg_id}/label", response_model=EEGFileRead)
async def update_eeg_label(
    db: DbSession,
    settings: AppSettings,
    eeg_id: int,
    payload: EEGFileLabelUpdate,
) -> EEGFileRead:
    service = EEGService(db, settings)
    record = await service.update_label(eeg_id, payload.label)
    return service.to_read(record)


@router.get("/{eeg_id}/metadata", response_model=EEGMetadataVisualization)
async def get_eeg_metadata(
    db: DbSession, settings: AppSettings, eeg_id: int
) -> EEGMetadataVisualization:
    service = EEGService(db, settings)
    return await service.get_metadata_viz(eeg_id)


@router.delete("/{eeg_id}", response_model=MessageResponse)
async def delete_eeg_file(db: DbSession, settings: AppSettings, eeg_id: int) -> MessageResponse:
    service = EEGService(db, settings)
    await service.delete(eeg_id)
    return MessageResponse(message="EEG file deleted")
