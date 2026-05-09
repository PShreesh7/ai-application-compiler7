from app.schemas.design import SystemDesignSchema
from app.schemas.database import DatabaseSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger
from app.validators.schema import validate_database_schema
from app.repair.schema import repair_database_schema

logger = get_logger(__name__)

SCHEMA_PROMPT_TEMPLATE = """
You are an expert database architect.
Convert the following System Design Schema into a fully normalized Database Schema.

SYSTEM DESIGN SCHEMA:
{design_json}

INSTRUCTIONS:
1. Create a table for each major entity defined in the System Design. Use consistent plural naming (e.g., 'users', 'contacts').
2. Define fields for each table. Include standard fields like 'id' (UUID or INTEGER, primary key), 'created_at', and 'updated_at'.
3. Define strict 'relationships' (ONE_TO_ONE, ONE_TO_MANY, MANY_TO_MANY) between tables. Avoid orphan relations.
4. Ensure primary keys and foreign keys are explicitly marked and matched.
5. Apply validation constraints: 'is_nullable', 'is_unique'.

Output strict JSON matching the provided DatabaseSchema exactly.
"""

class DatabaseSchemaService:
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()

    async def generate_schema(self, design: SystemDesignSchema, max_repairs: int = 2) -> DatabaseSchema:
        logger.info(f"Starting database schema generation...")
        prompt = SCHEMA_PROMPT_TEMPLATE.format(design_json=design.model_dump_json(indent=2))
        
        db_schema = await self.llm.generate_structured(prompt=prompt, schema_class=DatabaseSchema)
        
        # Validation and Auto-Repair loop
        for attempt in range(max_repairs + 1):
            try:
                validate_database_schema(db_schema)
                logger.info("Successfully generated and validated database schema.")
                return db_schema
            except ValueError as e:
                error_msg = str(e)
                logger.warning(f"Database schema validation failed: {error_msg}")
                if attempt < max_repairs:
                    logger.info("Triggering schema repair hook...")
                    db_schema = await repair_database_schema(self.llm, design, db_schema, error_msg)
                else:
                    logger.error("Max repair attempts reached. Returning invalid schema or raising error.")
                    raise ValueError(f"Failed to generate valid schema after {max_repairs} repairs. Last error: {error_msg}")
