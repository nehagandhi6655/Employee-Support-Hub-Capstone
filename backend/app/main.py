from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.ai import router as ai_router
from app.api.v1.auth import router as auth_router
from app.api.v1.documents import router as documents_router
from app.api.v1.tickets import router as tickets_router
from app.core.config import settings
from app.monitoring.router import router as monitoring_router

app = FastAPI(
    title="Employee Support Hub API",
    description="AI-powered employee support and knowledge management system",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(tickets_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1/ai")
app.include_router(documents_router, prefix="/api/v1/documents")
app.include_router(monitoring_router, prefix="/api/v1")


@app.get("/")
async def home():
    return {
        "message": "Welcome to Employee Support Hub",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "Employee Support Hub",
    }


