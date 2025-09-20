from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
import logging
from datetime import datetime
from typing import List, Dict, Any

from models.schemas import RetrainingStatus
from database import get_database
from services.retraining_service import RetrainingService

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/retrain")
async def start_retraining(background_tasks: BackgroundTasks):
    """Start model retraining process"""
    try:
        retraining_service = RetrainingService()
        
        if retraining_service.is_retraining:
            return {"message": "Retraining already in progress", "status": "running"}
        
        # Start retraining in background
        background_tasks.add_task(retraining_service.start_retraining)
        
        return {"message": "Retraining started", "status": "started"}
        
    except Exception as e:
        logger.error(f"Failed to start retraining: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start retraining: {str(e)}")

@router.get("/retrain/status", response_model=RetrainingStatus)
async def get_retraining_status():
    """Get current retraining status"""
    try:
        retraining_service = RetrainingService()
        status = retraining_service.get_retraining_status()
        
        return RetrainingStatus(**status)
        
    except Exception as e:
        logger.error(f"Failed to get retraining status: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve retraining status")

@router.get("/images/pending")
async def get_pending_images(limit: int = 50, skip: int = 0):
    """Get images pending review for admin"""
    try:
        db = get_database()
        
        pending_images = await db.images.find(
            {"is_reviewed": False}
        ).sort("timestamp", -1).skip(skip).limit(limit).to_list(length=limit)
        
        total_pending = await db.images.count_documents({"is_reviewed": False})
        
        return {
            "images": pending_images,
            "total": total_pending,
            "limit": limit,
            "skip": skip
        }
        
    except Exception as e:
        logger.error(f"Failed to get pending images: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve pending images")

@router.post("/images/{image_id}/review")
async def review_image(image_id: str, corrected_breed: str, is_correct: bool):
    """Review and correct an image prediction"""
    try:
        db = get_database()
        
        update_data = {
            "is_reviewed": True,
            "corrected_breed": corrected_breed,
            "is_correct": is_correct,
            "review_timestamp": datetime.utcnow()
        }
        
        result = await db.images.update_one(
            {"_id": image_id},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Image not found")
        
        return {"message": "Image reviewed successfully"}
        
    except Exception as e:
        logger.error(f"Failed to review image: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to review image: {str(e)}")

@router.get("/dashboard")
async def get_admin_dashboard():
    """Get admin dashboard data"""
    try:
        db = get_database()
        
        # Get basic stats
        total_images = await db.images.count_documents({})
        reviewed_images = await db.images.count_documents({"is_reviewed": True})
        pending_images = total_images - reviewed_images
        
        # Get accuracy
        correct_predictions = await db.images.count_documents({
            "is_reviewed": True,
            "$expr": {"$eq": ["$predicted_breed", "$corrected_breed"]}
        })
        accuracy = correct_predictions / reviewed_images if reviewed_images > 0 else 0
        
        # Get recent activity
        recent_images = await db.images.find().sort("timestamp", -1).limit(10).to_list(length=10)
        
        # Get breed distribution
        breed_distribution = await db.images.aggregate([
            {"$group": {"_id": "$predicted_breed", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]).to_list(length=10)
        
        # Get retraining status
        retraining_service = RetrainingService()
        retraining_status = retraining_service.get_retraining_status()
        
        return {
            "total_images": total_images,
            "reviewed_images": reviewed_images,
            "pending_images": pending_images,
            "accuracy": accuracy,
            "recent_images": recent_images,
            "breed_distribution": breed_distribution,
            "retraining_status": retraining_status
        }
        
    except Exception as e:
        logger.error(f"Failed to get admin dashboard: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve admin dashboard")

@router.delete("/images/{image_id}")
async def delete_image(image_id: str):
    """Delete an image from the database"""
    try:
        db = get_database()
        
        result = await db.images.delete_one({"_id": image_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Image not found")
        
        return {"message": "Image deleted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to delete image: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete image: {str(e)}")

@router.get("/export/data")
async def export_data():
    """Export all data for analysis"""
    try:
        db = get_database()
        
        # Export all images data
        images = await db.images.find({}).to_list(length=None)
        
        # Export metrics
        metrics = await db.metrics.find({}).to_list(length=None)
        
        return {
            "images": images,
            "metrics": metrics,
            "export_timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to export data: {e}")
        raise HTTPException(status_code=500, detail="Failed to export data")
