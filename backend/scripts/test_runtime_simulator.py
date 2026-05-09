import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.runtime.simulation import RuntimeSimulator
from app.schemas.database import DatabaseSchema, DbTable, DbField
from app.schemas.api import ApiSchema, ApiEndpoint
from app.schemas.ui import UiSchema, UiPage
from app.schemas.auth import AuthSchema
from app.schemas.enums import FieldType, HttpMethod
from app.utils.logger import get_logger

logger = get_logger("test_runtime")

def test_simulation():
    simulator = RuntimeSimulator()
    
    logger.info("--- Testing Executable Schemas ---")
    
    db_schema = DatabaseSchema(
        tables=[DbTable(name="users", fields=[DbField(name="id", type=FieldType.UUID, is_primary_key=True)])]
    )
    
    api_schema = ApiSchema(
        endpoints=[ApiEndpoint(path="/api/users", method=HttpMethod.GET, description="List", response_schema={}, auth_required=False, allowed_roles=[])]
    )
    
    ui_schema = UiSchema(
        layouts=[],
        pages=[UiPage(name="Home", route="/home", layout="main")]
    )
    
    auth_schema = AuthSchema(
        roles=["user"], permissions={}, protected_routes={"/home": ["user"]}, feature_gates={}, premium_features=[]
    )
    
    report1 = simulator.simulate_execution(db_schema, api_schema, ui_schema, auth_schema)
    print("Test 1 (Valid) Result:\n", report1.model_dump_json(indent=2))
    
    logger.info("\n--- Testing Broken Compilation ---")
    
    broken_api = ApiSchema(
        endpoints=[
            ApiEndpoint(path="/api/users", method=HttpMethod.GET, description="List", response_schema={}, auth_required=False),
            ApiEndpoint(path="/api/users", method=HttpMethod.GET, description="Collision", response_schema={}, auth_required=False)
        ]
    )
    
    report2 = simulator.simulate_execution(db_schema, broken_api, ui_schema, auth_schema)
    print("Test 2 (Broken) Result:\n", report2.model_dump_json(indent=2))

if __name__ == "__main__":
    test_simulation()
