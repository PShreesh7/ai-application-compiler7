import asyncio
import os
import sys

# Add backend to path so we can run directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.intent import IntentExtractionService
from app.utils.logger import get_logger

logger = get_logger("test_intent")

async def main():
    # Only run if API key is present for actual testing
    if os.getenv("OPENAI_API_KEY", "dummy-key") == "dummy-key":
        logger.warning("OPENAI_API_KEY not set. Test might fail with authentication errors.")

    service = IntentExtractionService()
    
    # Test 1: Clear prompt
    prompt_clear = "Build a CRM with login, contacts, dashboard, role-based access, and premium payments"
    logger.info("--- Test 1: Clear Prompt ---")
    try:
        res1 = await service.extract_intent(prompt_clear)
        print(res1.model_dump_json(indent=2))
    except Exception as e:
        logger.error(f"Test 1 failed: {e}")
        
    # Test 2: Vague prompt
    prompt_vague = "I want a new startup idea app"
    logger.info("\n--- Test 2: Vague Prompt ---")
    try:
        res2 = await service.extract_intent(prompt_vague)
        print(res2.model_dump_json(indent=2))
    except Exception as e:
        logger.error(f"Test 2 failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
