from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse
import cv2
import numpy as np
import time
import logging
from typing import Optional
import requests
from io import BytesIO
import base64

from models.schemas import PredictionRequest, PredictionResponse
from database import get_database
from models.model_manager import ModelManager

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/predict", response_model=PredictionResponse)
async def predict_breed(
    file: Optional[UploadFile] = File(None),
    image_url: Optional[str] = None,
    model_manager: ModelManager = Depends()
):
    """Predict cattle breed from uploaded image or URL"""
    try:
        start_time = time.time()
        
        # Get image data
        if file:
            image_data = await file.read()
            image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        elif image_url:
            response = requests.get(image_url)
            image_data = BytesIO(response.content)
            image = cv2.imdecode(np.frombuffer(image_data.getvalue(), np.uint8), cv2.IMREAD_COLOR)
        else:
            raise HTTPException(status_code=400, detail="Either file or image_url must be provided")
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image format")
        
        # Make prediction
        prediction_result = await model_manager.predict(image)
        
        processing_time = time.time() - start_time
        
        # Store prediction in database
        db = get_database()
        image_record = {
            "image_path": image_url or f"uploaded_{int(time.time())}.jpg",
            "predicted_breed": prediction_result["predicted_breed"],
            "confidence": prediction_result["confidence"],
            "is_reviewed": False,
            "timestamp": time.time(),
            "user_notes": None,
            "grad_cam_heatmap": prediction_result.get("grad_cam_heatmap")
        }
        
        result = await db.images.insert_one(image_record)
        image_id = str(result.inserted_id)
        
        return PredictionResponse(
            predicted_breed=prediction_result["predicted_breed"],
            confidence=prediction_result["confidence"],
            top_predictions=prediction_result["top_predictions"],
            breed_info=prediction_result["breed_info"],
            processing_time=processing_time,
            image_id=image_id,
            grad_cam_heatmap=prediction_result.get("grad_cam_heatmap")
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.get("/breeds")
async def get_breeds():
    """Get list of all supported breeds"""
    try:
        model_manager = ModelManager()
        await model_manager.load_model()
        
        breeds = []
        for breed in model_manager.class_names:
            breed_info = model_manager.breed_info.get(breed, {})
            breeds.append({
                "name": breed,
                "type": breed_info.get("type", "unknown"),
                "origin": breed_info.get("origin", "Unknown"),
                "milk_yield": breed_info.get("milk_yield", "Unknown"),
                "description": breed_info.get("description", "")
            })
        
        return {"breeds": breeds}
        
    except Exception as e:
        logger.error(f"Failed to get breeds: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve breed information")

@router.get("/breed/{breed_name}")
async def get_breed_info(breed_name: str):
    """Get detailed information about a specific breed"""
    try:
        model_manager = ModelManager()
        await model_manager.load_model()
        
        breed_info = model_manager.breed_info.get(breed_name, {})
        if not breed_info:
            raise HTTPException(status_code=404, detail="Breed not found")
        
        return {
            "name": breed_name,
            "info": breed_info
        }
        
    except Exception as e:
        logger.error(f"Failed to get breed info: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve breed information")
