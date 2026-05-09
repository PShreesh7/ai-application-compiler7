from app.schemas.intent import IntentSchema
from app.utils.llm import LLMService
from app.utils.logger import get_logger

logger = get_logger(__name__)

INTENT_PROMPT_TEMPLATE = """
Analyze the following user request for a software application and extract its core intent.

USER REQUEST:
"{user_request}"

INSTRUCTIONS:
1. Identify the 'app_name' if provided, otherwise generate a suitable one.
2. Determine the 'app_type' from the predefined enum options (e.g., WEB_APP, MOBILE_APP).
3. List the core 'features' requested or implied.
4. Identify all user 'roles' mentioned or logically required.
5. Extract the primary business 'entities' (e.g., User, Product, Order).
6. List any 'assumptions' you made while extracting this data.
7. Set 'clarification_needed' to true ONLY IF the prompt is too vague to determine basic features or entities.
8. If clarification is needed, provide specific 'clarification_questions'.

Output strict JSON that matches the provided schema exactly.
"""

class IntentExtractionService:
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()

    async def extract_intent(self, user_request: str) -> IntentSchema:
        logger.info(f"Starting intent extraction for request: '{user_request[:50]}...'")
        prompt = INTENT_PROMPT_TEMPLATE.format(user_request=user_request)
        
        try:
            result = await self.llm.generate_structured(prompt=prompt, schema_class=IntentSchema)
            logger.info("Successfully extracted and validated intent.")
            return result
        except Exception as e:
            logger.error(f"Error extracting intent: {str(e)}")
            raise
