import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.validators.engine.core import ValidationEngine
from app.schemas.intent import IntentSchema
from app.schemas.database import DatabaseSchema, DbTable, DbField, DbRelationship
from app.schemas.api import ApiSchema, ApiEndpoint
from app.schemas.ui import UiSchema, UiPage, UiForm, UiAction
from app.schemas.auth import AuthSchema
from app.schemas.enums import AppType, FieldType, HttpMethod, RelationshipType
from app.utils.logger import get_logger

logger = get_logger("test_validation_engine")

def run_tests():
    engine = ValidationEngine()
    
    logger.info("--- Testing Cross-Schema Validation Engine ---")
    
    # Intentionally broken schemas to trigger ALL rule violations
    intent = IntentSchema(
        app_name="BuggyApp",
        app_type=AppType.WEB_APP,
        features=["login"],
        roles=["admin"],
        entities=["User"],
        clarification_needed=False
    )
    
    db_schema = DatabaseSchema(
        tables=[
            DbTable(
                name="users",
                fields=[DbField(name="id", type=FieldType.UUID, is_primary_key=True)],
                relationships=[DbRelationship(type=RelationshipType.ONE_TO_MANY, target_table="ghost_table", foreign_key="ghost_id")]
            )
        ]
    )
    
    api_schema = ApiSchema(
        endpoints=[
            ApiEndpoint(
                path="/api/users",
                method=HttpMethod.POST,
                description="Create user",
                request_schema={"type": "object", "properties": {"hallucinated_field": {"type": "string"}}},
                response_schema={"type": "object"},
                auth_required=True,
                allowed_roles=["admin"]
            )
        ]
    )
    
    ui_schema = UiSchema(
        layouts=["Main"],
        pages=[
            UiPage(
                name="Dashboard",
                route="/dashboard",
                layout="Main",
                actions=[UiAction(name="SubmitGhost", trigger="click", api_endpoint="/api/ghost_endpoint")],
                forms=[UiForm(name="GhostForm", fields=["ghost"], submit_action="SubmitGhost")]
            )
        ]
    )
    
    auth_schema = AuthSchema(
        roles=["admin", "super_ghost_admin"],
        permissions={},
        protected_routes={"/ghost_route": ["admin"]},
        feature_gates={},
        premium_features=[]
    )
    
    report = engine.run_full_validation(intent, db_schema, api_schema, ui_schema, auth_schema)
    print(report.model_dump_json(indent=2))

if __name__ == "__main__":
    run_tests()
