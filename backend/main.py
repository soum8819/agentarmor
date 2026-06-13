"""
Agent Security Posture Analyzer — FastAPI backend.

Endpoints:
  POST /analyze            -> run a security posture analysis on an agent profile
  GET  /frameworks          -> return the OWASP framework reference data
  GET  /frameworks/mapping  -> return cross-framework mapping (ASI <-> LLM)
  GET  /health              -> health check
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import AgentProfile, AnalysisResult
from analysis_engine import analyze_agent, get_framework_mapping, SONNET_MODEL
from owasp_frameworks import LLM_TOP_10_2025, AGENTIC_TOP_10_2026

app = FastAPI(
    title="Agent Security Posture Analyzer",
    description=(
        "Scores enterprise AI agent architectures against the OWASP Top 10 for "
        "Agentic Applications 2026 (ASI01-ASI10) and OWASP Top 10 for LLM "
        "Applications 2025 (LLM01-LLM10), with a prioritized remediation roadmap."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten for real deployment
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/frameworks")
def frameworks():
    return {
        "agentic_top_10_2026": AGENTIC_TOP_10_2026,
        "llm_top_10_2025": LLM_TOP_10_2025,
    }


@app.get("/frameworks/mapping")
def frameworks_mapping():
    return get_framework_mapping()


@app.post("/analyze", response_model=AnalysisResult)
def analyze(profile: AgentProfile):
    try:
        result = analyze_agent(profile, model=SONNET_MODEL)
        return result
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")
