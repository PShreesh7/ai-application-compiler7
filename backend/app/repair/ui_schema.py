from app.schemas.ui import UiSchema
from app.schemas.api import ApiSchema
from app.schemas.intent import IntentSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)

REPAIR_PROMPT = """
You previously generated a UI Schema that failed strict validation.

INTENT ROLES:
{roles}

API SCHEMA:
{api_json}

INVALID UI SCHEMA:
{schema_json}

VALIDATION ERROR:
{error_message}

INSTRUCTIONS:
Fix the UI schema to resolve the validation error.
- Only reference API endpoints that actually exist in the API SCHEMA.
- Only use roles defined in the INTENT ROLES.
- Ensure form submit_actions point to defined actions on the same page.
Output the corrected JSON only, adhering exactly to the UiSchema structure.
"""

async def repair_ui_schema(llm: LLMService, intent: IntentSchema, api_schema: ApiSchema, invalid_schema: UiSchema, error_message: str) -> UiSchema:
    prompt = REPAIR_PROMPT.format(
        roles=intent.roles,
        api_json=api_schema.model_dump_json(indent=2),
        schema_json=invalid_schema.model_dump_json(indent=2),
        error_message=error_message
    )
    return await llm.generate_structured(prompt=prompt, schema_class=UiSchema)
