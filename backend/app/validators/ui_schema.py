from app.schemas.ui import UiSchema
from app.schemas.api import ApiSchema
from app.schemas.database import DatabaseSchema
from app.schemas.intent import IntentSchema
from app.utils.logger import get_logger

logger = get_logger(__name__)

def validate_ui_schema(ui_schema: UiSchema, api_schema: ApiSchema, db_schema: DatabaseSchema, intent: IntentSchema) -> bool:
    valid_endpoints = set(ep.path.lower() for ep in api_schema.endpoints)
    valid_roles = set(r.lower() for r in intent.roles)
    
    # Pre-compute valid fields for all tables
    all_db_fields = set()
    for t in db_schema.tables:
        for f in t.fields:
            all_db_fields.add(f.name.lower())

    for page in ui_schema.pages:
        # Validate Roles
        for role in page.allowed_roles:
            if role.lower() not in valid_roles:
                raise ValueError(f"Page '{page.name}' allows invalid role '{role}'. Valid roles: {valid_roles}")

        # Validate Forms mapping to Actions
        action_map = {action.name: action for action in page.actions}
        for form in page.forms:
            if form.submit_action not in action_map:
                raise ValueError(f"Form '{form.name}' on page '{page.name}' refers to undefined action '{form.submit_action}'.")
            action = action_map[form.submit_action]
            if action.api_endpoint:
                endpoint_base = action.api_endpoint.split('{')[0].lower()
                if not any(ep.startswith(endpoint_base) for ep in valid_endpoints):
                    raise ValueError(f"Action '{action.name}' refers to invalid API endpoint '{action.api_endpoint}'.")
        
        # Validate Tables
        for table in page.tables:
            for col in table.columns:
                col_normalized = col.lower().replace(" ", "_")
                if col_normalized not in all_db_fields and not any(f in col_normalized for f in all_db_fields):
                    logger.warning(f"Table '{table.name}' uses column '{col}' which may not directly map to DB fields.")
            
            endpoint_base = table.data_source_endpoint.split('{')[0].lower()
            if not any(ep.startswith(endpoint_base) for ep in valid_endpoints):
                raise ValueError(f"Table '{table.name}' refers to invalid data source endpoint '{table.data_source_endpoint}'.")

    return True
