import json
import os
from typing import Type, TypeVar
from pydantic import ValidationError
from app.utils.logger import get_logger
from app.schemas.base import StrictBaseModel
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

logger = get_logger(__name__)
T = TypeVar("T", bound=StrictBaseModel)

class LLMService:
    def __init__(self):
        # Gracefully handles missing key for isolated tests or runtime injection
        self.client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY", "dummy-key"),
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        )
        self.model = os.getenv("LLM_MODEL", "gpt-4-turbo")

    async def generate_structured(self, prompt: str, schema_class: Type[T], max_retries: int = 3) -> T:
        """
        Generates structured JSON from the LLM and validates it against a Pydantic schema.
        Retries up to max_retries on JSON decode or Pydantic validation errors.
        """
        system_prompt = (
            "You are an expert AI system architect. "
            "Output only valid JSON conforming strictly to the requested schema. "
            "Do not include markdown blocks or any other text."
        )

        schema_json = schema_class.model_json_schema()
        user_prompt = f"{prompt}\n\nStrict JSON Schema to follow:\n{json.dumps(schema_json, indent=2)}"

        for attempt in range(1, max_retries + 1):
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.0,
                    response_format={"type": "json_object"}
                )
                
                content = response.choices[0].message.content
                if not content:
                    raise ValueError("Empty response from LLM")
                    
                data = json.loads(content)
                validated_data = schema_class(**data)
                return validated_data
                
            except (json.JSONDecodeError, ValidationError, ValueError) as e:
                logger.warning(f"Attempt {attempt}/{max_retries} failed. Error: {str(e)}")
                if attempt == max_retries:
                    logger.error(f"Failed to generate valid structured data after {max_retries} attempts.")
                    raise ValueError(f"LLM extraction failed: {str(e)}")
