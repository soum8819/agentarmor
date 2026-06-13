"""
Pydantic models for the Agent Security Posture Analyzer.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class AutonomyLevel(str, Enum):
    HUMAN_IN_LOOP = "human_in_loop"          # every action requires approval
    HUMAN_ON_LOOP = "human_on_loop"          # human monitors, can intervene
    SUPERVISED_AUTONOMOUS = "supervised_autonomous"  # acts freely, periodic review
    FULLY_AUTONOMOUS = "fully_autonomous"    # no routine human checkpoint


class DataSensitivity(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    REGULATED = "regulated"  # PII, PCI, PHI, financial records, etc.


class AgentType(str, Enum):
    CHATBOT_RAG = "chatbot_rag"
    AUTOMATION_WORKFLOW = "automation_workflow"
    CODE_DEVOPS = "code_devops"
    MULTI_AGENT_ORCHESTRATOR = "multi_agent_orchestrator"
    CUSTOMER_FACING_SUPPORT = "customer_facing_support"
    DATA_ANALYSIS = "data_analysis"
    OTHER = "other"


class ToolAccess(BaseModel):
    name: str = Field(..., description="Tool/integration name, e.g. 'Gmail API', 'SQL DB', 'Shell exec'")
    permission_level: str = Field(
        ..., description="e.g. 'read-only', 'read-write', 'admin', 'execute'"
    )


class AgentProfile(BaseModel):
    agent_name: str = Field(..., description="Name of the agent/system being analyzed")
    agent_type: AgentType
    autonomy_level: AutonomyLevel
    data_sensitivity: DataSensitivity
    tools: list[ToolAccess] = Field(default_factory=list)
    has_memory_or_rag: bool = Field(
        default=False, description="Does the agent use persistent memory, RAG, or vector stores?"
    )
    multi_agent: bool = Field(
        default=False, description="Does the agent communicate with other agents?"
    )
    executes_code: bool = Field(
        default=False, description="Can the agent generate and/or execute code?"
    )
    human_approval_for_sensitive_actions: bool = Field(
        default=False, description="Are sensitive/high-impact actions gated by human approval?"
    )
    llm_provider: Optional[str] = Field(
        default=None, description="e.g. 'Anthropic Claude', 'OpenAI GPT-4', 'self-hosted Llama'"
    )
    additional_context: Optional[str] = Field(
        default=None,
        description="Free-text description of the architecture, data flows, or anything else relevant",
    )


class CategoryScore(BaseModel):
    code: str  # e.g. "ASI01" or "LLM06"
    name: str
    risk_level: str  # Critical / High / Medium / Low / Not Applicable
    rationale: str
    key_findings: list[str] = Field(default_factory=list)


class RemediationItem(BaseModel):
    priority: str  # "P0", "P1", "P2"
    related_codes: list[str]
    action: str
    rationale: str


class AnalysisResult(BaseModel):
    agent_name: str
    overall_posture_score: int = Field(..., ge=0, le=100)
    overall_summary: str
    agentic_framework_scores: list[CategoryScore]  # ASI01-10
    llm_framework_scores: list[CategoryScore]       # LLM01-10
    remediation_roadmap: list[RemediationItem]
