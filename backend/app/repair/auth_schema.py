from app.schemas.auth import AuthSchema
from app.schemas.intent import IntentSchema
from app.schemas.ui import UiSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)

REPAIR_PROMPT = """
You generated an Auth Schema that failed validation.

INTENT:
{intent_json}

UI SCHEMA:
{ui_json}

INVALID AUTH SCHEMA:
{schema_json}

ERROR:
{error_message}

INSTRUCTIONS:
Fix the JSON output to exactly match the AuthSchema structure and resolve the error.
Only use roles defined in the INTENT.
Ensure all premium_features are properly represented in feature_gates mapping to roles.
"""

async def repair_auth_schema(llm: LLMService, intent: IntentSchema, ui_schema: UiSchema, invalid_schema: AuthSchema, error: str) -> AuthSchema:
    prompt = REPAIR_PROMPT.format(
        intent_json=intent.model_dump_json(indent=2),
        ui_json=ui_schema.model_dump_json(indent=2),
        schema_json=invalid_schema.model_dump_json(indent=2),
        error_message=error
    )
    return await llm.generate_structured(prompt=prompt, schema_class=AuthSchema)
