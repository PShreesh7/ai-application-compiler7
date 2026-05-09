from app.schemas.api import ApiSchema
from app.schemas.database import DatabaseSchema
from app.schemas.intent import IntentSchema
from app.utils.logger import get_logger

logger = get_logger(__name__)

def validate_api_schema(api_schema: ApiSchema, db_schema: DatabaseSchema, intent: IntentSchema) -> bool:
    """
    Validates that:
    1. Role permissions match the roles defined in the intent schema.
    2. Endpoint fields (request_schema properties) exist in the DB schema.
    """
    valid_roles = set(r.lower() for r in intent.roles)
    
    # Map valid fields per table to check schemas
    table_fields = {t.name.lower(): set(f.name.lower() for f in t.fields) for t in db_schema.tables}
    valid_tables = set(table_fields.keys())

    for endpoint in api_schema.endpoints:
        # 1. Validate Roles
        for role in endpoint.allowed_roles:
            if role.lower() not in valid_roles:
                raise ValueError(f"Endpoint '{endpoint.path}' allows invalid role '{role}'. Valid roles are: {valid_roles}")
        
        # 2. Validate request schema fields against tables
        # Find which table this endpoint targets based on the path
        matched_table = None
        for table in valid_tables:
            if table in endpoint.path.lower():
                matched_table = table
                break
                
        # If we matched a table and a request_schema with 'properties' exists, ensure fields are valid.
        if matched_table and endpoint.request_schema:
            props = endpoint.request_schema.get("properties", {})
            for field_name in props.keys():
                if field_name.lower() not in table_fields[matched_table]:
                    raise ValueError(f"Endpoint '{endpoint.path}' request_schema uses field '{field_name}' not found in DB table '{matched_table}'.")

    return True
