from typing import List
from pydantic import Field
from enum import Enum
from app.schemas.base import StrictBaseModel

class Severity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class ValidationIssue(StrictBaseModel):
    rule_name: str
    severity: Severity
    message: str
    location: str = Field(..., description="Where the issue occurred, e.g., 'API Schema -> /users endpoint'")

class ValidationReport(StrictBaseModel):
    is_valid: bool
    issues: List[ValidationIssue] = Field(default_factory=list)
