from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger
from app.validators.api_schema import validate_api_schema
from app.repair.api_schema import repair_api_schema

logger = get_logger(__name__)

API_PROMPT_TEMPLATE = """
You are an expert API architect.
Generate a complete REST API Schema based on the following contexts:

INTENT:
{intent_json}

SYSTEM DESIGN:
{design_json}

DATABASE SCHEMA:
{db_json}

INSTRUCTIONS:
1. Generate standard CRUD endpoints (GET, POST, PUT, DELETE) for all primary tables defined in the Database Schema.
2. Define 'request_schema' and 'response_schema' for each endpoint. Use standard JSON schema format (e.g., {{"type": "object", "properties": {{"field": {{"type": "string"}}}}}}).
3. Ensure that fields referenced in 'request_schema' properties EXACTLY match the fields defined in the respective Database Schema table. Do not invent fields.
4. Set 'auth_required' and 'allowed_roles' based on the permissions outlined in the System Design and Intent.
5. Use consistent RESTful naming conventions (e.g., '/api/v1/users').

Output strict JSON matching the provided ApiSchema format exactly.
"""

class ApiSchemaService:
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()

    async def generate_api_schema(
        self, 
        intent: IntentSchema, 
        design: SystemDesignSchema, 
        db_schema: DatabaseSchema, 
        max_repairs: int = 2
    ) -> ApiSchema:
        logger.info("Starting API schema generation...")
        prompt = API_PROMPT_TEMPLATE.format(
            intent_json=intent.model_dump_json(indent=2),
            design_json=design.model_dump_json(indent=2),
            db_json=db_schema.model_dump_json(indent=2)
        )
        
        api_schema = await self.llm.generate_structured(prompt=prompt, schema_class=ApiSchema)
        
        for attempt in range(max_repairs + 1):
            try:
                validate_api_schema(api_schema, db_schema, intent)
                logger.info("Successfully generated and validated API schema.")
                return api_schema
            except ValueError as e:
                error_msg = str(e)
                logger.warning(f"API schema validation failed: {error_msg}")
                if attempt < max_repairs:
                    logger.info("Triggering API schema repair hook...")
                    api_schema = await repair_api_schema(self.llm, intent, db_schema, api_schema, error_msg)
                else:
                    logger.error("Max repair attempts reached for API schema.")
                    raise ValueError(f"Failed to generate valid API schema after repairs. Last error: {error_msg}")
