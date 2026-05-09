from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.pipeline.design import SystemDesignService
from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

class DesignRequest(BaseModel):
    intent: IntentSchema

@router.post("/generate", response_model=SystemDesignSchema)
async def generate_design_endpoint(request: DesignRequest):
    service = SystemDesignService()
    try:
        design = await service.generate_design(request.intent)
        return design
    except Exception as e:
        logger.error(f"System design endpoint failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
