from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import MongoClient
from app.core.config import settings
import logging
from typing import Optional, Dict, Any, List
from bson import ObjectId
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

# Global MongoDB client and database
mongo_client: Optional[AsyncIOMotorClient] = None
mongo_db: Optional[AsyncIOMotorDatabase] = None

async def init_mongo():
    """Initialize MongoDB connection"""
    global mongo_client, mongo_db
    
    try:
        mongo_client = AsyncIOMotorClient(
            settings.mongo_url,
            maxPoolSize=50,
            minPoolSize=10,
            maxIdleTimeMS=30000,
            socketTimeoutMS=30000,
            connectTimeoutMS=10000,
            serverSelectionTimeoutMS=10000
        )
        
        mongo_db = mongo_client[settings.MONGO_DATABASE]
        
        # Test connection
        await mongo_db.command("ping")
        logger.info("✅ MongoDB connection initialized successfully")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"❌ MongoDB connection failed: {e}")
        raise

async def close_mongo():
    """Close MongoDB connection"""
    global mongo_client
    
    if mongo_client:
        mongo_client.close()
        logger.info("✅ MongoDB connection closed")
        mongo_client = None

async def get_mongo() -> AsyncIOMotorDatabase:
    """Get MongoDB database instance"""
    global mongo_db
    
    if mongo_db is None:
        await init_mongo()
    
    # Check if connection is still alive
    try:
        await mongo_db.command("ping")
    except Exception:
        logger.warning("MongoDB connection lost, reinitializing...")
        await init_mongo()
    
    return mongo_db

async def get_collection(collection_name: str):
    """Get MongoDB collection"""
    db = await get_mongo()
    return db[collection_name]

async def create_indexes():
    """Create necessary indexes for collections"""
    db = await get_mongo()
    
    # TechConnect - Chat messages
    await db.messages.create_index([("room_id", 1), ("created_at", -1)])
    await db.messages.create_index([("user_id", 1)])
    await db.messages.create_index([("created_at", 1)], expireAfterSeconds=2592000)  # 30 days TTL
    
    # TechConnect - Rooms
    await db.rooms.create_index([("name", 1)])
    await db.rooms.create_index([("members", 1)])
    await db.rooms.create_index([("is_public", 1)])
    
    # File uploads
    await db.files.create_index([("user_id", 1)])
    await db.files.create_index([("uploaded_at", 1)], expireAfterSeconds=7776000)  # 90 days TTL
    
    # AI Chat sessions
    await db.ai_sessions.create_index([("user_id", 1), ("created_at", -1)])
    await db.ai_sessions.create_index([("session_id", 1)])
    
    # Notifications
    await db.notifications.create_index([("user_id", 1), ("created_at", -1)])
    await db.notifications.create_index([("read", 1)])
    await db.notifications.create_index([("created_at", 1)], expireAfterSeconds=2592000)  # 30 days TTL
    
    logger.info("✅ MongoDB indexes created successfully")

# MongoDB utility functions
async def insert_document(collection_name: str, document: Dict[str, Any]) -> str:
    """Insert document into collection"""
    collection = await get_collection(collection_name)
    result = await collection.insert_one(document)
    return str(result.inserted_id)

async def find_document(collection_name: str, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Find single document in collection"""
    collection = await get_collection(collection_name)
    document = await collection.find_one(query)
    if document:
        document["_id"] = str(document["_id"])
    return document

async def find_documents(
    collection_name: str, 
    query: Dict[str, Any] = None, 
    skip: int = 0, 
    limit: int = 100,
    sort: List[tuple] = None
) -> List[Dict[str, Any]]:
    """Find multiple documents in collection"""
    if query is None:
        query = {}
    
    collection = await get_collection(collection_name)
    cursor = collection.find(query)
    
    if sort:
        cursor = cursor.sort(sort)
    
    if skip:
        cursor = cursor.skip(skip)
    
    if limit:
        cursor = cursor.limit(limit)
    
    documents = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        documents.append(doc)
    
    return documents

async def update_document(
    collection_name: str, 
    query: Dict[str, Any], 
    update: Dict[str, Any],
    upsert: bool = False
) -> bool:
    """Update document in collection"""
    collection = await get_collection(collection_name)
    result = await collection.update_one(query, {"$set": update}, upsert=upsert)
    return result.modified_count > 0 or result.upserted_id is not None

async def delete_document(collection_name: str, query: Dict[str, Any]) -> bool:
    """Delete document from collection"""
    collection = await get_collection(collection_name)
    result = await collection.delete_one(query)
    return result.deleted_count > 0

async def count_documents(collection_name: str, query: Dict[str, Any] = None) -> int:
    """Count documents in collection"""
    if query is None:
        query = {}
    
    collection = await get_collection(collection_name)
    return await collection.count_documents(query)

async def aggregate(collection_name: str, pipeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Perform aggregation on collection"""
    collection = await get_collection(collection_name)
    cursor = collection.aggregate(pipeline)
    results = []
    async for doc in cursor:
        if "_id" in doc:
            doc["_id"] = str(doc["_id"])
        results.append(doc)
    return results

# Specialized functions for TechConnect
async def save_chat_message(room_id: str, user_id: int, message: str, message_type: str = "text"):
    """Save chat message to MongoDB"""
    collection = await get_collection("messages")
    
    document = {
        "room_id": room_id,
        "user_id": user_id,
        "message": message,
        "type": message_type,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await collection.insert_one(document)
    return str(result.inserted_id)

async def get_chat_messages(room_id: str, limit: int = 100, skip: int = 0):
    """Get chat messages for a room"""
    collection = await get_collection("messages")
    
    cursor = collection.find({"room_id": room_id}) \
        .sort("created_at", -1) \
        .skip(skip) \
        .limit(limit)
    
    messages = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        messages.append(doc)
    
    return messages[::-1]  # Reverse to get chronological order

async def create_chat_room(name: str, created_by: int, is_public: bool = False, members: List[int] = None):
    """Create a new chat room"""
    if members is None:
        members = []
    
    collection = await get_collection("rooms")
    
    document = {
        "name": name,
        "created_by": created_by,
        "is_public": is_public,
        "members": members,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await collection.insert_one(document)
    return str(result.inserted_id)

async def get_user_rooms(user_id: int):
    """Get all rooms a user is member of"""
    collection = await get_collection("rooms")
    
    cursor = collection.find({
        "$or": [
            {"members": user_id},
            {"is_public": True}
        ]
    }).sort("updated_at", -1)
    
    rooms = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        rooms.append(doc)
    
    return rooms

async def mongo_health_check() -> Dict[str, Any]:
    """Check MongoDB health status"""
    try:
        db = await get_mongo()
        server_status = await db.command("serverStatus")
        
        return {
            "status": "healthy",
            "version": server_status.get("version", "unknown"),
            "storage_size": server_status.get("storageSize", 0),
            "collections": len(await db.list_collection_names()),
            "uptime": server_status.get("uptime", 0)
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

# JSON encoder for MongoDB documents
class MongoJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, timedelta):
            return str(obj)
        return super().default(obj)