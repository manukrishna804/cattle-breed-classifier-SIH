from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import logging
from datetime import datetime

from models.schemas import FeedbackRequest, FeedbackResponse
from database import get_database

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(feedback: FeedbackRequest):
    """Submit feedback for a prediction"""
    try:
        db = get_database()
        
        # Update the image record with feedback
        update_data = {
            "is_reviewed": True,
            "corrected_breed": feedback.corrected_breed,
            "user_notes": feedback.user_notes,
            "feedback_timestamp": datetime.utcnow()
        }
        
        result = await db.images.update_one(
            {"_id": feedback.image_id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Image not found")
        
        return FeedbackResponse(
            success=True,
            message="Feedback submitted successfully"
        )
        
    except Exception as e:
        logger.error(f"Feedback submission error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to submit feedback: {str(e)}")

@router.get("/feedback/pending")
async def get_pending_feedback():
    """Get images pending review"""
    try:
        db = get_database()
        
        pending_images = await db.images.find(
            {"is_reviewed": False}
        ).sort("timestamp", -1).limit(50).to_list(length=50)
        
        return {"pending_images": pending_images}
        
    except Exception as e:
        logger.error(f"Failed to get pending feedback: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve pending feedback")

@router.get("/feedback/stats")
async def get_feedback_stats():
    """Get feedback statistics"""
    try:
        db = get_database()
        
        # Total images
        total_images = await db.images.count_documents({})
        
        # Reviewed images
        reviewed_images = await db.images.count_documents({"is_reviewed": True})
        
        # Correct predictions
        correct_predictions = await db.images.count_documents({
            "is_reviewed": True,
            "$expr": {"$eq": ["$predicted_breed", "$corrected_breed"]}
        })
        
        # Accuracy
        accuracy = correct_predictions / reviewed_images if reviewed_images > 0 else 0
        
        return {
            "total_images": total_images,
            "reviewed_images": reviewed_images,
            "correct_predictions": correct_predictions,
            "accuracy": accuracy,
            "pending_review": total_images - reviewed_images
        }
        
    except Exception as e:
        logger.error(f"Failed to get feedback stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve feedback statistics")
