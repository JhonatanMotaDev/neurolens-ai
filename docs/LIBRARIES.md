# Recommended Libraries

## Backend (Python)

| Library | Purpose |
|---------|---------|
| **FastAPI** | Async REST API framework |
| **Uvicorn** | ASGI server |
| **SQLAlchemy 2.0** | ORM (SQLite → PostgreSQL) |
| **Alembic** | Database migrations |
| **Pydantic v2** | Request/response validation |
| **aiosqlite** | Async SQLite driver |
| **asyncpg** | Async PostgreSQL (production) |
| **MNE-Python** | EEG/MEG I/O and preprocessing |
| **NumPy / SciPy** | Numerical computing |
| **scikit-learn** | Classical ML classifiers |
| **joblib** | Model serialization |
| **pandas** | Tabular data for reports |
| **aiofiles** | Async file I/O for uploads |

### Future additions

| Library | When to add |
|---------|-------------|
| **Celery + Redis** | Background training jobs |
| **MLflow** | Experiment tracking |
| **PyTorch + braindecode** | Deep learning on EEG |
| **python-jose / PyJWT** | Authentication |
| **boto3 / aioboto3** | S3 storage |
| **httpx** | External API clients |
| **pytest + pytest-asyncio** | Testing |

## Frontend (TypeScript)

| Library | Purpose |
|---------|---------|
| **Next.js 15** | React framework (App Router) |
| **TailwindCSS** | Utility-first styling |
| **TypeScript** | Type safety |
| **clsx** | Conditional class names |

### Future additions

| Library | When to add |
|---------|-------------|
| **TanStack Query** | Server state / caching |
| **Zustand** | Client state |
| **Recharts / Plotly.js** | EEG visualizations |
| **react-dropzone** | Drag-and-drop uploads |
| **next-auth** | Authentication |
| **zod** | Client-side validation |

## DevOps

| Tool | Purpose |
|------|---------|
| **Docker / Compose** | Local + deployment containers |
| **GitHub Actions** | CI/CD |
| **PostgreSQL 16** | Production database |
| **MinIO** | S3-compatible local storage |
| **Nginx / Traefik** | Reverse proxy + TLS |

## Why MNE?

MNE is the de-facto standard for EEG analysis in research and clinical tooling. It supports EDF, EEGLAB (.set), filtering, referencing, and integrates with scikit-learn pipelines for classical ML MVPs before investing in deep learning.
