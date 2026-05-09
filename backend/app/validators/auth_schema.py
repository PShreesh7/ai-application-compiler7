from app.schemas.auth import AuthSchema
from app.schemas.intent import IntentSchema
from app.schemas.ui import UiSchema
from app.utils.logger import get_logger

logger = get_logger(__name__)

def validate_auth_schema(auth_schema: AuthSchema, intent: IntentSchema, ui_schema: UiSchema) -> bool:
    valid_roles = set(r.lower() for r in intent.roles)
    
    # Check roles consistency
    for role in auth_schema.roles:
        if role.lower() not in valid_roles:
            raise ValueError(f"Auth schema defines role '{role}' not present in IntentSchema. Valid: {valid_roles}")
            
    # Every protected route must map to valid roles
    ui_routes = set(p.route for p in ui_schema.pages)
    for route, roles in auth_schema.protected_routes.items():
        if route not in ui_routes:
            logger.warning(f"Protected route '{route}' not found in UiSchema routes.")
        for role in roles:
            if role.lower() not in valid_roles:
                raise ValueError(f"Protected route '{route}' maps to invalid role '{role}'. Valid roles: {valid_roles}")
                
    # Premium features gated correctly
    for feat in auth_schema.premium_features:
        if feat not in auth_schema.feature_gates:
            raise ValueError(f"Premium feature '{feat}' must be explicitly gated in feature_gates mapping to valid roles.")
            
    return True
