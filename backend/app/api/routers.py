from fastapi import APIRouter

api_router = APIRouter()

from app.api.intent import router as intent_router
from app.api.design import router as design_router

# Register module routers here
api_router.include_router(intent_router, prefix="/intent", tags=["intent"])
api_router.include_router(design_router, prefix="/design", tags=["design"])
