from fastapi import APIRouter, HTTPException
import logging
from datetime import datetime, timedelta
from collections import Counter

from models.schemas import StatsResponse
from database import get_database

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/stats", response_model=StatsResponse)
async def get_statistics():
    """Get model and dataset statistics"""
    try:
        db = get_database()
        
        # Get total images
        total_images = await db.images.count_documents({})
        
        # Get images per breed
        breed_counts = await db.images.aggregate([
            {"$group": {"_id": "$predicted_breed", "count": {"$sum": 1}}}
        ]).to_list(length=None)
        
        images_per_breed = {item["_id"]: item["count"] for item in breed_counts}
        
        # Get unreviewed images count
        unreviewed_images = await db.images.count_documents({"is_reviewed": False})
        
        # Get latest retraining info
        latest_retraining = await db.metrics.find_one(
            {"metric_type": "retraining_complete"},
            sort=[("timestamp", -1)]
        )
        
        last_retraining = latest_retraining["timestamp"] if latest_retraining else None
        
        # Calculate model accuracy (simplified)
        reviewed_images = await db.images.find({"is_reviewed": True}).to_list(length=None)
        correct_predictions = sum(1 for img in reviewed_images 
                                if img.get("predicted_breed") == img.get("corrected_breed"))
        total_reviewed = len(reviewed_images)
        model_accuracy = correct_predictions / total_reviewed if total_reviewed > 0 else 0.0
        
        # Get accuracy trend
        accuracy_trend = await get_accuracy_trend()
        
        return StatsResponse(
            total_images=total_images,
            images_per_breed=images_per_breed,
            model_accuracy=model_accuracy,
            last_retraining=last_retraining,
            unreviewed_images=unreviewed_images,
            accuracy_trend=accuracy_trend
        )
        
    except Exception as e:
        logger.error(f"Failed to get statistics: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve statistics")

@router.get("/stats/trends")
async def get_accuracy_trends():
    """Get accuracy trends over time"""
    try:
        db = get_database()
        
        # Get accuracy data for the last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        trends = await db.metrics.find(
            {"metric_type": "accuracy", "timestamp": {"$gte": thirty_days_ago}}
        ).sort("timestamp", 1).to_list(length=None)
        
        return {"trends": trends}
        
    except Exception as e:
        logger.error(f"Failed to get trends: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve trends")

@router.get("/stats/breed-distribution")
async def get_breed_distribution():
    """Get breed distribution statistics"""
    try:
        db = get_database()
        
        # Get breed counts
        breed_counts = await db.images.aggregate([
            {"$group": {"_id": "$predicted_breed", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]).to_list(length=None)
        
        # Get accuracy per breed
        breed_accuracy = await db.images.aggregate([
            {"$match": {"is_reviewed": True}},
            {"$group": {
                "_id": "$predicted_breed",
                "total": {"$sum": 1},
                "correct": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$predicted_breed", "$corrected_breed"]},
                            1,
                            0
                        ]
                    }
                }
            }},
            {"$addFields": {
                "accuracy": {
                    "$cond": [
                        {"$gt": ["$total", 0]},
                        {"$divide": ["$correct", "$total"]},
                        0
                    ]
                }
            }}
        ]).to_list(length=None)
        
        return {
            "breed_counts": breed_counts,
            "breed_accuracy": breed_accuracy
        }
        
    except Exception as e:
        logger.error(f"Failed to get breed distribution: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve breed distribution")

async def get_accuracy_trend():
    """Get accuracy trend over time"""
    try:
        db = get_database()
        
        # Get accuracy data for the last 7 days
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        
        # Group by day and calculate accuracy
        daily_accuracy = await db.images.aggregate([
            {"$match": {
                "is_reviewed": True,
                "timestamp": {"$gte": seven_days_ago}
            }},
            {"$addFields": {
                "date": {
                    "$dateToString": {
                        "format": "%Y-%m-%d",
                        "date": {"$toDate": {"$multiply": ["$timestamp", 1000]}}
                    }
                }
            }},
            {"$group": {
                "_id": "$date",
                "total": {"$sum": 1},
                "correct": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$predicted_breed", "$corrected_breed"]},
                            1,
                            0
                        ]
                    }
                }
            }},
            {"$addFields": {
                "accuracy": {
                    "$cond": [
                        {"$gt": ["$total", 0]},
                        {"$divide": ["$correct", "$total"]},
                        0
                    ]
                }
            }},
            {"$sort": {"_id": 1}}
        ]).to_list(length=None)
        
        return daily_accuracy
        
    except Exception as e:
        logger.error(f"Failed to get accuracy trend: {e}")
        return []
