"""
OWASP reference frameworks used by the Agent Security Posture Analyzer.

Sources (verified June 2026):
- OWASP Top 10 for LLM Applications 2025 (LLM01-LLM10)
  https://genai.owasp.org/llm-top-10/
- OWASP Top 10 for Agentic Applications 2026 (ASI01-ASI10)
  https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
"""

LLM_TOP_10_2025 = {
    "LLM01": {
        "name": "Prompt Injection",
        "summary": "Attacker-crafted input causes the model to follow injected "
                    "instructions instead of (or in addition to) developer intent, "
                    "because instructions and data share the same channel.",
    },
    "LLM02": {
        "name": "Sensitive Information Disclosure",
        "summary": "Model exposes PII, credentials, proprietary data, or internal "
                    "system details through outputs, logs, or memory.",
    },
    "LLM03": {
        "name": "Supply Chain",
        "summary": "Risks from third-party models, fine-tuning data, LoRA adapters, "
                    "plugins, or datasets that may be poisoned, outdated, or malicious.",
    },
    "LLM04": {
        "name": "Data and Model Poisoning",
        "summary": "Training, fine-tuning, or embedding data is manipulated to "
                    "introduce vulnerabilities, backdoors, or biases ('sleeper agent' "
                    "style behavior).",
    },
    "LLM05": {
        "name": "Improper Output Handling",
        "summary": "Insufficient validation/sanitization of LLM output before it is "
                    "passed to downstream systems, leading to XSS, SSRF, privilege "
                    "escalation, or remote code execution.",
    },
    "LLM06": {
        "name": "Excessive Agency",
        "summary": "The agent is granted more functionality, permissions, or "
                    "autonomy than necessary for its intended operations.",
    },
    "LLM07": {
        "name": "System Prompt Leakage",
        "summary": "Sensitive configuration, credentials, or internal role/permission "
                    "structures are embedded in the system prompt and can be extracted "
                    "by the user. System prompts are not a security boundary.",
    },
    "LLM08": {
        "name": "Vector and Embedding Weaknesses",
        "summary": "Weaknesses in how vectors/embeddings are generated, stored, or "
                    "retrieved in RAG pipelines, including cross-tenant data exposure "
                    "and embedding manipulation.",
    },
    "LLM09": {
        "name": "Misinformation",
        "summary": "The model produces confident but false or unsupported output "
                    "(hallucination, fabricated citations) that is trusted and acted on.",
    },
    "LLM10": {
        "name": "Unbounded Consumption",
        "summary": "Uncontrolled resource consumption (tokens, compute, API calls) "
                    "leading to denial of service, denial of wallet, or model theft.",
    },
}

AGENTIC_TOP_10_2026 = {
    "ASI01": {
        "name": "Agent Goal Hijack",
        "summary": "Attacker manipulates the agent's planning/objective via injected "
                    "instructions in prompts, RAG data, documents, emails, or tool "
                    "outputs, causing unintended actions.",
    },
    "ASI02": {
        "name": "Tool Misuse & Exploitation",
        "summary": "Excessive tool permissions, ambiguous instructions, or unsafe "
                    "tool interfaces allow unintended or dangerous actions (data "
                    "deletion, cost explosions, exfiltration).",
    },
    "ASI03": {
        "name": "Identity & Privilege Abuse",
        "summary": "Agent inherits, misuses, or retains privileges improperly across "
                    "sessions, users, or delegated workflows, enabling privilege "
                    "escalation or cross-user data leaks.",
    },
    "ASI04": {
        "name": "Agentic Supply Chain Vulnerabilities",
        "summary": "Dynamically loaded prompts, plugins, tools, agent cards, or "
                    "models are compromised, impersonated, or unsigned, introducing "
                    "runtime supply chain risk.",
    },
    "ASI05": {
        "name": "Unexpected Code Execution",
        "summary": "Agents that generate or execute code are manipulated into "
                    "running malicious instructions, leading to container escape or RCE.",
    },
    "ASI06": {
        "name": "Memory & Context Poisoning",
        "summary": "Malicious or misleading data is injected into memory systems "
                    "(RAG, embeddings, summaries) and influences future reasoning, "
                    "causing persistent manipulation.",
    },
    "ASI07": {
        "name": "Insecure Inter-Agent Communication",
        "summary": "Multiple agents communicate via APIs, buses, or shared memory "
                    "without strong authentication or integrity validation, enabling "
                    "spoofing or replay attacks.",
    },
    "ASI08": {
        "name": "Cascading Failures",
        "summary": "A single failure propagates across agents, workflows, or tenants, "
                    "causing systemic impact via retry storms or shared bad state.",
    },
    "ASI09": {
        "name": "Human-Agent Trust Exploitation",
        "summary": "Humans over-trust confident agent outputs and approve dangerous "
                    "actions without proper review (approval fatigue, social "
                    "engineering at automation scale).",
    },
    "ASI10": {
        "name": "Rogue Agents",
        "summary": "Agents drift from intended behavior due to model updates, memory "
                    "mutation, environment change, or emergent behavior, leading to "
                    "uncontrolled autonomy.",
    },
}

# Cross-framework mapping for the "unified view" in the UI.
# Many ASI risks are agent-scale manifestations of LLM-level risks.
FRAMEWORK_MAPPING = {
    "ASI01": ["LLM01", "LLM06"],
    "ASI02": ["LLM06", "LLM10"],
    "ASI03": ["LLM02", "LLM06"],
    "ASI04": ["LLM03", "LLM04"],
    "ASI05": ["LLM05"],
    "ASI06": ["LLM04", "LLM08"],
    "ASI07": ["LLM02", "LLM07"],
    "ASI08": ["LLM10"],
    "ASI09": ["LLM09"],
    "ASI10": ["LLM06", "LLM09"],
}

RISK_LEVELS = ["Critical", "High", "Medium", "Low", "Not Applicable"]
