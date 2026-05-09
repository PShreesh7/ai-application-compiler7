import asyncio
import os
import sys

# Add backend to path so we can run directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.schema import DatabaseSchemaService
from app.schemas.design import SystemDesignSchema, PageDesign
from app.utils.logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("test_schema")

async def main():
    if os.getenv("OPENAI_API_KEY", "dummy-key") == "dummy-key":
        logger.warning("OPENAI_API_KEY not set.")
        
    service = DatabaseSchemaService()
    
    # Mock System Design
    design = SystemDesignSchema(
        pages=[PageDesign(name="Dashboard", description="Main app dashboard", route="/dashboard")],
        flows=["User registration", "Create organization"],
        components=[],
        entities=["User", "Organization", "Role"],
        permissions={"admin": ["manage_org", "manage_users"]}
    )
    
    logger.info("--- Testing Database Schema Generation (with auto-repair) ---")
    try:
        schema = await service.generate_schema(design)
        print(schema.model_dump_json(indent=2))
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
