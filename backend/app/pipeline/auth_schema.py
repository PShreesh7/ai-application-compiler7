from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.schemas.ui import UiSchema
from app.schemas.auth import AuthSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger
from app.validators.auth_schema import validate_auth_schema
from app.repair.auth_schema import repair_auth_schema

logger = get_logger(__name__)

AUTH_PROMPT_TEMPLATE = """
You are an expert Security Architect.
Generate an Authentication & Authorization Schema based on the following context.

INTENT:
{intent_json}

SYSTEM DESIGN:
{design_json}

UI SCHEMA:
{ui_json}

INSTRUCTIONS:
1. 'roles': Define roles exactly matching those in the Intent.
2. 'permissions': Map roles to granular permissions (e.g. 'read_users', 'write_contacts').
3. 'protected_routes': Map frontend UI routes to a list of allowed roles.
4. 'feature_gates': Map abstract application features (e.g. 'dashboard_export') to allowed roles.
5. 'premium_features': Identify specific features that require premium access or subscriptions. EVERY premium feature must also exist as a key in 'feature_gates'.

Output strict JSON matching the AuthSchema exactly.
"""

class AuthSchemaService:
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()

    async def generate_auth_schema(
        self, 
        intent: IntentSchema, 
        design: SystemDesignSchema,
        ui_schema: UiSchema,
        max_repairs: int = 2
    ) -> AuthSchema:
        logger.info("Starting Auth schema generation...")
        prompt = AUTH_PROMPT_TEMPLATE.format(
            intent_json=intent.model_dump_json(indent=2),
            design_json=design.model_dump_json(indent=2),
            ui_json=ui_schema.model_dump_json(indent=2)
        )
        
        schema = await self.llm.generate_structured(prompt=prompt, schema_class=AuthSchema)
        
        for attempt in range(max_repairs + 1):
            try:
                validate_auth_schema(schema, intent, ui_schema)
                logger.info("Successfully generated and validated Auth schema.")
                return schema
            except ValueError as e:
                error_msg = str(e)
                logger.warning(f"Auth schema validation failed: {error_msg}")
                if attempt < max_repairs:
                    logger.info("Triggering Auth schema repair hook...")
                    schema = await repair_auth_schema(self.llm, intent, ui_schema, schema, error_msg)
                else:
                    logger.error("Max repair attempts reached for Auth schema.")
                    raise ValueError(f"Failed to generate valid Auth schema after repairs. Last error: {error_msg}")
