"""
PhishGuard AI - Main FastAPI Application
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
from loguru import logger
from api.routes import router
from database.db import init_db, close_db
from models.ensemble_model import EnsembleDetector
from models.adaptive_learner import AdaptiveLearner

ensemble_model = None
adaptive_learner = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global ensemble_model, adaptive_learner
    logger.info("🚀 Starting PhishGuard AI...")
    await init_db()
    logger.info("📦 Loading ML models...")
    ensemble_model = EnsembleDetector()
    ensemble_model.load_models()
    adaptive_learner = AdaptiveLearner()
    adaptive_learner.initialize()
    logger.info("✅ PhishGuard AI is ready!")
    yield
    logger.info("🛑 Shutting down PhishGuard AI...")
    await close_db()

app = FastAPI(title="PhishGuard AI", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "🛡️ PhishGuard AI - Adaptive Multi-Modal Phishing Detection", "version": "1.0.0", "status": "operational"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "models_loaded": ensemble_model is not None}

@app.post("/api/v1/feedback")
async def submit_feedback(feedback_data: dict):
    if adaptive_learner is None:
        raise HTTPException(status_code=503, detail="Adaptive learner not ready")
    result = adaptive_learner.process_feedback(feedback_data)
    return {"status": "success", "message": "Feedback processed", "result": result}

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
