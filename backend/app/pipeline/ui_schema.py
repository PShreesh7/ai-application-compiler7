from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.schemas.ui import UiSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger
from app.validators.ui_schema import validate_ui_schema
from app.repair.ui_schema import repair_ui_schema

logger = get_logger(__name__)

UI_PROMPT_TEMPLATE = """
You are an expert Frontend Architect.
Generate a complete UI Schema based on the following contexts.

INTENT:
{intent_json}

SYSTEM DESIGN:
{design_json}

DATABASE SCHEMA:
{db_json}

API SCHEMA:
{api_json}

INSTRUCTIONS:
1. Generate 'pages' matching the routes defined in System Design.
2. Define common 'layouts' (e.g., AuthLayout, DashboardLayout, DefaultLayout).
3. Ensure 'forms' have a 'submit_action' that corresponds to an action defined in 'actions'.
4. Ensure 'actions' that trigger data mutations point to endpoints explicitly defined in the API Schema.
5. Ensure 'tables' reference a 'data_source_endpoint' defined in the API Schema, and their columns logically map to the fields in the Database Schema.
6. Populate 'allowed_roles' for pages requiring authentication based on Intent/Design roles.

Output strict JSON matching the provided UiSchema format exactly. Do NOT hallucinate API endpoints.
"""

class UiSchemaService:
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()

    async def generate_ui_schema(
        self, 
        intent: IntentSchema, 
        design: SystemDesignSchema, 
        db_schema: DatabaseSchema,
        api_schema: ApiSchema,
        max_repairs: int = 2
    ) -> UiSchema:
        logger.info("Starting UI schema generation...")
        prompt = UI_PROMPT_TEMPLATE.format(
            intent_json=intent.model_dump_json(indent=2),
            design_json=design.model_dump_json(indent=2),
            db_json=db_schema.model_dump_json(indent=2),
            api_json=api_schema.model_dump_json(indent=2)
        )
        
        ui_schema = await self.llm.generate_structured(prompt=prompt, schema_class=UiSchema)
        
        for attempt in range(max_repairs + 1):
            try:
                validate_ui_schema(ui_schema, api_schema, db_schema, intent)
                logger.info("Successfully generated and validated UI schema.")
                return ui_schema
            except ValueError as e:
                error_msg = str(e)
                logger.warning(f"UI schema validation failed: {error_msg}")
                if attempt < max_repairs:
                    logger.info("Triggering UI schema repair hook...")
                    ui_schema = await repair_ui_schema(self.llm, intent, api_schema, ui_schema, error_msg)
                else:
                    logger.error("Max repair attempts reached for UI schema.")
                    raise ValueError(f"Failed to generate valid UI schema after repairs. Last error: {error_msg}")
