from fastapi import APIRouter

from app.routers import eeg, health, models, predictions, training

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(eeg.router, prefix="/eeg", tags=["eeg"])
api_router.include_router(training.router, prefix="/training", tags=["training"])
api_router.include_router(models.router, prefix="/models", tags=["models"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
