from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class Database:
    client: Optional[AsyncIOMotorClient] = None
    database = None

db = Database()

async def init_db():
    """Initialize database connection"""
    try:
        # MongoDB connection
        mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        db.client = AsyncIOMotorClient(mongodb_url)
        db.database = db.client.cattle_classifier
        
        # Test connection
        await db.client.admin.command('ping')
        logger.info("Connected to MongoDB")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        raise

async def create_indexes():
    """Create database indexes for better performance"""
    try:
        # Images collection indexes
        await db.database.images.create_index("timestamp")
        await db.database.images.create_index("predicted_breed")
        await db.database.images.create_index("corrected_breed")
        await db.database.images.create_index("is_reviewed")
        
        # Metrics collection indexes
        await db.database.metrics.create_index("timestamp")
        await db.database.metrics.create_index("metric_type")
        
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.error(f"Failed to create indexes: {e}")

def get_database():
    return db.database


