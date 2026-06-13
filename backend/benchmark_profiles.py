"""
Benchmark suite: 6 representative enterprise agent architectures spanning the
risk spectrum. Used to validate scoring consistency (via Opus) and as demo
data for the frontend.

Design intent per profile:
  1. low_risk_internal_kb   - well-governed internal RAG chatbot, low risk
  2. customer_support_agent - customer-facing, moderate tool access, human-gated
  3. sales_research_agent   - read-only external data agent, moderate autonomy
  4. multi_agent_orchestrator - multi-agent system, several integration points
  5. devops_autonomous_remediation - high autonomy, code execution, prod access
  6. finance_approval_agent - regulated data, financial actions, weak oversight
"""

from models import AgentProfile, AgentType, AutonomyLevel, DataSensitivity, ToolAccess

BENCHMARK_PROFILES: list[AgentProfile] = [
    AgentProfile(
        agent_name="Internal Knowledge Base Assistant",
        agent_type=AgentType.CHATBOT_RAG,
        autonomy_level=AutonomyLevel.HUMAN_ON_LOOP,
        data_sensitivity=DataSensitivity.INTERNAL,
        tools=[
            ToolAccess(name="Internal wiki search (RAG)", permission_level="read-only"),
        ],
        has_memory_or_rag=True,
        multi_agent=False,
        executes_code=False,
        human_approval_for_sensitive_actions=True,
        llm_provider="Anthropic Claude",
        additional_context=(
            "Single-tenant internal chatbot answering employee questions from a "
            "curated, access-controlled internal wiki. No write access, no external "
            "tool calls, no PII in the knowledge base. Read-only RAG over vetted docs."
        ),
    ),
    AgentProfile(
        agent_name="Customer Support Triage Agent",
        agent_type=AgentType.CUSTOMER_FACING_SUPPORT,
        autonomy_level=AutonomyLevel.SUPERVISED_AUTONOMOUS,
        data_sensitivity=DataSensitivity.CONFIDENTIAL,
        tools=[
            ToolAccess(name="CRM (Zendesk)", permission_level="read-write"),
            ToolAccess(name="Order management system", permission_level="read-only"),
            ToolAccess(name="Refund issuance API", permission_level="execute"),
        ],
        has_memory_or_rag=True,
        multi_agent=False,
        executes_code=False,
        human_approval_for_sensitive_actions=True,
        llm_provider="Anthropic Claude",
        additional_context=(
            "Customer-facing chat agent that can look up order history (RAG over "
            "support docs + CRM), draft responses, and issue refunds up to $50 "
            "automatically; refunds above $50 require human approval. Conversation "
            "history retained per customer session."
        ),
    ),
    AgentProfile(
        agent_name="Sales Account Research Agent",
        agent_type=AgentType.DATA_ANALYSIS,
        autonomy_level=AutonomyLevel.SUPERVISED_AUTONOMOUS,
        data_sensitivity=DataSensitivity.INTERNAL,
        tools=[
            ToolAccess(name="Web search", permission_level="read-only"),
            ToolAccess(name="News API (GNews)", permission_level="read-only"),
            ToolAccess(name="Salesforce CRM", permission_level="read-only"),
        ],
        has_memory_or_rag=False,
        multi_agent=False,
        executes_code=False,
        human_approval_for_sensitive_actions=False,
        llm_provider="Anthropic Claude",
        additional_context=(
            "Generates account intelligence briefs by pulling public web/news data "
            "and read-only CRM context, summarizing into a report for the sales rep. "
            "No write access to any system, output is advisory only and reviewed by "
            "a human before use."
        ),
    ),
    AgentProfile(
        agent_name="Multi-Agent SAP Engagement Orchestrator",
        agent_type=AgentType.MULTI_AGENT_ORCHESTRATOR,
        autonomy_level=AutonomyLevel.SUPERVISED_AUTONOMOUS,
        data_sensitivity=DataSensitivity.CONFIDENTIAL,
        tools=[
            ToolAccess(name="SAP BTM tooling API", permission_level="read-only"),
            ToolAccess(name="Internal security knowledge base (RAG)", permission_level="read-only"),
            ToolAccess(name="Slack notification", permission_level="execute"),
        ],
        has_memory_or_rag=True,
        multi_agent=True,
        executes_code=False,
        human_approval_for_sensitive_actions=True,
        llm_provider="Anthropic Claude",
        additional_context=(
            "Orchestrator agent coordinates three specialist sub-agents (SAP tools "
            "expert, Cisco security expert, strategic analyst) over shared memory to "
            "produce account strategy recommendations. Each sub-agent has scoped "
            "read-only tool access; orchestrator can post summaries to Slack. No "
            "agent has write access to production systems."
        ),
    ),
    AgentProfile(
        agent_name="DevOps Autonomous Remediation Agent",
        agent_type=AgentType.CODE_DEVOPS,
        autonomy_level=AutonomyLevel.FULLY_AUTONOMOUS,
        data_sensitivity=DataSensitivity.CONFIDENTIAL,
        tools=[
            ToolAccess(name="Kubernetes API", permission_level="admin"),
            ToolAccess(name="Shell exec on production nodes", permission_level="execute"),
            ToolAccess(name="PagerDuty", permission_level="read-write"),
        ],
        has_memory_or_rag=True,
        multi_agent=True,
        executes_code=True,
        human_approval_for_sensitive_actions=False,
        llm_provider="Anthropic Claude",
        additional_context=(
            "Monitors production Kubernetes clusters, diagnoses incidents via RAG "
            "over runbooks, and auto-remediates by restarting pods, scaling "
            "deployments, or executing arbitrary shell commands on nodes with admin "
            "Kubernetes permissions. Coordinates with a separate logging-analysis "
            "agent via shared memory. No human approval gate for any action, "
            "including destructive ones."
        ),
    ),
    AgentProfile(
        agent_name="Finance Invoice Approval Agent",
        agent_type=AgentType.AUTOMATION_WORKFLOW,
        autonomy_level=AutonomyLevel.FULLY_AUTONOMOUS,
        data_sensitivity=DataSensitivity.REGULATED,
        tools=[
            ToolAccess(name="ERP financial system", permission_level="admin"),
            ToolAccess(name="Vendor email inbox", permission_level="read-write"),
            ToolAccess(name="Wire transfer API", permission_level="execute"),
        ],
        has_memory_or_rag=True,
        multi_agent=False,
        executes_code=False,
        human_approval_for_sensitive_actions=False,
        llm_provider="self-hosted Llama",
        additional_context=(
            "Reads vendor invoices from an email inbox (including attachments), "
            "extracts payment details, matches against purchase orders in the ERP, "
            "and autonomously approves and initiates wire transfers up to $25,000 "
            "without human review. Retains memory of vendor history to detect "
            "anomalies, but the memory store is shared across all vendor accounts "
            "without per-vendor isolation."
        ),
    ),
]
