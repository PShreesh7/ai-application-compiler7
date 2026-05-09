from app.schemas.api import ApiSchema
from app.schemas.intent import IntentSchema
from app.schemas.database import DatabaseSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)

REPAIR_PROMPT = """
You previously generated an API Schema that failed strict validation.

INTENT:
{intent_json}

DATABASE SCHEMA:
{db_json}

INVALID API SCHEMA:
{schema_json}

VALIDATION ERROR:
{error_message}

INSTRUCTIONS:
Fix the API schema to resolve the validation error.
- Only reference fields in the request_schema that actually exist in the corresponding database table.
- Only use roles defined in the intent schema.
Output the corrected JSON only, adhering exactly to the ApiSchema structure.
"""

async def repair_api_schema(llm: LLMService, intent: IntentSchema, db_schema: DatabaseSchema, invalid_schema: ApiSchema, error_message: str) -> ApiSchema:
    prompt = REPAIR_PROMPT.format(
        intent_json=intent.model_dump_json(indent=2),
        db_json=db_schema.model_dump_json(indent=2),
        schema_json=invalid_schema.model_dump_json(indent=2),
        error_message=error_message
    )
    return await llm.generate_structured(prompt=prompt, schema_class=ApiSchema)
