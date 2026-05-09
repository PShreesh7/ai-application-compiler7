import asyncio
import os
import sys

# Add backend to path so we can run directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.api_schema import ApiSchemaService
from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema, PageDesign
from app.schemas.database import DatabaseSchema, DbTable, DbField
from app.schemas.enums import AppType, FieldType
from app.utils.logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("test_api_schema")

async def main():
    service = ApiSchemaService()
    
    intent = IntentSchema(
        app_name="CRM Pro",
        app_type=AppType.WEB_APP,
        features=["login"],
        roles=["admin", "user"],
        entities=["User"],
        clarification_needed=False
    )
    
    design = SystemDesignSchema(
        pages=[PageDesign(name="Dashboard", description="Main", route="/")],
        entities=["User"],
        permissions={"admin": ["all"]}
    )
    
    db_schema = DatabaseSchema(
        tables=[
            DbTable(
                name="users",
                fields=[
                    DbField(name="id", type=FieldType.UUID, is_primary_key=True),
                    DbField(name="email", type=FieldType.STRING, is_unique=True)
                ]
            )
        ]
    )
    
    logger.info("--- Testing API Schema Generation ---")
    try:
        api_schema = await service.generate_api_schema(intent, design, db_schema)
        print(api_schema.model_dump_json(indent=2))
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
