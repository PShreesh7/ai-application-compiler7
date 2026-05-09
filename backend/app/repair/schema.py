from app.schemas.design import SystemDesignSchema
from app.schemas.database import DatabaseSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)

REPAIR_PROMPT = """
You are an expert database architect. 
You previously generated a Database Schema that failed validation.

ORIGINAL SYSTEM DESIGN:
{design_json}

INVALID DATABASE SCHEMA:
{schema_json}

VALIDATION ERROR:
{error_message}

INSTRUCTIONS:
Fix the database schema to resolve the validation error.
Do not lose existing valid tables or fields unless they are the source of the error.
Ensure all tables, fields, and relationships strictly follow the DatabaseSchema format.
Output the corrected JSON only.
"""

async def repair_database_schema(llm: LLMService, design: SystemDesignSchema, invalid_schema: DatabaseSchema, error_message: str) -> DatabaseSchema:
    prompt = REPAIR_PROMPT.format(
        design_json=design.model_dump_json(indent=2),
        schema_json=invalid_schema.model_dump_json(indent=2),
        error_message=error_message
    )
    repaired_schema = await llm.generate_structured(prompt=prompt, schema_class=DatabaseSchema)
    return repaired_schema
