import asyncio
import os
import sys

# Add backend to path so we can run directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.design import SystemDesignService
from app.schemas.intent import IntentSchema
from app.schemas.enums import AppType
from app.utils.logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("test_design")

async def main():
    service = SystemDesignService()
    
    # Mock Intent representing a CRM
    intent = IntentSchema(
        app_name="CRM Pro",
        app_type=AppType.WEB_APP,
        features=["login", "contacts", "dashboard", "role-based access", "premium payments"],
        roles=["admin", "sales", "user"],
        entities=["User", "Contact", "Payment", "Role"],
        assumptions=["Uses Stripe for payments"],
        clarification_needed=False,
        clarification_questions=[]
    )
    
    logger.info("--- Testing System Design Generation ---")
    try:
        design = await service.generate_design(intent)
        print(design.model_dump_json(indent=2))
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
