from fastapi import FastAPI
from app.api.routers import api_router
from app.utils.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
)

app.include_router(api_router, prefix="/api")

@app.get("/health")
async def health_check():
    return {"status": "ok", "version": settings.VERSION}

@app.on_event("startup")
async def startup_event():
    logger.info("Starting AI Application Compiler Backend")
