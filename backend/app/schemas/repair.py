from typing import List, Optional, Any, Dict
from pydantic import Field
from app.schemas.base import StrictBaseModel

class RepairAction(StrictBaseModel):
    action_type: str = Field(..., description="e.g., 'ADD_DB_FIELD', 'REMOVE_HALLUCINATED_ROLE'")
    target_schema: str = Field(..., description="Which schema was modified")
    description: str = Field(...)
    confidence_score: float = Field(..., description="0.0 to 1.0 confidence in the deterministic repair")

class RepairReport(StrictBaseModel):
    actions_taken: List[RepairAction] = Field(default_factory=list)
    repaired_schemas: Dict[str, Any] = Field(..., description="Map of schema name to repaired Pydantic object")
