import json
from app.schemas.intent import IntentSchema
from app.schemas.design import SystemDesignSchema
from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.schemas.ui import UiSchema
from app.schemas.auth import AuthSchema

# Example Valid Intent Schema
valid_intent = IntentSchema(
    app_name="TaskMaster",
    app_type="WEB_APP",
    features=["Task management", "User auth", "Teams"],
    roles=["admin", "user", "manager"],
    entities=["Task", "User", "Team"],
    assumptions=["Email is used for auth"],
    clarification_needed=False,
    clarification_questions=[]
)

# Example Valid System Design Schema
valid_design = SystemDesignSchema(
    pages=[{"name": "Dashboard", "description": "Main task view", "route": "/dashboard"}],
    flows=["User logs in -> views tasks -> creates task"],
    components=[{"name": "TaskCard", "description": "Displays a single task", "reusable": True}],
    entities=["Task", "User", "Team"],
    permissions={"admin": ["manage_users"], "user": ["create_task"]}
)

# Example Valid Database Schema
valid_database = DatabaseSchema(
    tables=[
        {
            "name": "users",
            "fields": [
                {"name": "id", "type": "UUID", "is_primary_key": True, "is_nullable": False, "is_unique": True},
                {"name": "email", "type": "STRING", "is_primary_key": False, "is_nullable": False, "is_unique": True}
            ],
            "relationships": []
        }
    ]
)

# Example Valid API Schema
valid_api = ApiSchema(
    endpoints=[
        {
            "path": "/api/v1/tasks",
            "method": "GET",
            "description": "Fetch all tasks for the logged in user",
            "request_schema": None,
            "response_schema": {"type": "array", "items": {"type": "object"}},
            "auth_required": True,
            "allowed_roles": ["user", "admin"]
        }
    ]
)

# Example Valid UI Schema
valid_ui = UiSchema(
    layouts=["DashboardLayout", "AuthLayout"],
    pages=[
        {
            "name": "Dashboard",
            "route": "/dashboard",
            "layout": "DashboardLayout",
            "forms": [],
            "tables": [
                {
                    "name": "TaskTable",
                    "columns": ["Title", "Status", "Due Date"],
                    "data_source_endpoint": "/api/v1/tasks"
                }
            ],
            "actions": []
        }
    ]
)

# Example Valid Auth Schema
valid_auth = AuthSchema(
    roles=["admin", "user"],
    permissions={
        "admin": ["read_all", "write_all"],
        "user": ["read_own", "write_own"]
    },
    protected_routes=["/dashboard", "/settings"]
)

if __name__ == "__main__":
    print("Intent JSON:", valid_intent.model_dump_json(indent=2))
    print("Design JSON:", valid_design.model_dump_json(indent=2))
    print("Database JSON:", valid_database.model_dump_json(indent=2))
    print("API JSON:", valid_api.model_dump_json(indent=2))
    print("UI JSON:", valid_ui.model_dump_json(indent=2))
    print("Auth JSON:", valid_auth.model_dump_json(indent=2))
