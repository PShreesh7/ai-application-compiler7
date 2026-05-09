import asyncio
import os
import sys

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.orchestrator import PipelineOrchestrator
from app.utils.logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("test_orchestrator")

async def main():
    if os.getenv("OPENAI_API_KEY", "dummy-key") == "dummy-key":
        logger.warning("OPENAI_API_KEY not set. Generation steps will fail.")
        
    orchestrator = PipelineOrchestrator()
    prompt = "Build a CRM for real estate agents with contacts, property listings, and premium analytics."
    
    logger.info("========================================")
    logger.info(f"Initiating full compilation pipeline for prompt:\n'{prompt}'")
    logger.info("========================================")
    
    pkg = await orchestrator.compile_app(prompt)
    
    logger.info("\n========================================")
    logger.info("PIPELINE EXECUTION METRICS")
    logger.info("========================================")
    for stage, metrics in pkg.metrics.items():
        status = "PASS" if metrics.success else "FAIL"
        logger.info(f"[{status}] {stage.ljust(22)} | {metrics.duration_seconds}s")
        if not metrics.success:
            logger.error(f"       -> ERROR: {metrics.error_message}")
            
    logger.info(f"\nTOTAL PIPELINE DURATION: {pkg.total_duration_seconds}s")
    logger.info(f"READY FOR CODE GENERATION: {pkg.is_ready_for_generation}")

if __name__ == "__main__":
    asyncio.run(main())
