"""
Trace Analyzer — Step 1.

Decomposes a swarm execution trace into structured performance signals:
  - agent_sequence (topological order as executed)
  - latency_per_agent
  - failure_points (status != "done")
  - output_quality_signals (confidence, rules_fired, output_density)
  - bottlenecks (latency > 2× median)
  - redundant_agents (near-identical outputs)
"""
from __future__ import annotations

import statistics
from typing import Any, Dict, List


class TraceAnalysis:
    __slots__ = (
        "agent_sequence", "latency_map", "failure_points",
        "quality_signals", "bottlenecks", "redundant_pairs",
    )

    def __init__(self) -> None:
        self.agent_sequence:  List[str] = []
        self.latency_map:     Dict[str, float] = {}
        self.failure_points:  List[str] = []
        self.quality_signals: Dict[str, Dict[str, Any]] = {}
        self.bottlenecks:     List[str] = []
        self.redundant_pairs: List[tuple[str, str]] = []


def _output_density(output: Dict[str, Any]) -> float:
    """Proxy for output richness: rules fired + confidence normalised to 0-1."""
    rules = output.get("applied_rules", output.get("rules_fired", []))
    conf  = float(output.get("confidence", 0.5))
    rule_signal = min(1.0, len(rules) / 5.0)   # 5+ rules = full signal
    return (rule_signal * 0.6 + conf * 0.4)


def _output_fingerprint(output: Dict[str, Any]) -> str:
    """Minimal fingerprint for redundancy detection."""
    rules  = tuple(sorted(output.get("applied_rules", [])))
    conf   = round(float(output.get("confidence", 0.0)), 1)
    status = output.get("structured_output", {}).get("status", "")
    return f"{rules}|{conf}|{status}"


class TraceAnalyzer:
    """Extract structured signals from a raw execution trace."""

    def analyze(self, trace: List[Dict[str, Any]]) -> TraceAnalysis:
        result = TraceAnalysis()
        if not trace:
            return result

        latencies: List[float] = []

        for entry in trace:
            name    = entry.get("agent_name", "unknown")
            status  = entry.get("status", "failed")
            latency = float(entry.get("latency_ms", 0.0))
            output  = entry.get("output", {})

            result.agent_sequence.append(name)
            result.latency_map[name] = latency
            latencies.append(latency)

            if status != "done":
                result.failure_points.append(name)

            result.quality_signals[name] = {
                "confidence":    float(output.get("confidence", 0.0)),
                "rules_fired":   output.get("applied_rules",
                                            output.get("rules_fired", [])),
                "output_density": _output_density(output),
                "output_size":   len(str(output)),
                "status":        status,
                "fingerprint":   _output_fingerprint(output),
            }

        # Bottleneck detection: latency > 2× median
        if latencies:
            median = statistics.median(latencies)
            threshold = median * 2.0 if median > 0 else float("inf")
            result.bottlenecks = [
                name
                for name, lat in result.latency_map.items()
                if lat > threshold and threshold < float("inf")
            ]

        # Redundancy detection: same fingerprint = same effective output
        seen: Dict[str, str] = {}
        for name, sig in result.quality_signals.items():
            fp = sig["fingerprint"]
            if fp in seen:
                result.redundant_pairs.append((seen[fp], name))
            else:
                seen[fp] = name

        return result
