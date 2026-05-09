from typing import List, Optional
from pydantic import Field
from app.schemas.base import StrictBaseModel

class UiAction(StrictBaseModel):
    name: str = Field(..., min_length=1)
    trigger: str = Field(..., min_length=1)
    api_endpoint: Optional[str] = Field(default=None)

class UiForm(StrictBaseModel):
    name: str = Field(..., min_length=1)
    fields: List[str] = Field(..., min_length=1)
    submit_action: str = Field(..., min_length=1)

class UiTable(StrictBaseModel):
    name: str = Field(..., min_length=1)
    columns: List[str] = Field(..., min_length=1)
    data_source_endpoint: str = Field(..., min_length=1)

class UiPage(StrictBaseModel):
    name: str = Field(..., min_length=1)
    route: str = Field(..., pattern=r"^/.*")
    layout: str = Field(..., min_length=1)
    allowed_roles: List[str] = Field(default_factory=list)
    forms: List[UiForm] = Field(default_factory=list)
    tables: List[UiTable] = Field(default_factory=list)
    actions: List[UiAction] = Field(default_factory=list)

class UiSchema(StrictBaseModel):
    layouts: List[str] = Field(default_factory=list, description="Shared layouts like Dashboard, Auth")
    pages: List[UiPage] = Field(..., min_length=1)
