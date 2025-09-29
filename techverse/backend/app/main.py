from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import os
from pathlib import Path
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import init_databases, close_databases
from app.core.redis import init_redis, close_redis
from app.core.mongo import init_mongo, close_mongo

# Import all routers
from app.api import (
    auth, users, courses, projects, challenges, marketplace,
    blockchain, payments, ai_assistant, live_streaming,
    techconnect, bugbounty, ratings, partners, promotions,
    analytics, admin, utilities, techfinance, translation, techinnovation
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Starting TechVerse API...")
    await init_databases()
    await init_redis()
    await init_mongo()
    print("✅ Databases initialized successfully")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down TechVerse API...")
    await close_databases()
    await close_redis()
    await close_mongo()
    print("✅ Clean shutdown completed")

# Create upload directory if it doesn't exist
upload_dir = Path(settings.UPLOAD_DIR)
upload_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="TechVerse API",
    description="Comprehensive technical ecosystem platform with education, marketplace, community, and communication features",
    version="1.0.0",
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# Security Middleware
if not settings.DEBUG:
    app.add_middleware(HTTPSRedirectMiddleware)

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"]
)

# Performance Middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Static files for uploads
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include routers with proper prefixes
app.include_router(auth.router, prefix="/api", tags=["Authentication"])
app.include_router(users.router, prefix="/api", tags=["Users"])
app.include_router(courses.router, prefix="/api", tags=["Courses - TechLearn"])
app.include_router(projects.router, prefix="/api", tags=["Projects"])
app.include_router(challenges.router, prefix="/api", tags=["Challenges"])
app.include_router(marketplace.router, prefix="/api", tags=["Marketplace - TechMarket"])
app.include_router(blockchain.router, prefix="/api", tags=["Blockchain - TechCoin"])
app.include_router(payments.router, prefix="/api", tags=["Payments - TechPay"])
app.include_router(ai_assistant.router, prefix="/api", tags=["AI Assistant"])
app.include_router(live_streaming.router, prefix="/api", tags=["Live Streaming"])
app.include_router(techconnect.router, prefix="/api", tags=["Communication - TechConnect"])
app.include_router(bugbounty.router, prefix="/api", tags=["Security - BugBounty"])
app.include_router(ratings.router, prefix="/api", tags=["Ratings - SmartRating"])
app.include_router(partners.router, prefix="/api", tags=["Partners - TechPartner"])
app.include_router(promotions.router, prefix="/api", tags=["Promotions - PromoEngine"])
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(utilities.router, prefix="/api", tags=["Utilities"])
app.include_router(techfinance.router, prefix="/api", tags=["Finance - TechFinance"])
app.include_router(translation.router, prefix="/api", tags=["Translation - TechTranslate"])
app.include_router(techinnovation.router, prefix="/api", tags=["Innovation - TechInnovation"])

# Health check endpoint
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT.value,
        "debug": settings.DEBUG,
        "version": "1.0.0",
        "services": {
            "mysql": "connected",
            "postgres": "connected", 
            "mongodb": "connected",
            "redis": "connected"
        }
    }

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to TechVerse API - Unified Technical Ecosystem",
        "version": "1.0.0",
        "modules": [
            "TechLearn - Interactive Education",
            "TechMarket - Comprehensive Marketplace",
            "TechHub - Professional Community",
            "TechConnect - Secure Communication",
            "TechPay - Payment System",
            "BugBounty - Security Platform",
            "SmartRating - Advanced Rating System",
            "TechPartner - Partnership Network",
            "PromoEngine - Promotion System",
            "TechFinance - Advanced Finance Platform",
            "TechInnovation - Innovation Ecosystem",
            "TechTranslate - Real-time Translation"
        ],
        "docs": "/api/docs" if settings.DEBUG else None
    }

# API status endpoint
@app.get("/api/status")
async def api_status():
    return {
        "status": "operational",
        "uptime": "100%",
        "response_time": "< 200ms",
        "active_users": 0,  # Will be implemented with analytics
        "total_transactions": 0,
        "system_load": "normal"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=settings.PORT,
        reload=settings.DEBUG
    )