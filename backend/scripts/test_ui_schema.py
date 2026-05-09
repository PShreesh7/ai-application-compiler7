import asyncio
import os
import sys

# Add backend to path so we can run directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.ui_schema import UiSchemaService
from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema, PageDesign
from app.schemas.database import DatabaseSchema, DbTable, DbField
from app.schemas.api import ApiSchema, ApiEndpoint
from app.schemas.enums import AppType, FieldType, HttpMethod
from app.utils.logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("test_ui_schema")

async def main():
    service = UiSchemaService()
    
    intent = IntentSchema(
        app_name="CRM Pro",
        app_type=AppType.WEB_APP,
        features=["login"],
        roles=["admin", "user"],
        entities=["User"],
        clarification_needed=False
    )
    
    design = SystemDesignSchema(
        pages=[PageDesign(name="Dashboard", description="Main dashboard", route="/dashboard")],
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
    
    api_schema = ApiSchema(
        endpoints=[
            ApiEndpoint(
                path="/api/v1/users",
                method=HttpMethod.GET,
                description="List users",
                response_schema={"type": "array"},
                auth_required=True,
                allowed_roles=["admin"]
            )
        ]
    )
    
    logger.info("--- Testing UI Schema Generation ---")
    try:
        ui_schema = await service.generate_ui_schema(intent, design, db_schema, api_schema)
        print(ui_schema.model_dump_json(indent=2))
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
