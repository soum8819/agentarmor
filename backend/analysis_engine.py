"""
Core analysis engine: builds the prompt, calls Claude, parses structured output.
"""

import json
import os
from anthropic import Anthropic

from owasp_frameworks import LLM_TOP_10_2025, AGENTIC_TOP_10_2026, FRAMEWORK_MAPPING
from models import AgentProfile, AnalysisResult

SONNET_MODEL = "claude-sonnet-4-6"
OPUS_MODEL = "claude-opus-4-6"

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


def _frameworks_block() -> str:
    agentic_lines = "\n".join(
        f"- {code}: {v['name']} — {v['summary']}"
        for code, v in AGENTIC_TOP_10_2026.items()
    )
    llm_lines = "\n".join(
        f"- {code}: {v['name']} — {v['summary']}"
        for code, v in LLM_TOP_10_2025.items()
    )
    return (
        "## OWASP Top 10 for Agentic Applications 2026 (ASI01-ASI10)\n"
        f"{agentic_lines}\n\n"
        "## OWASP Top 10 for LLM Applications 2025 (LLM01-LLM10)\n"
        f"{llm_lines}\n"
    )


SYSTEM_PROMPT = f"""You are a senior AI security architect performing a security posture
assessment of an enterprise AI agent deployment. You evaluate against TWO OWASP
frameworks simultaneously:

{_frameworks_block()}

## Your task

Given a structured agent profile (and optional free-text architecture description),
produce a security posture assessment as a SINGLE JSON object (no markdown fences,
no preamble, no commentary outside the JSON) matching exactly this schema:

{{
  "agent_name": string,
  "overall_posture_score": integer 0-100 (100 = excellent posture, 0 = severe risk),
  "overall_summary": string (2-4 sentences, executive tone),
  "agentic_framework_scores": [
    {{
      "code": "ASI01" ... "ASI10",  // ALL 10 must be present
      "name": string,
      "risk_level": "Critical" | "High" | "Medium" | "Low" | "Not Applicable",
      "rationale": string (1-3 sentences, specific to THIS agent's profile),
      "key_findings": [string, ...]  // 0-3 short bullet findings, can be empty
    }}, ... (exactly 10 entries, ASI01 through ASI10, in order)
  ],
  "llm_framework_scores": [
    {{ same shape, codes LLM01 through LLM10, exactly 10 entries, in order }}
  ],
  "remediation_roadmap": [
    {{
      "priority": "P0" | "P1" | "P2",
      "related_codes": [string, ...],  // e.g. ["ASI02", "LLM06"]
      "action": string (specific, actionable),
      "rationale": string (why this matters for THIS agent)
    }}, ... (4-8 items total, ordered P0 first)
  ]
}}

## Scoring guidance

- Risk level reflects the LIKELIHOOD and IMPACT given THIS agent's specific
  configuration (autonomy level, tools, data sensitivity, human oversight, memory/RAG,
  multi-agent, code execution) — not a generic rating of the category.
- "Not Applicable" is valid when a category genuinely does not apply (e.g. ASI07
  Insecure Inter-Agent Communication is N/A for a single-agent system with no
  agent-to-agent messaging).
- An agent with high autonomy + broad tool permissions + regulated data + no human
  approval gate should score severely on ASI02, ASI03, ASI09, LLM06.
- An agent with memory/RAG should be evaluated on ASI06 and LLM08; without it, those
  should generally be Low or Not Applicable.
- An agent that executes code should be evaluated seriously on ASI05 and LLM05.
- Multi-agent systems must be evaluated on ASI07 and ASI08; single-agent systems
  should generally score these Low or Not Applicable.
- overall_posture_score should reflect the worst-case exposure, not an average —
  a single Critical finding should meaningfully depress the score even if other
  categories are Low.
- Be specific and grounded in the profile provided. Do not pad with generic advice.
- Output ONLY the JSON object. No markdown code fences, no leading/trailing text.
"""


def build_user_prompt(profile: AgentProfile) -> str:
    tools_desc = (
        "\n".join(f"  - {t.name} (permission: {t.permission_level})" for t in profile.tools)
        or "  - (none specified)"
    )
    lines = [
        f"Agent name: {profile.agent_name}",
        f"Agent type: {profile.agent_type.value}",
        f"Autonomy level: {profile.autonomy_level.value}",
        f"Data sensitivity: {profile.data_sensitivity.value}",
        f"Model provider: {profile.llm_provider or 'not specified'}",
        f"Has memory or RAG: {profile.has_memory_or_rag}",
        f"Multi-agent (communicates with other agents): {profile.multi_agent}",
        f"Executes code: {profile.executes_code}",
        f"Human approval required for sensitive actions: {profile.human_approval_for_sensitive_actions}",
        "Tools/integrations:",
        tools_desc,
    ]
    if profile.additional_context:
        lines.append("\nAdditional architecture description (free text from user):")
        lines.append(profile.additional_context)
    return "\n".join(lines)


def analyze_agent(profile: AgentProfile, model: str = SONNET_MODEL) -> AnalysisResult:
    user_prompt = build_user_prompt(profile)

    response = client.messages.create(
        model=model,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw_text = "".join(
        block.text for block in response.content if block.type == "text"
    ).strip()

    # Defensive: strip accidental code fences
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Model did not return valid JSON: {e}\nRaw output: {raw_text[:1000]}")

    return AnalysisResult(**data)


def get_framework_mapping() -> dict:
    return FRAMEWORK_MAPPING
