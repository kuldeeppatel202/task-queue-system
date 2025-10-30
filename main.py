from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import router
from app.db.database import init_db
from app.core.broker import broker

# Import tasks to register them
from app.tasks import example_tasks

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="A distributed task queue system built with FastAPI, Redis, and PostgreSQL"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    """Initialize database and connections on startup"""
    print("=" * 60)
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print("=" * 60)
    
    # Initialize database
    init_db()
    
    # Test broker connection
    try:
        broker.client.ping()
        print("✓ Redis broker connected")
    except Exception as e:
        print(f"✗ Failed to connect to Redis: {e}")
    
    print("=" * 60)
    print(f"API running at http://{settings.API_HOST}:{settings.API_PORT}")
    print(f"Docs available at http://{settings.API_HOST}:{settings.API_PORT}/docs")
    print("=" * 60)

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("\nShutting down application...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
