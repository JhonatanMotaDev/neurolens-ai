import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models.eeg_file import EEGFile
from app.models.trained_model import TrainedModel
from app.models.training_session import TrainingSession
from app.schemas.training import TrainingSessionCreate, TrainingSessionRead
from ml.config import FeatureConfig, PreprocessingConfig
from ml.feature_extraction.extractor import extract_features
from ml.training.trainer import save_model_bundle, train_classifier


class TrainingService:
    def __init__(self, db: AsyncSession, settings: Settings):
        self.db = db
        self.settings = settings

    async def create_and_run(self, payload: TrainingSessionCreate) -> TrainingSession:
        session = TrainingSession(
            name=payload.name,
            status="running",
            classifier_type=payload.classifier_type,
            hyperparameters_json=json.dumps(payload.hyperparameters or {}),
            started_at=datetime.now(timezone.utc),
        )
        self.db.add(session)
        await self.db.flush()

        try:
            labeled = await self._get_labeled_files()
            labels = [f.label for f in labeled if f.label]
            unique_labels = set(labels)
            if len(unique_labels) < 2:
                raise ValueError("Need at least 2 different labels for training")
            if len(labeled) < 2:
                raise ValueError("Need at least 2 labeled files for training")

            feature_config = FeatureConfig()
            preprocessing_config = PreprocessingConfig()
            X_list: list[np.ndarray] = []
            y_list: list[str] = []
            subject_ids: list[str | None] = []

            for eeg in labeled:
                if not eeg.label:
                    continue
                features = extract_features(
                    eeg.file_path, feature_config, preprocessing_config
                )
                X_list.append(features)
                y_list.append(eeg.label)
                subject_ids.append(eeg.subject_id)

            X = np.vstack(X_list)
            pipeline, metrics, label_encoder, feat_cfg, preprocessing_cfg = train_classifier(
                X,
                y_list,
                classifier_type=payload.classifier_type,
                hyperparameters=payload.hyperparameters,
                random_state=self.settings.random_state,
                min_samples_per_class=payload.min_samples_per_class,
                subject_ids=subject_ids,
                preprocessing_config=preprocessing_config,
            )

            model_filename = f"model_session_{session.id}_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}.joblib"
            model_path = self.settings.models_dir / model_filename
            save_model_bundle(
                model_path,
                pipeline,
                label_encoder,
                feat_cfg,
                preprocessing_cfg,
                metadata={"session_id": session.id, "metrics": metrics},
            )

            session.status = "completed"
            session.metrics_json = json.dumps(metrics)
            session.n_samples = len(y_list)
            session.n_features = int(X.shape[1])
            session.completed_at = datetime.now(timezone.utc)

            trained_model = TrainedModel(
                training_session_id=session.id,
                name=f"{payload.name}-model",
                version="1.0.0",
                file_path=str(model_path),
                classifier_type=payload.classifier_type,
                metrics_json=json.dumps(metrics),
                feature_config_json=json.dumps(feat_cfg.to_dict()),
                label_classes_json=json.dumps(metrics.get("classes", [])),
                is_active=False,
            )
            self.db.add(trained_model)
            await self.db.flush()
            await self.db.refresh(session)
            return session

        except Exception as e:
            session.status = "failed"
            session.error_message = str(e)
            session.completed_at = datetime.now(timezone.utc)
            await self.db.flush()
            await self.db.refresh(session)
            return session

    async def _get_labeled_files(self) -> list[EEGFile]:
        result = await self.db.execute(
            select(EEGFile).where(EEGFile.label.isnot(None)).order_by(EEGFile.id)
        )
        return list(result.scalars().all())

    async def get_by_id(self, session_id: int) -> TrainingSession:
        result = await self.db.execute(
            select(TrainingSession).where(TrainingSession.id == session_id)
        )
        record = result.scalar_one_or_none()
        if not record:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Training session not found")
        return record

    async def list_sessions(self, page: int = 1, page_size: int = 20) -> tuple[list[TrainingSession], int]:
        from sqlalchemy import func

        total = (
            await self.db.execute(select(func.count()).select_from(TrainingSession))
        ).scalar_one()
        result = await self.db.execute(
            select(TrainingSession)
            .order_by(TrainingSession.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total

    @staticmethod
    def to_read(record: TrainingSession) -> TrainingSessionRead:
        return TrainingSessionRead(
            id=record.id,
            name=record.name,
            status=record.status,
            classifier_type=record.classifier_type,
            hyperparameters=json.loads(record.hyperparameters_json)
            if record.hyperparameters_json
            else None,
            metrics=json.loads(record.metrics_json) if record.metrics_json else None,
            n_samples=record.n_samples,
            n_features=record.n_features,
            error_message=record.error_message,
            started_at=record.started_at,
            completed_at=record.completed_at,
            created_at=record.created_at,
        )
