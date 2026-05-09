import asyncio
import json
import csv
import os
import sys
from datetime import datetime

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline.orchestrator import PipelineOrchestrator
from app.utils.logger import get_logger
from dotenv import load_dotenv

load_dotenv()
logger = get_logger("eval_runner")

DATASET_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datasets", "eval_prompts.json")
METRICS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "metrics")

class EvaluationFramework:
    def __init__(self):
        self.orchestrator = PipelineOrchestrator()
        self.results = []
        os.makedirs(METRICS_DIR, exist_ok=True)

    def load_dataset(self):
        with open(DATASET_PATH, 'r') as f:
            return json.load(f)

    async def run_evaluation(self):
        dataset = self.load_dataset()
        prompts = []
        
        for p in dataset.get("normal", []):
            prompts.append({"type": "normal", "prompt": p})
        for p in dataset.get("edge_cases", []):
            prompts.append({"type": "edge_case", "prompt": p})
            
        logger.info(f"Loaded {len(prompts)} prompts for evaluation.")
        
        for idx, item in enumerate(prompts):
            prompt = item["prompt"]
            prompt_type = item["type"]
            
            logger.info(f"Evaluating {idx+1}/{len(prompts)} [{prompt_type}]: {prompt[:50]}...")
            
            # Run pipeline
            pkg = await self.orchestrator.compile_app(prompt)
            
            # Safely extract metrics
            val_issues = len(pkg.validation_report.issues) if pkg.validation_report else 0
            repair_count = len(pkg.repair_report.actions_taken) if pkg.repair_report else 0
            runtime_executable = pkg.execution_report.executable if pkg.execution_report else False
            retries = sum([m.retries_used for m in pkg.metrics.values()])
            
            result = {
                "id": idx + 1,
                "type": prompt_type,
                "prompt": prompt,
                "success": pkg.is_ready_for_generation,
                "validation_failures": val_issues,
                "repair_count": repair_count,
                "runtime_executable": runtime_executable,
                "latency_sec": pkg.total_duration_seconds,
                "retries": retries
            }
            
            self.results.append(result)
            
        self.generate_reports()

    def generate_reports(self):
        logger.info("Aggregating metrics and generating reports...")
        
        total = len(self.results)
        successes = sum(1 for r in self.results if r["success"])
        success_rate = (successes / total) * 100 if total > 0 else 0
        
        avg_latency = sum(r["latency_sec"] for r in self.results) / total if total > 0 else 0
        total_repairs = sum(r["repair_count"] for r in self.results)
        total_validation_failures = sum(r["validation_failures"] for r in self.results)
        
        # Calculate normal vs edge success rate
        normal_total = sum(1 for r in self.results if r["type"] == "normal")
        normal_success = sum(1 for r in self.results if r["type"] == "normal" and r["success"])
        edge_total = sum(1 for r in self.results if r["type"] == "edge_case")
        edge_success = sum(1 for r in self.results if r["type"] == "edge_case" and r["success"])
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "total_evaluated": total,
            "overall_success_rate": f"{success_rate:.2f}%",
            "normal_prompt_success_rate": f"{(normal_success/normal_total*100) if normal_total > 0 else 0:.2f}%",
            "edge_case_success_rate": f"{(edge_success/edge_total*100) if edge_total > 0 else 0:.2f}%",
            "average_latency_sec": round(avg_latency, 2),
            "total_validation_failures": total_validation_failures,
            "total_repairs_executed": total_repairs,
            "results": self.results
        }
        
        # Save JSON Report
        json_path = os.path.join(METRICS_DIR, "eval_report.json")
        with open(json_path, 'w') as f:
            json.dump(summary, f, indent=2)
            
        # Save CSV Export
        csv_path = os.path.join(METRICS_DIR, "eval_report.csv")
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=["id", "type", "prompt", "success", "validation_failures", "repair_count", "runtime_executable", "latency_sec", "retries"])
            writer.writeheader()
            for r in self.results:
                writer.writerow(r)
                
        logger.info(f"Evaluation complete! Reports saved to: {METRICS_DIR}")

if __name__ == "__main__":
    asyncio.run(EvaluationFramework().run_evaluation())
