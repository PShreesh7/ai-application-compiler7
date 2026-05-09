import asyncio
import os
import sys

# Add backend to path so we can run directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.validators.engine.core import ValidationEngine
from app.repair.engine.core import RepairEngine
from app.schemas.intent import IntentSchema
from app.schemas.database import DatabaseSchema, DbTable, DbField, DbRelationship
from app.schemas.api import ApiSchema, ApiEndpoint
from app.schemas.ui import UiSchema, UiPage, UiForm, UiAction
from app.schemas.auth import AuthSchema
from app.schemas.enums import AppType, FieldType, HttpMethod, RelationshipType
from app.utils.logger import get_logger

logger = get_logger("test_repair_engine")

async def main():
    validator = ValidationEngine()
    repairer = RepairEngine()
    
    logger.info("--- Phase 1: Generating Broken Schemas ---")
    
    intent = IntentSchema(app_name="BuggyApp", app_type=AppType.WEB_APP, features=["login"], roles=["admin"], entities=["User"], clarification_needed=False)
    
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
                path="/api/users", method=HttpMethod.POST, description="Create",
                request_schema={"type": "object", "properties": {"hallucinated_field": {"type": "string"}}},
                response_schema={"type": "object"}, auth_required=True, allowed_roles=["admin"]
            )
        ]
    )
    
    ui_schema = UiSchema(
        layouts=["Main"],
        pages=[
            UiPage(
                name="Dashboard", route="/dashboard", layout="Main", allowed_roles=["admin"],
                actions=[UiAction(name="SubmitGhost", trigger="click", api_endpoint="/api/ghost_endpoint")],
                forms=[UiForm(name="GhostForm", fields=["ghost"], submit_action="SubmitGhost")]
            )
        ]
    )
    
    auth_schema = AuthSchema(
        roles=["admin", "super_ghost_admin"], permissions={}, protected_routes={"/ghost_route": ["admin"]}, feature_gates={}, premium_features=[]
    )
    
    report = validator.run_full_validation(intent, db_schema, api_schema, ui_schema, auth_schema)
    logger.error(f"Validation failed with {len(report.issues)} issues!")
    
    logger.info("--- Phase 2: Running Intelligent Isolated Repair ---")
    repair_report = await repairer.execute_repairs(report, db_schema, api_schema, ui_schema, auth_schema)
    
    print("\n[ REPAIR ACTIONS TAKEN ]")
    for action in repair_report.actions_taken:
        print(f"[{action.confidence_score}] {action.action_type} -> {action.description}")

    logger.info("\n--- Phase 3: Re-Validating Repaired Schemas ---")
    final_report = validator.run_full_validation(
        intent,
        repair_report.repaired_schemas["db_schema"],
        repair_report.repaired_schemas["api_schema"],
        repair_report.repaired_schemas["ui_schema"],
        repair_report.repaired_schemas["auth_schema"]
    )
    
    if final_report.is_valid:
        logger.info("SUCCESS! All schemas are strictly consistent.")
    else:
        logger.error(f"STILL BROKEN! {len(final_report.issues)} issues remain.")

if __name__ == "__main__":
    asyncio.run(main())
