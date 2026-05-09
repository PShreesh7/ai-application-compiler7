import time
import asyncio
from typing import Any

from app.schemas.orchestrator import AppConfigurationPackage, StageMetrics
from app.utils.llm import LLMService
from app.utils.logger import get_logger

from app.pipeline.intent import IntentExtractionService
from app.pipeline.design import SystemDesignService
from app.pipeline.schema import DatabaseSchemaService
from app.pipeline.api_schema import ApiSchemaService
from app.pipeline.ui_schema import UiSchemaService
from app.pipeline.auth_schema import AuthSchemaService

from app.validators.engine.core import ValidationEngine
from app.repair.engine.core import RepairEngine
from app.runtime.simulation import RuntimeSimulator

logger = get_logger(__name__)

class PipelineOrchestrator:
    """
    Central Orchestrator to execute the 9-stage AI Compiler pipeline sequentially.
    Handles stage isolation, timing metrics, error routing, and schema accumulation.
    """
    def __init__(self, llm_service: LLMService = None):
        self.llm = llm_service or LLMService()
        
        # Init independent modules
        self.intent_service = IntentExtractionService(self.llm)
        self.design_service = SystemDesignService(self.llm)
        self.db_service = DatabaseSchemaService(self.llm)
        self.api_service = ApiSchemaService(self.llm)
        self.ui_service = UiSchemaService(self.llm)
        self.auth_service = AuthSchemaService(self.llm)
        
        self.validation_engine = ValidationEngine()
        self.repair_engine = RepairEngine(self.llm)
        self.runtime_simulator = RuntimeSimulator()

    async def _execute_stage(self, stage_name: str, pkg: AppConfigurationPackage, func, *args, **kwargs) -> Any:
        logger.info(f"--- Starting Stage: {stage_name} ---")
        start_time = time.time()
        metrics = StageMetrics(stage_name=stage_name)
        
        try:
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
                
            metrics.success = True
            logger.info(f"--- Completed Stage: {stage_name} successfully. ---")
            return result
        except Exception as e:
            metrics.success = False
            metrics.error_message = str(e)
            logger.error(f"--- Stage Failed: {stage_name} - {str(e)} ---")
            raise
        finally:
            metrics.duration_seconds = round(time.time() - start_time, 2)
            pkg.metrics[stage_name] = metrics

    async def compile_app(self, user_prompt: str) -> AppConfigurationPackage:
        overall_start = time.time()
        pkg = AppConfigurationPackage(app_name="Pending")
        
        try:
            pkg.intent = await self._execute_stage("IntentExtraction", pkg, self.intent_service.extract_intent, user_prompt)
            pkg.app_name = pkg.intent.app_name
            
            pkg.design = await self._execute_stage("SystemDesign", pkg, self.design_service.generate_design, pkg.intent)
            pkg.db_schema = await self._execute_stage("DatabaseSchema", pkg, self.db_service.generate_schema, pkg.design)
            pkg.api_schema = await self._execute_stage("ApiSchema", pkg, self.api_service.generate_api_schema, pkg.intent, pkg.design, pkg.db_schema)
            pkg.ui_schema = await self._execute_stage("UiSchema", pkg, self.ui_service.generate_ui_schema, pkg.intent, pkg.design, pkg.db_schema, pkg.api_schema)
            pkg.auth_schema = await self._execute_stage("AuthSchema", pkg, self.auth_service.generate_auth_schema, pkg.intent, pkg.design, pkg.ui_schema)
            
            def run_validation():
                return self.validation_engine.run_full_validation(pkg.intent, pkg.db_schema, pkg.api_schema, pkg.ui_schema, pkg.auth_schema)
                
            pkg.validation_report = await self._execute_stage("Validation", pkg, run_validation)
            
            if not pkg.validation_report.is_valid:
                logger.warning("Validation failed. Routing schemas to Intelligent Repair Engine...")
                repair_report = await self._execute_stage(
                    "Repair", pkg, self.repair_engine.execute_repairs,
                    pkg.validation_report, pkg.db_schema, pkg.api_schema, pkg.ui_schema, pkg.auth_schema
                )
                pkg.repair_report = repair_report
                
                # Hydrate patched schemas
                pkg.db_schema = repair_report.repaired_schemas["db_schema"]
                pkg.api_schema = repair_report.repaired_schemas["api_schema"]
                pkg.ui_schema = repair_report.repaired_schemas["ui_schema"]
                pkg.auth_schema = repair_report.repaired_schemas["auth_schema"]
                
                # Re-validate recursively
                pkg.validation_report = await self._execute_stage("PostRepairValidation", pkg, run_validation)
                if not pkg.validation_report.is_valid:
                    raise ValueError("Critical Architecture Error: Schemas still inconsistent after repair sequence.")
            
            def run_simulation():
                return self.runtime_simulator.simulate_execution(pkg.db_schema, pkg.api_schema, pkg.ui_schema, pkg.auth_schema)
                
            pkg.execution_report = await self._execute_stage("RuntimeSimulation", pkg, run_simulation)
            
            if pkg.execution_report.executable:
                pkg.is_ready_for_generation = True
            else:
                raise ValueError("Runtime Simulation Failed: Schemas structurally un-executable.")
                
        except Exception as e:
            logger.critical(f"Compilation Halted: {str(e)}")
            pkg.is_ready_for_generation = False
            
        finally:
            pkg.total_duration_seconds = round(time.time() - overall_start, 2)
            
        return pkg
