# Agent Security Posture Analyzer

Scores enterprise AI agent architectures against two OWASP frameworks simultaneously:

- **OWASP Top 10 for Agentic Applications 2026** (ASI01–ASI10) — published Dec 2025,
  the first OWASP framework specifically for autonomous agent risk (goal hijack, tool
  misuse, identity/privilege abuse, supply chain, code execution, memory poisoning,
  inter-agent comms, cascading failures, human-trust exploitation, rogue agents).
- **OWASP Top 10 for LLM Applications 2025** (LLM01–LLM10) — the established
  LLM-application risk framework (prompt injection, sensitive info disclosure, supply
  chain, data/model poisoning, improper output handling, excessive agency, system
  prompt leakage, vector/embedding weaknesses, misinformation, unbounded consumption).

Input a structured agent profile (type, autonomy level, tools/permissions, data
sensitivity, memory/RAG, multi-agent, code execution, human oversight) plus optional
free-text architecture notes. Claude analyzes the profile against both frameworks and
returns an overall posture score, per-category risk ratings with rationale, and a
prioritized (P0/P1/P2) remediation roadmap.

## Architecture

```
backend/   FastAPI + Pydantic + Anthropic SDK
  owasp_frameworks.py    Reference data for both OWASP frameworks
  models.py              Pydantic models (AgentProfile, AnalysisResult, etc.)
  analysis_engine.py      System prompt + Claude API call + JSON parsing
  benchmark_profiles.py   6 sample agent architectures (low -> high risk)
  run_benchmark.py        Runs all 6 profiles through Sonnet + Opus, compares scores
  main.py                 FastAPI app (/analyze, /frameworks, /health)

frontend/  React + Vite + Tailwind v4 + Recharts
  src/App.jsx             Form + results UI
```

## Setup

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate          # or venv\Scripts\activate on Windows
pip install -r requirements.txt

export ANTHROPIC_API_KEY=sk-ant-...   # your API credit key

uvicorn main:app --reload --port 8000
```

Verify: `curl http://localhost:8000/health` → `{"status":"ok"}`

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the printed local URL (typically `http://localhost:5173`).

The frontend calls the backend at `http://localhost:8000` (hardcoded `API_BASE` in
`src/App.jsx` — change this if you deploy the backend elsewhere).

## Running the benchmark suite

The benchmark suite runs 6 representative agent architectures (internal RAG chatbot,
customer support agent, sales research agent, multi-agent orchestrator, autonomous
DevOps remediation agent, and an autonomous finance approval agent with regulated
data) through both Sonnet (the model used in the live app) and Opus (used as a
validation reference), and reports posture-score deltas and per-category agreement.

```bash
cd backend
export ANTHROPIC_API_KEY=sk-ant-...
python run_benchmark.py                    # summary table to stdout
python run_benchmark.py --save results/    # also writes full JSON per profile/model
python run_benchmark.py --only "devops"    # run a single profile (substring match)
```

Each Sonnet call is ~$0.01–0.03; each Opus call is ~$0.05–0.15 depending on output
length. Running all 6 profiles through both models costs roughly $0.50–1.50 total.

## Cost notes

- `/analyze` (live app) uses `claude-sonnet-4-6`, max_tokens=4000.
- `run_benchmark.py` additionally uses `claude-opus-4-6` as a validation cross-check.
- Both model IDs are defined at the top of `analysis_engine.py` — update there if
  newer model versions become available.

## Extending

- **Add a third framework**: add a dict to `owasp_frameworks.py`, add a corresponding
  `*_framework_scores` field to `AnalysisResult` in `models.py`, extend the system
  prompt schema in `analysis_engine.py`, and add a section in `App.jsx`.
- **Persist results**: `/analyze` currently returns results statelessly. Add a
  database layer (e.g. SQLite via SQLAlchemy) if you want to store analysis history.
- **Auth**: CORS is currently wide open (`allow_origins=["*"]`) for local development —
  tighten before any shared/public deployment.
