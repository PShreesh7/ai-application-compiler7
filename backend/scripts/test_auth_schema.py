import asyncio
import os
import sys

# Add backend to path so we can run directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.auth_schema import AuthSchemaService
from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema, PageDesign
from app.schemas.ui import UiSchema, UiPage
from app.schemas.enums import AppType
from app.utils.logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("test_auth_schema")

async def main():
    service = AuthSchemaService()
    
    intent = IntentSchema(
        app_name="CRM Pro",
        app_type=AppType.WEB_APP,
        features=["login", "export_data", "advanced_analytics"],
        roles=["admin", "user", "premium_user"],
        entities=["User"],
        clarification_needed=False
    )
    
    design = SystemDesignSchema(
        pages=[PageDesign(name="Analytics", description="Advanced dashboard", route="/analytics")],
        entities=["User"],
        permissions={}
    )
    
    ui_schema = UiSchema(
        layouts=["DashboardLayout"],
        pages=[
            UiPage(name="Analytics", route="/analytics", layout="DashboardLayout", allowed_roles=["admin", "premium_user"])
        ]
    )
    
    logger.info("--- Testing Auth Schema Generation ---")
    try:
        auth_schema = await service.generate_auth_schema(intent, design, ui_schema)
        print(auth_schema.model_dump_json(indent=2))
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
