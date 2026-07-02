# Architecture Overview

## Layered Backend

```
┌─────────────────────────────────────────┐
│  Routers (HTTP)                         │
│  eeg | training | models | predictions  │
├─────────────────────────────────────────┤
│  Services (business logic)              │
│  EEGService | TrainingService | ...     │
├─────────────────────────────────────────┤
│  Models + Schemas (SQLAlchemy + Pydantic)│
├─────────────────────────────────────────┤
│  ML Pipeline (ml/)                      │
│  preprocessing → features → train/infer │
├─────────────────────────────────────────┤
│  Storage (local files) + Database       │
└─────────────────────────────────────────┘
```

## ML Pipeline Modules

| Module | Responsibility |
|--------|----------------|
| `ml/preprocessing` | Load EDF/SET, filter, notch, rereference |
| `ml/feature_extraction` | Band power, channel statistics |
| `ml/training` | sklearn pipeline, metrics, joblib export |
| `ml/inference` | Load bundle, predict, probabilities |

Feature config is serialized with each model so inference uses identical extraction.

## Frontend Pages

| Route | Feature |
|-------|---------|
| `/` | Dashboard stats |
| `/upload` | EEG file upload |
| `/datasets` | Label management + metadata table |
| `/training` | Train models, activate, history |
| `/predictions` | Inference + confidence display |

## Deployment Topology (Future)

```
[Browser] → [CDN/Nginx] → [Next.js]
                ↓
           [FastAPI] → [PostgreSQL]
                ↓
           [S3/MinIO]  (EEG + models)
                ↓
           [Redis] → [Celery workers] (training)
```

## Auth Integration Point

`app/core/dependencies.py` exposes `optional_auth_user_id`. When `AUTH_ENABLED=true`, replace with JWT validation middleware and propagate `user_id` to services for row-level filtering.
