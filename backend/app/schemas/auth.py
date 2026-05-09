from typing import List, Dict
from pydantic import Field
from app.schemas.base import StrictBaseModel

class AuthSchema(StrictBaseModel):
    roles: List[str] = Field(..., min_length=1, description="List of system roles")
    permissions: Dict[str, List[str]] = Field(..., description="Map of role to permitted actions")
    protected_routes: Dict[str, List[str]] = Field(..., description="Map of route to allowed roles")
    feature_gates: Dict[str, List[str]] = Field(default_factory=dict, description="Map of feature to allowed roles")
    premium_features: List[str] = Field(default_factory=list, description="List of premium features")
