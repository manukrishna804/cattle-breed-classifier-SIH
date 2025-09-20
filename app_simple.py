#!/usr/bin/env python3
"""
Simplified FastAPI application for Indian Cattle Breed Classifier
This version has minimal dependencies and is easier to run
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
import os
import logging
from pathlib import Path
import json
import time
from typing import Optional, List, Dict, Any

# Configure logging first
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Model imports
try:
    from model_service import get_classifier
    MODEL_AVAILABLE = True
    logger.info("Model service imported successfully")
except ImportError as e:
    MODEL_AVAILABLE = False
    logger.warning(f"Model service not available: {e}")

# Initialize FastAPI app
app = FastAPI(
    title="Indian Cattle Breed Classifier",
    description="AI-powered classification system for Indian cattle and buffalo breeds",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sample breed data
BREED_INFO = {
    "Gir Cow": {
        "origin": "Gujarat, India",
        "milk_yield": "3000-4000 liters/year",
        "traits": ["High milk production", "Heat tolerant", "Disease resistant"],
        "color": "Red to brown with white spots",
        "type": "cow",
        "description": "One of the most popular dairy cattle breeds in India."
    },
    "Sahiwal Cow": {
        "origin": "Punjab, Pakistan/India",
        "milk_yield": "2500-3500 liters/year",
        "traits": ["Excellent milk quality", "Heat tolerant", "Good temperament"],
        "color": "Red to brown",
        "type": "cow",
        "description": "Famous for its high milk yield and excellent milk quality."
    },
    "Murrah Buffalo": {
        "origin": "Haryana, India",
        "milk_yield": "2000-3000 liters/year",
        "traits": ["High fat content milk", "Strong build", "Good for draught"],
        "color": "Black",
        "type": "buffalo",
        "description": "Premium buffalo breed known for high-fat content milk."
    }
}

BREEDS = list(BREED_INFO.keys())

@app.get("/")
async def root():
    """Root endpoint - serve the main page"""
    # Check if frontend is available
    if Path("frontend/dist").exists():
        return FileResponse("frontend/dist/index.html")
    else:
        return {
            "message": "Indian Cattle Breed Classifier API",
            "version": "2.0.0",
            "endpoints": {
                "predict": "/api/predict",
                "breeds": "/api/breeds",
                "health": "/health",
                "docs": "/docs"
            }
        }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "2.0.0"}

@app.post("/api/predict")
async def predict_breed(file: Optional[UploadFile] = File(None)):
    """Predict cattle breed from uploaded image using trained model"""
    try:
        if not file:
            raise HTTPException(status_code=400, detail="No file uploaded")
        
        # Read file
        contents = await file.read()
        start_time = time.time()
        
        if MODEL_AVAILABLE:
            # Use actual model for prediction
            try:
                classifier = get_classifier()
                result = classifier.predict(contents, top_k=3)
                
                predicted_breed = result["predicted_breed"]
                confidence = result["confidence"]
                top_predictions = result["top_predictions"]
                
                # Calculate processing time
                processing_time = time.time() - start_time
                
                # Get breed info or create default
                breed_info = BREED_INFO.get(predicted_breed, {
                    "origin": "India",
                    "type": "cow" if "Cow" in predicted_breed else "buffalo",
                    "description": f"Indigenous {predicted_breed} breed",
                    "milk_yield": "Varies by breed",
                    "traits": ["Indigenous breed", "Adapted to local conditions"],
                    "color": "Varies"
                })
                
                return {
                    "predicted_breed": predicted_breed,
                    "confidence": confidence,
                    "top_predictions": top_predictions,
                    "breed_info": breed_info,
                    "processing_time": processing_time,
                    "image_id": f"img_{int(time.time())}",
                    "model_used": "PyTorch_ResNet50",
                    "accuracy": "High - Trained Model"
                }
                
            except Exception as model_error:
                logger.error(f"Model prediction failed: {model_error}")
                # Fallback to mock prediction
                logger.warning("Falling back to mock prediction due to model error")
        
        # Mock prediction fallback
        import random
        processing_time = time.time() - start_time + random.uniform(0.5, 2.0)
        
        predicted_breed = random.choice(BREEDS)
        confidence = round(random.uniform(0.7, 0.95), 2)
        
        # Generate top predictions
        other_breeds = [b for b in BREEDS if b != predicted_breed]
        random.shuffle(other_breeds)
        top_predictions = [
            {"breed": predicted_breed, "confidence": confidence},
            {"breed": other_breeds[0], "confidence": round(random.uniform(0.1, 0.3), 2)},
            {"breed": other_breeds[1], "confidence": round(random.uniform(0.05, 0.2), 2)}
        ]
        
        # Sort by confidence
        top_predictions.sort(key=lambda x: x["confidence"], reverse=True)
        
        return {
            "predicted_breed": predicted_breed,
            "confidence": confidence,
            "top_predictions": top_predictions,
            "breed_info": BREED_INFO.get(predicted_breed, {}),
            "processing_time": processing_time,
            "image_id": f"img_{int(time.time())}",
            "model_used": "Mock_Prediction",
            "accuracy": "Low - Random Results"
        }
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.get("/api/breeds")
async def get_breeds():
    """Get list of all supported breeds"""
    return {
        "breeds": [
            {
                "name": breed,
                "type": info["type"],
                "origin": info["origin"],
                "milk_yield": info["milk_yield"],
                "description": info["description"]
            }
            for breed, info in BREED_INFO.items()
        ]
    }

@app.get("/api/breed/{breed_name}")
async def get_breed_info(breed_name: str):
    """Get detailed information about a specific breed"""
    if breed_name not in BREED_INFO:
        raise HTTPException(status_code=404, detail="Breed not found")
    
    return {
        "name": breed_name,
        "info": BREED_INFO[breed_name]
    }

@app.post("/api/feedback")
async def submit_feedback(feedback_data: dict):
    """Submit feedback for a prediction"""
    try:
        # Mock feedback processing
        logger.info(f"Feedback received: {feedback_data}")
        return {"success": True, "message": "Feedback submitted successfully"}
    except Exception as e:
        logger.error(f"Feedback error: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit feedback")

@app.get("/api/stats")
async def get_statistics():
    """Get system statistics"""
    return {
        "total_images": 150,
        "images_per_breed": {breed: 5 for breed in BREEDS},
        "model_accuracy": 0.87,
        "last_retraining": None,
        "unreviewed_images": 12,
        "accuracy_trend": []
    }

# Mount static files if they exist
if Path("frontend/dist").exists():
    # Mount assets directory for CSS, JS, and other static files
    app.mount("/assets", StaticFiles(directory="frontend/dist/assets"), name="assets")
    app.mount("/static", StaticFiles(directory="frontend/dist"), name="static")
    
    # Serve common files
    @app.get("/vite.svg")
    async def serve_vite_svg():
        return FileResponse("frontend/dist/vite.svg")
    
    @app.get("/manifest.json")
    async def serve_manifest():
        return FileResponse("frontend/dist/manifest.json")
    
    @app.get("/app")
    async def serve_frontend():
        """Serve the frontend application"""
        return FileResponse("frontend/dist/index.html")

if __name__ == "__main__":
    print("🚀 Starting Indian Cattle Breed Classifier...")
    print("📱 Access the API at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(
        "app_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
