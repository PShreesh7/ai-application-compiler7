from typing import List, Dict, Any, Optional
from pydantic import Field
from app.schemas.base import StrictBaseModel
from app.schemas.enums import HttpMethod

class ApiEndpoint(StrictBaseModel):
    path: str = Field(..., pattern=r"^/.*")
    method: HttpMethod
    description: str = Field(..., min_length=1)
    request_schema: Optional[Dict[str, Any]] = Field(default=None, description="JSON schema for the request body")
    response_schema: Dict[str, Any] = Field(..., description="JSON schema for the successful response")
    auth_required: bool = Field(default=True)
    allowed_roles: List[str] = Field(default_factory=list)

class ApiSchema(StrictBaseModel):
    endpoints: List[ApiEndpoint] = Field(..., min_length=1)
