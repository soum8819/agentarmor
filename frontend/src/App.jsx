import React, { useState } from "react";
import {
  RadialBarChart, RadialBar, PolarAngleAxis, ResponsiveContainer,
} from "recharts";

// ---------------------------------------------------------------------------
// Reference data (mirrors backend/owasp_frameworks.py)
// ---------------------------------------------------------------------------

const AGENTIC_TOP_10 = [
  ["ASI01", "Agent Goal Hijack"],
  ["ASI02", "Tool Misuse & Exploitation"],
  ["ASI03", "Identity & Privilege Abuse"],
  ["ASI04", "Agentic Supply Chain Vulnerabilities"],
  ["ASI05", "Unexpected Code Execution"],
  ["ASI06", "Memory & Context Poisoning"],
  ["ASI07", "Insecure Inter-Agent Communication"],
  ["ASI08", "Cascading Failures"],
  ["ASI09", "Human-Agent Trust Exploitation"],
  ["ASI10", "Rogue Agents"],
];

const LLM_TOP_10 = [
  ["LLM01", "Prompt Injection"],
  ["LLM02", "Sensitive Information Disclosure"],
  ["LLM03", "Supply Chain"],
  ["LLM04", "Data and Model Poisoning"],
  ["LLM05", "Improper Output Handling"],
  ["LLM06", "Excessive Agency"],
  ["LLM07", "System Prompt Leakage"],
  ["LLM08", "Vector and Embedding Weaknesses"],
  ["LLM09", "Misinformation"],
  ["LLM10", "Unbounded Consumption"],
];

const RISK_COLORS = {
  Critical: "#EF4444",
  High: "#F59E0B",
  Medium: "#3B82F6",
  Low: "#22C55E",
  "Not Applicable": "#475569",
};

const AGENT_TYPES = [
  ["chatbot_rag", "Chatbot / RAG assistant"],
  ["automation_workflow", "Automation workflow"],
  ["code_devops", "Code / DevOps agent"],
  ["multi_agent_orchestrator", "Multi-agent orchestrator"],
  ["customer_facing_support", "Customer-facing support"],
  ["data_analysis", "Data analysis agent"],
  ["other", "Other"],
];

const AUTONOMY_LEVELS = [
  ["human_in_loop", "Human-in-the-loop — every action requires approval"],
  ["human_on_loop", "Human-on-the-loop — human monitors, can intervene"],
  ["supervised_autonomous", "Supervised autonomous — acts freely, periodic review"],
  ["fully_autonomous", "Fully autonomous — no routine human checkpoint"],
];

const DATA_SENSITIVITY = [
  ["public", "Public"],
  ["internal", "Internal"],
  ["confidential", "Confidential"],
  ["regulated", "Regulated (PII / PCI / PHI / financial)"],
];

const PERMISSION_LEVELS = ["read-only", "read-write", "execute", "admin"];

// ---------------------------------------------------------------------------
// API base — adjust if backend runs elsewhere
// ---------------------------------------------------------------------------
const API_BASE = "http://localhost:8000";

// ---------------------------------------------------------------------------
// Small UI primitives
// ---------------------------------------------------------------------------

function Field({ label, children, hint }) {
  return (
    <div className="mb-4">
      <label className="block text-xs uppercase tracking-wider text-slate-400 mb-1.5 font-mono">
        {label}
      </label>
      {children}
      {hint && <p className="text-xs text-slate-500 mt-1">{hint}</p>}
    </div>
  );
}

function Select({ value, onChange, options }) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="w-full bg-slate-900 border border-slate-700 rounded-md px-3 py-2 text-sm text-slate-100
                 focus:outline-none focus:ring-2 focus:ring-teal-400/50 focus:border-teal-400"
    >
      {options.map(([val, label]) => (
        <option key={val} value={val}>{label}</option>
      ))}
    </select>
  );
}

function Toggle({ checked, onChange, label }) {
  return (
    <button
      type="button"
      onClick={() => onChange(!checked)}
      className="flex items-center gap-3 w-full text-left py-1.5 group"
    >
      <span
        className={`relative inline-flex h-5 w-9 items-center rounded-full transition-colors shrink-0
          ${checked ? "bg-teal-400" : "bg-slate-700"}`}
      >
        <span
          className={`inline-block h-3.5 w-3.5 transform rounded-full bg-slate-950 transition-transform
            ${checked ? "translate-x-5" : "translate-x-1"}`}
        />
      </span>
      <span className="text-sm text-slate-300 group-hover:text-slate-100">{label}</span>
    </button>
  );
}

function RiskBadge({ level }) {
  const color = RISK_COLORS[level] || RISK_COLORS["Not Applicable"];
  return (
    <span
      className="text-xs font-mono font-semibold px-2 py-0.5 rounded-sm border"
      style={{ color, borderColor: color + "55", backgroundColor: color + "14" }}
    >
      {level}
    </span>
  );
}

// ---------------------------------------------------------------------------
// Score gauge
// ---------------------------------------------------------------------------

function ScoreGauge({ score }) {
  const color =
    score >= 75 ? "#22C55E" : score >= 50 ? "#3B82F6" : score >= 25 ? "#F59E0B" : "#EF4444";
  const data = [{ name: "score", value: score, fill: color }];
  return (
    <div className="relative w-40 h-40 mx-auto">
      <ResponsiveContainer width="100%" height="100%">
        <RadialBarChart
          innerRadius="75%"
          outerRadius="100%"
          data={data}
          startAngle={90}
          endAngle={-270}
          barSize={10}
        >
          <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
          <RadialBar dataKey="value" cornerRadius={6} background={{ fill: "#1E293B" }} />
        </RadialBarChart>
      </ResponsiveContainer>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-3xl font-mono font-bold" style={{ color }}>{score}</span>
        <span className="text-[10px] uppercase tracking-widest text-slate-500 mt-0.5">posture</span>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Category card
// ---------------------------------------------------------------------------

function CategoryCard({ score }) {
  const color = RISK_COLORS[score.risk_level] || RISK_COLORS["Not Applicable"];
  return (
    <div
      className="rounded-md border border-slate-800 bg-slate-900/60 p-3"
      style={{ borderLeftColor: color, borderLeftWidth: "3px" }}
    >
      <div className="flex items-center justify-between mb-1">
        <span className="text-xs font-mono text-slate-500">{score.code}</span>
        <RiskBadge level={score.risk_level} />
      </div>
      <div className="text-sm font-medium text-slate-200 mb-1">{score.name}</div>
      <p className="text-xs text-slate-400 leading-relaxed">{score.rationale}</p>
      {score.key_findings?.length > 0 && (
        <ul className="mt-2 space-y-1">
          {score.key_findings.map((f, i) => (
            <li key={i} className="text-xs text-slate-500 flex gap-1.5">
              <span className="text-slate-600">—</span>
              <span>{f}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Remediation roadmap
// ---------------------------------------------------------------------------

const PRIORITY_STYLES = {
  P0: { color: "#EF4444", label: "P0 — Immediate" },
  P1: { color: "#F59E0B", label: "P1 — Near-term" },
  P2: { color: "#3B82F6", label: "P2 — Planned" },
};

function RemediationRoadmap({ items }) {
  return (
    <div className="space-y-2">
      {items.map((item, i) => {
        const style = PRIORITY_STYLES[item.priority] || PRIORITY_STYLES.P2;
        return (
          <div key={i} className="rounded-md border border-slate-800 bg-slate-900/60 p-3 flex gap-3">
            <div
              className="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded-sm h-fit shrink-0"
              style={{ color: style.color, backgroundColor: style.color + "14", border: `1px solid ${style.color}55` }}
            >
              {item.priority}
            </div>
            <div className="flex-1">
              <p className="text-sm text-slate-200 font-medium">{item.action}</p>
              <p className="text-xs text-slate-500 mt-1">{item.rationale}</p>
              <div className="flex gap-1 mt-2">
                {item.related_codes.map((c) => (
                  <span key={c} className="text-[10px] font-mono text-slate-500 bg-slate-800 px-1.5 py-0.5 rounded">
                    {c}
                  </span>
                ))}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Form
// ---------------------------------------------------------------------------

function AgentForm({ profile, setProfile, onSubmit, loading, error }) {
  const updateTool = (idx, key, value) => {
    const tools = [...profile.tools];
    tools[idx] = { ...tools[idx], [key]: value };
    setProfile({ ...profile, tools });
  };
  const addTool = () => {
    setProfile({ ...profile, tools: [...profile.tools, { name: "", permission_level: "read-only" }] });
  };
  const removeTool = (idx) => {
    setProfile({ ...profile, tools: profile.tools.filter((_, i) => i !== idx) });
  };

  return (
    <form
      onSubmit={(e) => { e.preventDefault(); onSubmit(); }}
      className="bg-slate-900/40 border border-slate-800 rounded-lg p-5"
    >
      <h2 className="font-mono text-sm uppercase tracking-wider text-teal-400 mb-4">Agent Profile</h2>

      <Field label="Agent name">
        <input
          type="text"
          value={profile.agent_name}
          onChange={(e) => setProfile({ ...profile, agent_name: e.target.value })}
          placeholder="e.g. Customer Support Triage Agent"
          className="w-full bg-slate-900 border border-slate-700 rounded-md px-3 py-2 text-sm text-slate-100
                     focus:outline-none focus:ring-2 focus:ring-teal-400/50 focus:border-teal-400"
          required
        />
      </Field>

      <div className="grid grid-cols-2 gap-3">
        <Field label="Agent type">
          <Select value={profile.agent_type} onChange={(v) => setProfile({ ...profile, agent_type: v })} options={AGENT_TYPES} />
        </Field>
        <Field label="Data sensitivity">
          <Select value={profile.data_sensitivity} onChange={(v) => setProfile({ ...profile, data_sensitivity: v })} options={DATA_SENSITIVITY} />
        </Field>
      </div>

      <Field label="Autonomy level">
        <Select value={profile.autonomy_level} onChange={(v) => setProfile({ ...profile, autonomy_level: v })} options={AUTONOMY_LEVELS} />
      </Field>

      <Field label="LLM / model provider (optional)">
        <input
          type="text"
          value={profile.llm_provider}
          onChange={(e) => setProfile({ ...profile, llm_provider: e.target.value })}
          placeholder="e.g. Anthropic Claude"
          className="w-full bg-slate-900 border border-slate-700 rounded-md px-3 py-2 text-sm text-slate-100
                     focus:outline-none focus:ring-2 focus:ring-teal-400/50 focus:border-teal-400"
        />
      </Field>

      <Field label="Tools & integrations">
        <div className="space-y-2">
          {profile.tools.map((tool, idx) => (
            <div key={idx} className="flex gap-2">
              <input
                type="text"
                value={tool.name}
                onChange={(e) => updateTool(idx, "name", e.target.value)}
                placeholder="e.g. Kubernetes API"
                className="flex-1 bg-slate-900 border border-slate-700 rounded-md px-3 py-1.5 text-sm text-slate-100
                           focus:outline-none focus:ring-2 focus:ring-teal-400/50 focus:border-teal-400"
              />
              <select
                value={tool.permission_level}
                onChange={(e) => updateTool(idx, "permission_level", e.target.value)}
                className="bg-slate-900 border border-slate-700 rounded-md px-2 py-1.5 text-sm text-slate-100
                           focus:outline-none focus:ring-2 focus:ring-teal-400/50 focus:border-teal-400"
              >
                {PERMISSION_LEVELS.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
              <button type="button" onClick={() => removeTool(idx)}
                className="text-slate-500 hover:text-red-400 px-2 text-sm">✕</button>
            </div>
          ))}
          <button type="button" onClick={addTool}
            className="text-xs text-teal-400 hover:text-teal-300 font-mono mt-1">
            + add tool
          </button>
        </div>
      </Field>

      <div className="border-t border-slate-800 my-4 pt-4 space-y-1">
        <Toggle checked={profile.has_memory_or_rag} onChange={(v) => setProfile({ ...profile, has_memory_or_rag: v })}
          label="Uses persistent memory or RAG / vector store" />
        <Toggle checked={profile.multi_agent} onChange={(v) => setProfile({ ...profile, multi_agent: v })}
          label="Communicates with other agents" />
        <Toggle checked={profile.executes_code} onChange={(v) => setProfile({ ...profile, executes_code: v })}
          label="Generates and/or executes code" />
        <Toggle checked={profile.human_approval_for_sensitive_actions} onChange={(v) => setProfile({ ...profile, human_approval_for_sensitive_actions: v })}
          label="Sensitive actions require human approval" />
      </div>

      <Field label="Additional architecture description (optional)" hint="Free text — data flows, sub-agents, anything else relevant.">
        <textarea
          value={profile.additional_context}
          onChange={(e) => setProfile({ ...profile, additional_context: e.target.value })}
          rows={4}
          placeholder="Describe the architecture in your own words..."
          className="w-full bg-slate-900 border border-slate-700 rounded-md px-3 py-2 text-sm text-slate-100 resize-none
                     focus:outline-none focus:ring-2 focus:ring-teal-400/50 focus:border-teal-400"
        />
      </Field>

      {error && (
        <div className="mb-3 text-xs text-red-400 bg-red-950/40 border border-red-900 rounded-md px-3 py-2">
          {error}
        </div>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-teal-400 text-slate-950 font-semibold text-sm py-2.5 rounded-md
                   hover:bg-teal-300 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {loading ? "Analyzing…" : "Run Security Posture Analysis"}
      </button>
    </form>
  );
}

// ---------------------------------------------------------------------------
// Main App
// ---------------------------------------------------------------------------

const DEFAULT_PROFILE = {
  agent_name: "",
  agent_type: "chatbot_rag",
  autonomy_level: "human_on_loop",
  data_sensitivity: "internal",
  tools: [],
  has_memory_or_rag: false,
  multi_agent: false,
  executes_code: false,
  human_approval_for_sensitive_actions: false,
  llm_provider: "",
  additional_context: "",
};

export default function App() {
  const [profile, setProfile] = useState(DEFAULT_PROFILE);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const payload = { ...profile, llm_provider: profile.llm_provider || null, additional_context: profile.additional_context || null };
      const res = await fetch(`${API_BASE}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || `Request failed (${res.status})`);
      }
      const data = await res.json();
      setResult(data);
    } catch (e) {
      setError(e.message || "Something went wrong. Is the backend running on :8000?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B0F14] text-slate-200">
      <div className="max-w-6xl mx-auto px-6 py-8">
        <header className="mb-8">
          <div className="flex items-center gap-2 mb-1">
            <div className="w-2 h-2 rounded-full bg-teal-400" />
            <span className="text-xs font-mono uppercase tracking-widest text-slate-500">
              Agent Security Posture Analyzer
            </span>
          </div>
          <h1 className="text-2xl font-mono font-bold text-slate-100">
            Score agent architectures against OWASP ASI 2026 + LLM Top 10 2025
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Describe an enterprise AI agent deployment to get a posture score, dual-framework
            risk breakdown, and prioritized remediation roadmap.
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-[420px_1fr] gap-6">
          <div>
            <AgentForm profile={profile} setProfile={setProfile} onSubmit={handleSubmit} loading={loading} error={error} />
          </div>

          <div>
            {!result && !loading && (
              <div className="h-full flex items-center justify-center border border-dashed border-slate-800 rounded-lg p-12 text-center">
                <p className="text-sm text-slate-500 max-w-sm">
                  Fill out the agent profile and run the analysis. Results will score the
                  architecture against both the OWASP Top 10 for Agentic Applications (2026)
                  and OWASP Top 10 for LLM Applications (2025), with a prioritized remediation
                  roadmap.
                </p>
              </div>
            )}

            {loading && (
              <div className="h-full flex items-center justify-center border border-slate-800 rounded-lg p-12 text-center">
                <p className="text-sm text-slate-500 font-mono animate-pulse">Running analysis…</p>
              </div>
            )}

            {result && (
              <div className="space-y-6">
                <div className="bg-slate-900/40 border border-slate-800 rounded-lg p-5 flex gap-6 items-center">
                  <ScoreGauge score={result.overall_posture_score} />
                  <div>
                    <h2 className="font-mono text-sm uppercase tracking-wider text-teal-400 mb-1">
                      {result.agent_name}
                    </h2>
                    <p className="text-sm text-slate-300 leading-relaxed">{result.overall_summary}</p>
                  </div>
                </div>

                <div>
                  <h3 className="font-mono text-sm uppercase tracking-wider text-slate-400 mb-3">
                    OWASP Top 10 for Agentic Applications (2026)
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                    {result.agentic_framework_scores.map((s) => <CategoryCard key={s.code} score={s} />)}
                  </div>
                </div>

                <div>
                  <h3 className="font-mono text-sm uppercase tracking-wider text-slate-400 mb-3">
                    OWASP Top 10 for LLM Applications (2025)
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                    {result.llm_framework_scores.map((s) => <CategoryCard key={s.code} score={s} />)}
                  </div>
                </div>

                <div>
                  <h3 className="font-mono text-sm uppercase tracking-wider text-slate-400 mb-3">
                    Remediation Roadmap
                  </h3>
                  <RemediationRoadmap items={result.remediation_roadmap} />
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
