from app.schemas.database import DatabaseSchema
from app.schemas.api import ApiSchema
from app.schemas.ui import UiSchema
from app.schemas.auth import AuthSchema
from app.schemas.runtime import ExecutionReport, ExecutionError
from app.utils.logger import get_logger

logger = get_logger(__name__)

class RuntimeSimulator:
    """
    Simulates the compilation and execution of the final application schemas.
    Verifies that the generated definitions can logically be instantiated as
    real DB models, API routers, and Frontend pages without structural crashing.
    """
    def simulate_execution(self, db_schema: DatabaseSchema, api_schema: ApiSchema, ui_schema: UiSchema, auth_schema: AuthSchema) -> ExecutionReport:
        errors = []
        loaded_models = []
        registered_routes = []
        generated_pages = []

        logger.info("Starting Runtime Execution Simulation...")

        # 1. Simulate DB Model Loading
        try:
            table_names = set()
            for table in db_schema.tables:
                if not table.name:
                    raise ValueError("Table is missing a valid name identifier.")
                if table.name in table_names:
                    raise ValueError(f"SQLAlchemy compile error: Table '{table.name}' defined multiple times.")
                table_names.add(table.name)
                loaded_models.append(table.name)
        except Exception as e:
            errors.append(ExecutionError(stage="DB_LOADING", error=str(e)))

        # 2. Simulate API Registration
        try:
            for endpoint in api_schema.endpoints:
                if not endpoint.path.startswith("/"):
                    raise ValueError(f"FastAPI router error: Endpoint path '{endpoint.path}' must start with '/'.")
                # Detect route overlaps simulating router tree building
                route_key = f"{endpoint.method.value} {endpoint.path}"
                if route_key in registered_routes:
                    raise ValueError(f"FastAPI router conflict: {route_key} is registered twice.")
                registered_routes.append(route_key)
        except Exception as e:
            errors.append(ExecutionError(stage="API_REGISTRATION", error=str(e)))

        # 3. Simulate Frontend Page Generation
        try:
            for page in ui_schema.pages:
                if not page.route.startswith("/"):
                    raise ValueError(f"Next.js app router error: Page route '{page.route}' must start with '/'.")
                generated_pages.append(f"{page.name} ({page.route})")
        except Exception as e:
            errors.append(ExecutionError(stage="FRONTEND_GENERATION", error=str(e)))

        # 4. Route Consistency / Integration
        try:
            ui_routes = [p.route for p in ui_schema.pages]
            for route in auth_schema.protected_routes.keys():
                if route not in ui_routes:
                    errors.append(ExecutionError(stage="ROUTE_CONSISTENCY", error=f"Auth middleware guards undefined UI route: {route}"))
        except Exception as e:
            errors.append(ExecutionError(stage="ROUTE_CONSISTENCY", error=str(e)))

        is_executable = len(errors) == 0

        if is_executable:
            logger.info("Simulation Successful: All modules are fully executable.")
        else:
            logger.error(f"Simulation Failed: Encountered {len(errors)} compilation errors.")

        return ExecutionReport(
            executable=is_executable,
            compilation_errors=errors,
            simulated_db_models=loaded_models,
            simulated_api_routes=registered_routes,
            simulated_frontend_pages=generated_pages
        )
