# API Endpoint Structure

Base URL: `/api/v1`

## Health

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Service health + DB connectivity |

## EEG Files

| Method | Path | Description |
|--------|------|-------------|
| POST | `/eeg` | Upload EEG file (multipart: `file`, optional `label`, `subject_id`) |
| GET | `/eeg` | List EEG files (paginated, optional `label` filter) |
| GET | `/eeg/{eeg_id}` | Get EEG file details |
| PATCH | `/eeg/{eeg_id}/label` | Assign/update label |
| GET | `/eeg/{eeg_id}/metadata` | Channel statistics for visualization |
| DELETE | `/eeg/{eeg_id}` | Delete file + DB record |

## Training

| Method | Path | Description |
|--------|------|-------------|
| POST | `/training` | Start training session on labeled files |
| GET | `/training` | List training sessions (paginated) |
| GET | `/training/{session_id}` | Get session status and metrics |

### POST `/training` body

```json
{
  "name": "baseline-v1",
  "classifier_type": "random_forest",
  "hyperparameters": { "n_estimators": 100 },
  "min_samples_per_class": 2
}
```

Notes:
- `min_samples_per_class` is enforced before training starts.
- When every labeled recording has a `subject_id`, the backend uses a subject-aware split to reduce leakage.
- The saved model bundle stores the preprocessing parameters used during training so inference uses the same settings.

## Models

| Method | Path | Description |
|--------|------|-------------|
| GET | `/models` | List all trained models |
| GET | `/models/active` | Get currently active model |
| GET | `/models/{model_id}` | Get model details |
| POST | `/models/{model_id}/activate` | Set model as active for inference |

## Predictions

| Method | Path | Description |
|--------|------|-------------|
| POST | `/predictions/infer` | Run inference on an EEG file |
| GET | `/predictions` | List predictions (paginated, optional `eeg_file_id`) |

### POST `/predictions/infer` body

```json
{
  "eeg_file_id": 1,
  "trained_model_id": null
}
```

If `trained_model_id` is omitted, the active model is used.

## Auth (Future)

| Header | Purpose |
|--------|---------|
| `Authorization: Bearer <token>` | JWT (when `AUTH_ENABLED=true`) |
| `X-User-Id` | Dev placeholder while auth is disabled |

## Response Conventions

- `201` — Created (upload, training, prediction)
- `400` — Validation / business rule errors
- `404` — Resource not found
- `413` — File too large
- `422` — EEG parse failure

Paginated responses:

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 20
}
```
