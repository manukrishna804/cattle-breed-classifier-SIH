from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
import os
from pathlib import Path
import logging

from routers import predict, feedback, stats, admin
from database import init_db
from models.model_manager import ModelManager
from services.retraining_service import RetrainingService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Indian Cattle Breed Classifier",
    description="AI-powered classification system for Indian cattle and buffalo breeds with incremental learning",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
@app.on_event("startup")
async def startup_event():
    await init_db()
    # Initialize model manager
    app.state.model_manager = ModelManager()
    await app.state.model_manager.load_model()
    # Initialize retraining service
    app.state.retraining_service = RetrainingService()
    logger.info("Application startup complete")

# Include routers
app.include_router(predict.router, prefix="/api", tags=["prediction"])
app.include_router(feedback.router, prefix="/api", tags=["feedback"])
app.include_router(stats.router, prefix="/api", tags=["statistics"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "2.0.0"}

# Mount static files
app.mount("/static", StaticFiles(directory="frontend/dist"), name="static")

# Serve frontend
@app.get("/")
async def serve_frontend():
    return FileResponse("frontend/dist/index.html")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
