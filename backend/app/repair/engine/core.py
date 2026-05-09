from app.schemas.validation import ValidationReport, Severity
from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.schemas.ui import UiSchema
from app.schemas.auth import AuthSchema
from app.schemas.repair import RepairReport
from app.utils.llm import LLMService
from app.utils.logger import get_logger
from app.repair.engine import strategies

logger = get_logger(__name__)

class RepairEngine:
    """
    Intelligent engine that repairs broken compiler schemas by specifically targeting
    the exact validation failure points. It explicitly avoids brute-force whole-schema regenerations
    to save token costs and prevent recursive hallucination loops.
    """
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()

    async def execute_repairs(
        self,
        report: ValidationReport,
        db_schema: DatabaseSchema,
        api_schema: ApiSchema,
        ui_schema: UiSchema,
        auth_schema: AuthSchema
    ) -> RepairReport:
        logger.info(f"Starting intelligent repair engine for {len(report.issues)} identified architectural issues...")
        
        updated_db = db_schema.model_copy(deep=True)
        updated_api = api_schema.model_copy(deep=True)
        updated_ui = ui_schema.model_copy(deep=True)
        updated_auth = auth_schema.model_copy(deep=True)
        
        actions_taken = []
        original_issues = [iss.message for iss in report.issues]
        
        for issue in report.issues:
            if issue.severity == Severity.INFO:
                continue
                
            if issue.rule_name == "api_fields_in_db":
                action, updated_db = await strategies.repair_missing_db_fields(self.llm, issue, updated_db)
                actions_taken.append(action)
                
            elif issue.rule_name == "ui_forms_to_api":
                action, updated_ui = await strategies.repair_ui_api_mappings(self.llm, issue, updated_ui, updated_api)
                actions_taken.append(action)
                
            elif issue.rule_name == "foreign_keys_valid":
                action, updated_db = await strategies.repair_orphan_foreign_keys(self.llm, issue, updated_db)
                actions_taken.append(action)
                
            elif issue.rule_name == "auth_roles_exist":
                action, updated_auth = await strategies.repair_auth_roles(self.llm, issue, updated_auth)
                actions_taken.append(action)
                
        return RepairReport(
            original_issues=original_issues,
            actions_taken=actions_taken,
            repaired_schemas={
                "db_schema": updated_db,
                "api_schema": updated_api,
                "ui_schema": updated_ui,
                "auth_schema": updated_auth
            }
        )
