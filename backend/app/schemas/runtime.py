from typing import List
from pydantic import Field
from app.schemas.base import StrictBaseModel

class ExecutionError(StrictBaseModel):
    stage: str = Field(..., description="E.g., 'DB_LOADING', 'API_REGISTRATION', 'FRONTEND_GENERATION', 'ROUTE_CONSISTENCY'")
    error: str = Field(...)

class ExecutionReport(StrictBaseModel):
    executable: bool
    compilation_errors: List[ExecutionError] = Field(default_factory=list)
    simulated_db_models: List[str] = Field(default_factory=list)
    simulated_api_routes: List[str] = Field(default_factory=list)
    simulated_frontend_pages: List[str] = Field(default_factory=list)
