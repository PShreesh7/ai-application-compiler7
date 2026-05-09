from typing import Dict, Any, Optional
from pydantic import Field
from app.schemas.base import StrictBaseModel
from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.schemas.ui import UiSchema
from app.schemas.auth import AuthSchema
from app.schemas.validation import ValidationReport
from app.schemas.repair import RepairReport
from app.schemas.runtime import ExecutionReport

class StageMetrics(StrictBaseModel):
    stage_name: str
    duration_seconds: float = 0.0
    retries_used: int = 0
    success: bool = False
    error_message: Optional[str] = None

class AppConfigurationPackage(StrictBaseModel):
    app_name: str
    metrics: Dict[str, StageMetrics] = Field(default_factory=dict)
    total_duration_seconds: float = 0.0
    
    # Core Schemas
    intent: Optional[IntentSchema] = None
    design: Optional[SystemDesignSchema] = None
    db_schema: Optional[DatabaseSchema] = None
    api_schema: Optional[ApiSchema] = None
    ui_schema: Optional[UiSchema] = None
    auth_schema: Optional[AuthSchema] = None
    
    # Engine Reports
    validation_report: Optional[ValidationReport] = None
    repair_report: Optional[RepairReport] = None
    execution_report: Optional[ExecutionReport] = None
    
    is_ready_for_generation: bool = False
