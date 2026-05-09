from typing import List, Dict
from pydantic import Field
from app.schemas.base import StrictBaseModel

class PageDesign(StrictBaseModel):
    name: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    route: str = Field(..., pattern=r"^/.*")

class ComponentDesign(StrictBaseModel):
    name: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    reusable: bool = Field(default=False)

class SystemDesignSchema(StrictBaseModel):
    pages: List[PageDesign] = Field(default_factory=list)
    flows: List[str] = Field(default_factory=list, description="Description of major user flows")
    components: List[ComponentDesign] = Field(default_factory=list)
    entities: List[str] = Field(..., min_length=1)
    permissions: Dict[str, List[str]] = Field(default_factory=dict, description="Mapping of roles to list of permissions")
