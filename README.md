# NeuroLens

AI-powered EEG analysis platform for early neurodegenerative disease screening.

## Architecture

```
neurolens-ai/
├── backend/          # FastAPI + SQLAlchemy + ML pipeline
│   ├── app/          # API layer (routers, services, models, schemas)
│   └── ml/           # ML modules (preprocessing, features, training, inference)
├── frontend/         # Next.js + TailwindCSS dashboard
├── docs/             # Schema, roadmap, API reference
└── docker-compose.yml
```

## Quick Start (Local)

### Backend

```bash
cd backend
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

Dashboard: http://localhost:3000

### Docker

```bash
docker compose up --build
```

## MVP Workflow

1. **Upload** EEG files (`.edf`, `.set`) via UI or `POST /api/v1/eeg`
2. **Label** recordings in the Datasets view
3. **Train** a model (`POST /api/v1/training`) — requires ≥2 labeled samples per class
4. **Activate** the best model (`POST /api/v1/models/{id}/activate`)
5. **Predict** on new files (`POST /api/v1/predictions/infer`)

## PostgreSQL Migration

Set `DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/neurolens` and run Alembic migrations.

## Documentation

- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Endpoints](docs/API_ENDPOINTS.md)
- [Development Roadmap](docs/ROADMAP.md)
- [Recommended Libraries](docs/LIBRARIES.md)

## License

Proprietary — NeuroLens MVP
