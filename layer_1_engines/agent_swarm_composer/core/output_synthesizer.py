"""
Output Synthesizer — combines swarm node outputs into a final result.

Strategies:
  - weighted_confidence : weighted average by agent confidence
  - majority_vote       : most common value per field wins
  - hierarchical        : synthesizer nodes dominate; others support
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Optional


class OutputSynthesizer:
    """Merge outputs from multiple swarm nodes into a single final result."""

    def synthesize(
        self,
        trace: List[Dict[str, Any]],
        strategy: str = "hierarchical",
    ) -> Dict[str, Any]:
        """
        Combine execution trace entries into a final output.

        Args:
            trace:    List of trace entries from ExecutionEngine.run()
            strategy: "weighted_confidence" | "majority_vote" | "hierarchical"

        Returns:
            Synthesized final output dict.
        """
        successful = [t for t in trace if t.get("status") == "done"]
        if not successful:
            return {"status": "no_output", "reason": "all agents failed or empty swarm"}

        if strategy == "weighted_confidence":
            return self._weighted_confidence(successful)
        elif strategy == "majority_vote":
            return self._majority_vote(successful)
        else:
            return self._hierarchical(successful)

    def _hierarchical(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Synthesizer/validator nodes are authoritative; others provide support."""
        priority_types = {"synthesizer", "validator"}
        primary = [e for e in entries if e.get("node_type") in priority_types]
        support = [e for e in entries if e.get("node_type") not in priority_types]

        base = primary[0]["output"] if primary else (support[0]["output"] if support else {})

        # Collect all rules_fired across all agents
        all_rules: List[str] = []
        all_agents: List[str] = []
        total_confidence = 0.0
        count = 0

        for entry in entries:
            out = entry.get("output", {})
            all_rules.extend(out.get("rules_fired", out.get("applied_rules", [])))
            all_agents.append(entry.get("agent_name", "unknown"))
            conf = out.get("confidence", 0.75)
            total_confidence += float(conf)
            count += 1

        avg_conf = round(total_confidence / count, 3) if count else 0.0

        return {
            "status": "synthesized",
            "strategy": "hierarchical",
            "agents_contributed": all_agents,
            "aggregate_confidence": avg_conf,
            "rules_applied": list(dict.fromkeys(all_rules))[:20],
            "primary_output": base.get("structured_output", base),
            "support_outputs": [
                e["output"].get("output_summary", "") for e in support
            ][:5],
            "node_count": len(entries),
        }

    def _weighted_confidence(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Merge by weighting each output by its agent's confidence score."""
        total_weight = 0.0
        weighted_rules: Dict[str, float] = {}
        agents: List[str] = []

        for entry in entries:
            out = entry.get("output", {})
            w = float(out.get("confidence", 0.75))
            total_weight += w
            agents.append(entry.get("agent_name", "unknown"))
            for rule in out.get("rules_fired", out.get("applied_rules", [])):
                weighted_rules[rule] = weighted_rules.get(rule, 0.0) + w

        top_rules = sorted(weighted_rules, key=lambda r: weighted_rules[r], reverse=True)
        avg_conf = round(total_weight / len(entries), 3) if entries else 0.0

        return {
            "status": "synthesized",
            "strategy": "weighted_confidence",
            "agents_contributed": agents,
            "aggregate_confidence": avg_conf,
            "top_rules_by_weight": top_rules[:15],
            "node_count": len(entries),
        }

    def _majority_vote(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Pick most common values per field across all outputs."""
        field_values: Dict[str, List[Any]] = {}

        for entry in entries:
            out = entry.get("output", {}).get("structured_output", {})
            for k, v in out.items():
                field_values.setdefault(k, []).append(v)

        voted: Dict[str, Any] = {}
        for field, values in field_values.items():
            hashable = [str(v) for v in values]
            most_common = Counter(hashable).most_common(1)
            voted[field] = most_common[0][0] if most_common else None

        agents = [e.get("agent_name", "unknown") for e in entries]
        return {
            "status": "synthesized",
            "strategy": "majority_vote",
            "agents_contributed": agents,
            "voted_fields": voted,
            "node_count": len(entries),
        }
