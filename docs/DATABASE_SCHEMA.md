# Database Schema

SQLite initially; identical SQLAlchemy models migrate to PostgreSQL via Alembic.

## Entity Relationship Diagram

```mermaid
erDiagram
    EEG_FILE ||--o{ PREDICTION : has
    TRAINED_MODEL ||--o{ PREDICTION : produces
    TRAINING_SESSION ||--o{ TRAINED_MODEL : creates

    EEG_FILE {
        int id PK
        string filename
        string original_filename
        string file_path UK
        string file_format
        int file_size_bytes
        string label
        string subject_id
        float sampling_rate_hz
        int n_channels
        float duration_seconds
        text channel_names_json
        text metadata_json
        string uploaded_by
        datetime created_at
        datetime updated_at
    }

    TRAINING_SESSION {
        int id PK
        string name
        string status
        string classifier_type
        text hyperparameters_json
        text metrics_json
        int n_samples
        int n_features
        text error_message
        datetime started_at
        datetime completed_at
        datetime created_at
    }

    TRAINED_MODEL {
        int id PK
        int training_session_id FK
        string name
        string version
        string file_path
        string classifier_type
        text metrics_json
        text feature_config_json
        text label_classes_json
        bool is_active
        datetime created_at
    }

    PREDICTION {
        int id PK
        int eeg_file_id FK
        int trained_model_id FK
        string predicted_label
        float confidence
        text probabilities_json
        datetime created_at
    }
```

## Tables

### `eeg_files`

Stores uploaded EEG recordings and extracted metadata.

| Column | Type | Notes |
|--------|------|-------|
| id | INTEGER PK | Auto-increment |
| filename | VARCHAR(512) | Stored UUID filename |
| original_filename | VARCHAR(512) | User upload name |
| file_path | VARCHAR(1024) UNIQUE | Local disk path |
| file_format | VARCHAR(16) | `edf` or `set` |
| file_size_bytes | INTEGER | |
| label | VARCHAR(128) NULL | Training label (e.g. control, mci) |
| subject_id | VARCHAR(128) NULL | Optional patient ID |
| sampling_rate_hz | FLOAT NULL | From MNE parse |
| n_channels | INTEGER NULL | |
| duration_seconds | FLOAT NULL | |
| channel_names_json | TEXT NULL | JSON array |
| metadata_json | TEXT NULL | Full metadata blob |
| uploaded_by | VARCHAR(128) NULL | Auth user placeholder |
| created_at / updated_at | DATETIME | UTC timestamps |

### `training_sessions`

Tracks each model training run.

| Column | Type | Notes |
|--------|------|-------|
| status | VARCHAR(32) | `pending`, `running`, `completed`, `failed` |
| classifier_type | VARCHAR(64) | random_forest, svm, logistic |
| hyperparameters_json | TEXT | Serialized hyperparams |
| metrics_json | TEXT | accuracy, f1, classification_report |

### `trained_models`

Persisted sklearn pipelines (joblib on disk, metadata in DB).

| Column | Type | Notes |
|--------|------|-------|
| file_path | VARCHAR(1024) | Path to `.joblib` bundle |
| is_active | BOOLEAN | Only one should be active for default inference |
| feature_config_json | TEXT | Versioned feature extraction config |
| label_classes_json | TEXT | Encoded class names |

### `predictions`

Inference results linked to EEG file and model.

| Column | Type | Notes |
|--------|------|-------|
| predicted_label | VARCHAR(128) | Top class |
| confidence | FLOAT | Max probability |
| probabilities_json | TEXT | Per-class scores |

## PostgreSQL Notes

- Replace `sqlite+aiosqlite` with `postgresql+asyncpg`
- Add indexes on `eeg_files.label`, `predictions.created_at`
- Use `JSONB` instead of `TEXT` for JSON columns (optional optimization)
- Enable connection pooling (PgBouncer) in production
