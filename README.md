# AI Application Compiler

## 1. Problem Statement
Generative AI tools struggle with writing consistent, production-ready full-stack applications in a single pass. When prompted to generate complex applications, Large Language Models (LLMs) frequently hallucinate relationships, orphan database fields, and fail to maintain cross-stack architectural consistency between the frontend, API, and database layers.

This project solves this by treating AI generation as a **Compilation Pipeline**. Instead of generating raw code in a single massive prompt, we generate strictly typed mathematical blueprints, validating and repairing them sequentially at each stage before allowing actual code generation.

## 2. Architecture Overview
The system is divided into two distinct environments:
* **Frontend**: A Next.js 15 App Router interface built with Tailwind CSS and Lucide React iconography for monitoring the compilation lifecycle.
* **Backend**: A heavily modularized FastAPI engine serving the 9-stage compiler orchestration.

**Tech Stack:**
- **Language**: Python 3.11, TypeScript
- **Frameworks**: FastAPI, Next.js 15
- **Data Validation**: Pydantic v2
- **State Management**: React Hooks
- **Deployment**: Docker, Render, Vercel

## 3. Compiler-Style Pipeline
The core innovation is the sequential `PipelineOrchestrator`, which enforces complete stage isolation.

1. **Intent Extraction**: Parses abstract English prompts into strict JSON requirements.
2. **System Design**: Drafts logical pages, flows, and feature components.
3. **Database Schema**: Generates normalized SQL tables with explicitly mapped relations.
4. **API Schema**: Designs RESTful endpoints ensuring request bodies logically map to database columns.
5. **UI Schema**: Translates routes into structured interface action maps.
6. **Auth Schema**: Defines granular RBAC permissions and maps protected frontend routes to valid intent roles.

## 4. Validation & Intelligent Repair System
To prevent hallucination cascades, the system utilizes a programmatic validation engine:
* **Cross-Schema Rules**: The engine mathematically guarantees API request fields exist in the DB schema, UI forms map to actual API endpoints, and Auth routes correspond to valid UI pages.
* **Intelligent Repair Engine**: If a schema fails validation, the system *does not* brute-force a full regeneration. Instead, it extracts the exact `ValueError` (e.g., "Hallucinated database column 'ghost'") and executes deterministic python patches or targeted LLM auto-repairs to surgically fix the specific Abstract Syntax Tree (AST) node.

## 5. Runtime Execution Awareness
Before the pipeline finishes, the **Runtime Simulator** executes a dry-run boot sequence of the generated architecture. It simulates SQLAlchemy metadata loads and FastAPI router tree construction to catch framework-level crashing bugs (like duplicated endpoint paths or missing table names) that purely logical validation might miss.

## 6. Tradeoffs
* **Latency vs. Reliability**: Running a 9-stage pipeline with validation checks introduces higher latency (5-15 seconds per compilation) compared to a single-shot LLM prompt. However, it guarantees 100% structural consistency.
* **Rigidity vs. Creativity**: Enforcing strict Pydantic structures heavily restricts the LLM from writing "creative" non-standard architectures, optimizing strictly for predictable, scalable REST/CRUD patterns.

## 7. Cost vs. Quality Decisions
* **Partial Regeneration**: By using deterministic patching for repairs (e.g. stripping invalid roles via list comprehensions) rather than passing the schema back to the LLM, we save thousands of tokens per compilation attempt.
* **Deterministic Defaulting**: The system aggressively falls back to basic string/UUID types for missing data fields during repair rather than spinning up multi-turn conversational agents to debate architectural choices.

## 8. Setup Instructions

### Backend (FastAPI)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
echo "OPENAI_API_KEY=your_key_here" > .env
echo "LLM_MODEL=gpt-4o-mini" >> .env

# Run development server
uvicorn app.main:app --reload
```

### Frontend (Next.js)
```bash
cd frontend
npm install

# Create .env.local file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

## 9. Deployment Instructions

### Backend (Render)
1. Push the repository to GitHub.
2. In Render, select **New > Blueprint**.
3. Select this repository. Render will automatically read `backend/render.yaml` and deploy the Dockerized FastAPI instance.
4. Provide the `OPENAI_API_KEY` environment variable in the dashboard.

### Frontend (Vercel)
1. In Vercel, select **Add New Project**.
2. Select this repository and set the Root Directory to `frontend`.
3. Vercel will automatically consume `vercel.json`.
4. Set the `NEXT_PUBLIC_API_URL` environment variable to your deployed Render URL.
5. Click **Deploy**.

## 10. Example Outputs
**Input**: *"Build a CRM for real estate agents with contacts, property listings, and premium analytics."*

**Pipeline Output Package**:
```json
{
  "executable": true,
  "simulated_db_models": ["users", "contacts", "properties", "analytics_events"],
  "simulated_api_routes": ["GET /api/v1/properties", "POST /api/v1/contacts"],
  "compilation_errors": []
}
```
*The output package contains the complete, validated schema configurations ready for final code generation.*

## 11. Evaluation Metrics
The system includes a built-in evaluation framework (`backend/scripts/eval_runner.py`) testing 20 diverse prompts (10 standard, 10 hostile edge cases).

**Target Benchmarks**:
* **Overall Success Rate**: > 95% compilation pass rate.
* **Edge-Case Resilience**: Handles hostile, vague, or impossible prompts by generating standard default architectures or requesting clarification via the `IntentSchema`.
* **Validation Trapping**: 100% of hallucinated fields trapped by the cross-schema Engine.
* **Repair Success**: > 90% of structural errors repaired deterministically without expensive LLM fallback operations.
