from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger
from app.validators.design import validate_design_against_intent

logger = get_logger(__name__)

DESIGN_PROMPT_TEMPLATE = """
You are an expert software architect.
Convert the following Intent Schema into a System Design Schema.

INTENT SCHEMA:
{intent_json}

INSTRUCTIONS:
1. Define the primary 'pages' required for the application. Include routes.
2. Define the major user 'flows' (e.g., "authentication", "contact creation", "premium upgrade").
3. Define the 'components' needed (e.g., "Navbar", "ContactList"). Mark generic ones as reusable.
4. Map the 'entities' EXACTLY as provided in the Intent Schema. Do NOT invent new entities.
5. Define 'permissions' for the exact roles defined in the Intent Schema.

Output strict JSON matching the provided SystemDesignSchema exactly.
"""

class SystemDesignService:
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()

    async def generate_design(self, intent: IntentSchema) -> SystemDesignSchema:
        logger.info(f"Starting system design extraction for app: '{intent.app_name}'")
        prompt = DESIGN_PROMPT_TEMPLATE.format(intent_json=intent.model_dump_json(indent=2))
        
        try:
            # 1. Generate Structured Design
            design = await self.llm.generate_structured(prompt=prompt, schema_class=SystemDesignSchema)
            
            # 2. Domain Validation (No hallucinated entities)
            validate_design_against_intent(intent, design)
            
            logger.info("Successfully generated and validated system design.")
            return design
        except Exception as e:
            logger.error(f"Error generating system design: {str(e)}")
            raise
