from typing import List
from pydantic import Field
from app.schemas.base import StrictBaseModel
from app.schemas.enums import AppType

class IntentSchema(StrictBaseModel):
    app_name: str = Field(..., min_length=1, description="The name of the application")
    app_type: AppType = Field(..., description="The primary type of the application")
    features: List[str] = Field(..., min_length=1, description="List of core features")
    roles: List[str] = Field(..., min_length=1, description="User roles (e.g., admin, user)")
    entities: List[str] = Field(..., min_length=1, description="Core business entities extracted")
    assumptions: List[str] = Field(default_factory=list, description="Assumptions made by the AI")
    clarification_needed: bool = Field(..., description="True if the prompt is too ambiguous")
    clarification_questions: List[str] = Field(default_factory=list, description="Questions for the user if clarification_needed is True")
