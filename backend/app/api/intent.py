from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.pipeline.intent import IntentExtractionService
from app.schemas.intent import IntentSchema
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

class IntentRequest(BaseModel):
    user_prompt: str

@router.post("/extract", response_model=IntentSchema)
async def extract_intent_endpoint(request: IntentRequest):
    service = IntentExtractionService()
    try:
        intent = await service.extract_intent(request.user_prompt)
        return intent
    except Exception as e:
        logger.error(f"Intent extraction endpoint failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
