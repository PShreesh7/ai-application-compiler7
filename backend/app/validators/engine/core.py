from app.schemas.validation import ValidationReport
from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.schemas.ui import UiSchema
from app.schemas.auth import AuthSchema
from app.schemas.intent import IntentSchema
from app.schemas.validation import Severity
from app.validators.engine import rules

class ValidationEngine:
    """
    Central validation engine responsible for executing consistency checks
    across all generated compiler schemas.
    """
    def run_full_validation(
        self,
        intent: IntentSchema,
        db_schema: DatabaseSchema,
        api_schema: ApiSchema,
        ui_schema: UiSchema,
        auth_schema: AuthSchema
    ) -> ValidationReport:
        all_issues = []
        
        # Execute Modular Rules
        all_issues.extend(rules.validate_api_fields_in_db(api_schema, db_schema))
        all_issues.extend(rules.validate_ui_forms_to_api(ui_schema, api_schema))
        all_issues.extend(rules.validate_foreign_keys(db_schema))
        all_issues.extend(rules.validate_auth_consistency(auth_schema, intent, ui_schema))
        
        has_critical_or_error = any(issue.severity in [Severity.ERROR, Severity.CRITICAL] for issue in all_issues)
        
        return ValidationReport(
            is_valid=not has_critical_or_error,
            issues=all_issues
        )
