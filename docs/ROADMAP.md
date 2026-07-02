# Development Roadmap

## Phase 1 — MVP (Current)

- [x] Project scaffolding (FastAPI, Next.js, Docker)
- [x] EEG upload (.edf, .set) with local storage
- [x] Label assignment and dataset management
- [x] Modular ML pipeline (preprocess → features → train → infer)
- [x] Model persistence (joblib) and activation
- [x] Inference with confidence scores
- [x] Basic metadata visualization (channel stats)
- [x] Dashboard UI

## Phase 2 — Data & ML Quality

- [ ] Background training jobs (Celery / ARQ + Redis)
- [ ] Train/validation split UI and model comparison
- [ ] Advanced features (connectivity, entropy, time-frequency)
- [ ] EEG time-series plots (MNE topomaps, PSD)
- [ ] Model versioning and experiment tracking (MLflow)
- [ ] Data augmentation and class imbalance handling
- [ ] Unit + integration tests for ML pipeline

## Phase 3 — Production Hardening

- [ ] PostgreSQL migration + Alembic autogenerate
- [ ] JWT authentication (OAuth2 / Keycloak)
- [ ] Role-based access (clinician, researcher, admin)
- [ ] S3-compatible object storage (MinIO → AWS S3)
- [ ] API rate limiting and request validation hardening
- [ ] Structured logging (JSON) + OpenTelemetry
- [ ] CI/CD (GitHub Actions): lint, test, Docker publish
- [ ] Kubernetes manifests (Helm)

## Phase 4 — Clinical & Scale

- [ ] HIPAA/GDPR compliance review
- [ ] Audit logs for data access and predictions
- [ ] Batch inference API
- [ ] Multi-tenant organization support
- [ ] GPU training option (PyTorch / EEG deep models)
- [ ] FHIR integration for EHR systems
- [ ] Regulatory documentation (SaMD pathway planning)

## Suggested Sprint Order (Next 2 Weeks)

| Week | Focus |
|------|-------|
| 1 | Sample dataset, end-to-end demo, pytest coverage |
| 2 | Background training, PostgreSQL switch, auth stub → JWT |
