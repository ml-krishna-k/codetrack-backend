"""
FastAPI application entry point.
Initializes the FastAPI app and includes all route handlers.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.routes import query_routes
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

app = FastAPI(
    title="Firestore Query API with Gemini",
    description="Natural language to Firestore query conversion using Gemini AI",
    version="1.0.0"
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(query_routes.router, prefix="/api/v1", tags=["queries"])


@app.get("/")
async def root():
    """Backend health check endpoint."""
    return JSONResponse(content={
        "status": "success",
        "message": "Backend running successfully",
        "service": "Firestore Query API with Gemini",
        "version": "1.0.0"
    })

@app.get("/api")
async def api_root():
    """API health check endpoint."""
    return JSONResponse(content={
        "status": "healthy",
        "message": "Firestore Query API with Gemini is running"
    })


@app.get("/health")
async def health_check():
    """Detailed health check endpoint."""
    return JSONResponse(content={
        "status": "ok",
        "service": "firestore-gemini-api",
        "version": "1.0.0"
    })


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting FastAPI application...")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")