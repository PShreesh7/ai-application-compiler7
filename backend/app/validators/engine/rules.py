from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.schemas.ui import UiSchema
from app.schemas.auth import AuthSchema
from app.schemas.intent import IntentSchema
from app.schemas.validation import ValidationIssue, Severity

def validate_api_fields_in_db(api_schema: ApiSchema, db_schema: DatabaseSchema) -> list[ValidationIssue]:
    issues = []
    table_fields = {t.name.lower(): set(f.name.lower() for f in t.fields) for t in db_schema.tables}
    for endpoint in api_schema.endpoints:
        matched_table = next((t for t in table_fields.keys() if t in endpoint.path.lower()), None)
        if matched_table and endpoint.request_schema:
            props = endpoint.request_schema.get("properties", {})
            for field in props.keys():
                if field.lower() not in table_fields[matched_table]:
                    issues.append(ValidationIssue(
                        rule_name="api_fields_in_db",
                        severity=Severity.ERROR,
                        message=f"Endpoint uses hallucinated field '{field}' not found in table '{matched_table}'.",
                        location=f"API Schema -> {endpoint.method} {endpoint.path}"
                    ))
    return issues

def validate_ui_forms_to_api(ui_schema: UiSchema, api_schema: ApiSchema) -> list[ValidationIssue]:
    issues = []
    valid_endpoints = set(ep.path.lower() for ep in api_schema.endpoints)
    for page in ui_schema.pages:
        action_map = {a.name: a for a in page.actions}
        for form in page.forms:
            action = action_map.get(form.submit_action)
            if not action:
                issues.append(ValidationIssue(
                    rule_name="ui_forms_to_api",
                    severity=Severity.ERROR,
                    message=f"Form '{form.name}' references undefined action '{form.submit_action}'.",
                    location=f"UI Schema -> Page '{page.name}'"
                ))
            elif action.api_endpoint:
                base_ep = action.api_endpoint.split('{')[0].lower()
                if not any(ep.startswith(base_ep) for ep in valid_endpoints):
                    issues.append(ValidationIssue(
                        rule_name="ui_forms_to_api",
                        severity=Severity.ERROR,
                        message=f"Action '{action.name}' targets orphan endpoint '{action.api_endpoint}'.",
                        location=f"UI Schema -> Page '{page.name}'"
                    ))
    return issues

def validate_foreign_keys(db_schema: DatabaseSchema) -> list[ValidationIssue]:
    issues = []
    table_names = set(t.name.lower() for t in db_schema.tables)
    for table in db_schema.tables:
        for relation in table.relationships:
            if relation.target_table.lower() not in table_names:
                issues.append(ValidationIssue(
                    rule_name="foreign_keys_valid",
                    severity=Severity.CRITICAL,
                    message=f"Foreign key points to orphan table '{relation.target_table}'.",
                    location=f"DB Schema -> Table '{table.name}'"
                ))
    return issues

def validate_auth_consistency(auth_schema: AuthSchema, intent: IntentSchema, ui_schema: UiSchema) -> list[ValidationIssue]:
    issues = []
    valid_roles = set(r.lower() for r in intent.roles)
    ui_routes = set(p.route for p in ui_schema.pages)
    
    for role in auth_schema.roles:
        if role.lower() not in valid_roles:
            issues.append(ValidationIssue(
                rule_name="auth_roles_exist",
                severity=Severity.ERROR,
                message=f"Hallucinated role '{role}' not defined in the Intent schema.",
                location=f"Auth Schema -> Roles"
            ))
            
    for route, roles in auth_schema.protected_routes.items():
        if route not in ui_routes:
            issues.append(ValidationIssue(
                rule_name="protected_routes_exist",
                severity=Severity.WARNING,
                message=f"Protected route '{route}' not found in any generated UI schema pages.",
                location=f"Auth Schema -> Protected Routes"
            ))
            
    return issues
