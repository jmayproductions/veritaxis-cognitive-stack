"""
Failure Diagnoser — Step 3.

Identifies WHY agents underperformed by classifying failures into:
  logic_gap            — agent has rules but fired none
  bad_routing          — agent received inputs it cannot process
  wrong_agent          — domain mismatch is fundamental
  incomplete_extraction — output too sparse / confidence too low
  hallucination        — output claims don't match evidence
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from ..models import AgentScore, FailureReport, FailureType
from .trace_analyzer import TraceAnalysis

_INCOMPLETE_CONF_THRESHOLD = 0.45
_WRONG_AGENT_SCORE_THRESHOLD = 0.35


def _get(agent: Any, field: str, default: Any = None) -> Any:
    if isinstance(agent, dict):
        return agent.get(field, default)
    return getattr(agent, field, default)


class FailureDiagnoser:
    """Classify failure modes from trace signals and agent scores."""

    def diagnose(
        self,
        trace: List[Dict[str, Any]],
        analysis: TraceAnalysis,
        agent_scores: List[AgentScore],
        agent_pool: Optional[List[Any]] = None,
    ) -> List[FailureReport]:
        reports: List[FailureReport] = []
        score_map = {s.agent_name: s for s in agent_scores}
        pool_map  = {_get(a, "agent_name", "??"): a for a in (agent_pool or [])}

        for entry in trace:
            name = entry.get("agent_name", "unknown")
            sig  = analysis.quality_signals.get(name, {})
            sc   = score_map.get(name)
            agent = pool_map.get(name)

            reports.extend(self._check_logic_gap(name, sig))
            reports.extend(self._check_bad_routing(name, entry, agent))
            reports.extend(self._check_wrong_agent(name, sig, sc, agent))
            reports.extend(self._check_incomplete(name, sig))
            reports.extend(self._check_hallucination(name, entry, sig))

        # Execution failures (status != done) that weren't caught above
        for failed_name in analysis.failure_points:
            existing = {r.affected_agents[0] for r in reports if r.affected_agents}
            if failed_name not in existing:
                reports.append(FailureReport(
                    failure_type=FailureType.LOGIC_GAP,
                    affected_agents=[failed_name],
                    description=f"{failed_name} execution status was not 'done'",
                    severity=0.9,
                    evidence={"status": "failed"},
                ))

        return reports

    # ── Individual checks ─────────────────────────────────────────────────────

    def _check_logic_gap(
        self, name: str, sig: Dict[str, Any]
    ) -> List[FailureReport]:
        rules = sig.get("rules_fired", [])
        conf  = sig.get("confidence", 1.0)
        if not rules and conf < 0.8:
            return [FailureReport(
                failure_type=FailureType.LOGIC_GAP,
                affected_agents=[name],
                description=(
                    f"{name} fired 0 rules and confidence={conf:.2f}. "
                    "Agent logic may not match the query domain."
                ),
                severity=0.75,
                evidence={"rules_fired": 0, "confidence": conf},
            )]
        return []

    def _check_bad_routing(
        self, name: str, entry: Dict[str, Any], agent: Optional[Any]
    ) -> List[FailureReport]:
        if agent is None:
            return []
        declared_inputs = _get(agent, "inputs", [])
        received_inputs = entry.get("output", {}).get("upstream_inputs_received", [])
        if not declared_inputs or not received_inputs:
            return []
        # Bad routing: agent received data but none of its declared inputs appear
        overlap = any(
            any(di.lower() in ri.lower() or ri.lower() in di.lower()
                for di in declared_inputs)
            for ri in received_inputs
        )
        if not overlap and received_inputs:
            return [FailureReport(
                failure_type=FailureType.BAD_ROUTING,
                affected_agents=[name],
                description=(
                    f"{name} expected inputs {declared_inputs[:3]} "
                    f"but received {received_inputs[:3]}."
                ),
                severity=0.6,
                evidence={"declared": declared_inputs[:3], "received": received_inputs[:3]},
            )]
        return []

    def _check_wrong_agent(
        self,
        name: str,
        sig: Dict[str, Any],
        score: Optional[AgentScore],
        agent: Optional[Any],
    ) -> List[FailureReport]:
        if score is None or agent is None:
            return []
        if score.composite < _WRONG_AGENT_SCORE_THRESHOLD:
            domain = _get(agent, "domain", "unknown")
            return [FailureReport(
                failure_type=FailureType.WRONG_AGENT,
                affected_agents=[name],
                description=(
                    f"{name} (domain='{domain}') composite score={score.composite:.2f} "
                    f"is below the wrong-agent threshold. Agent may be mis-routed."
                ),
                severity=0.8,
                evidence={"composite": score.composite, "domain": domain},
            )]
        return []

    def _check_incomplete(
        self, name: str, sig: Dict[str, Any]
    ) -> List[FailureReport]:
        conf    = sig.get("confidence", 1.0)
        density = sig.get("output_density", 1.0)
        if conf < _INCOMPLETE_CONF_THRESHOLD and density < 0.3:
            return [FailureReport(
                failure_type=FailureType.INCOMPLETE_EXTRACTION,
                affected_agents=[name],
                description=(
                    f"{name} produced sparse output: "
                    f"confidence={conf:.2f}, density={density:.2f}."
                ),
                severity=0.5,
                evidence={"confidence": conf, "output_density": density},
            )]
        return []

    def _check_hallucination(
        self, name: str, entry: Dict[str, Any], sig: Dict[str, Any]
    ) -> List[FailureReport]:
        output  = entry.get("output", {})
        summary = str(output.get("output_summary", "")).lower()
        rules   = sig.get("rules_fired", [])
        if not summary or not rules:
            return []
        rule_words = set(
            w for r in rules for w in re.findall(r"\b[a-z]{4,}\b", r.lower())
        )
        summary_words = set(re.findall(r"\b[a-z]{4,}\b", summary))
        if not rule_words:
            return []
        overlap = len(rule_words & summary_words) / len(rule_words)
        if overlap < 0.15:
            return [FailureReport(
                failure_type=FailureType.HALLUCINATION,
                affected_agents=[name],
                description=(
                    f"{name} output summary diverges significantly from rules_fired "
                    f"(word overlap={overlap:.2f}). Possible fabricated output."
                ),
                severity=0.7,
                evidence={"overlap": round(overlap, 3), "rule_count": len(rules)},
            )]
        return []
