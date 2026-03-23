"""
Shared fixtures for AEE tests.
"""
import pytest
from typing import Any, Dict, List


# ── Canonical trace entries ────────────────────────────────────────────────────

def _make_entry(
    name: str,
    status: str = "done",
    latency_ms: float = 100.0,
    confidence: float = 0.8,
    rules: List[str] = None,
    output_summary: str = "",
    upstream_inputs: List[str] = None,
) -> Dict[str, Any]:
    return {
        "agent_name": name,
        "status":     status,
        "latency_ms": latency_ms,
        "output": {
            "confidence":    confidence,
            "applied_rules": rules or ["IF input THEN extract", "ALWAYS produce output"],
            "output_summary": output_summary or f"{name} processed the query",
            "structured_output": {"status": "ok"},
            "upstream_inputs_received": upstream_inputs or [],
        },
    }


@pytest.fixture
def good_trace():
    """Three well-performing agents."""
    return [
        _make_entry("extractor", latency_ms=100, confidence=0.9,
                    rules=["extract entities", "validate schema"]),
        _make_entry("analyst",   latency_ms=110, confidence=0.85,
                    rules=["analyze pattern", "score relevance"]),
        _make_entry("reporter",  latency_ms=95,  confidence=0.88,
                    rules=["summarize findings", "format output"]),
    ]


@pytest.fixture
def bad_trace():
    """One slow bottleneck + one failed agent."""
    return [
        _make_entry("extractor",  latency_ms=80,   confidence=0.9),
        _make_entry("slow_agent", latency_ms=5000, confidence=0.5,
                    rules=[],  status="done"),
        _make_entry("failed_agent", latency_ms=10, confidence=0.1,
                    rules=[], status="failed"),
    ]


@pytest.fixture
def simple_agent_pool():
    """Three agent dicts with varying domains and capabilities."""
    return [
        {
            "agent_name":  "extractor",
            "domain":      "extraction",
            "description": "Extracts structured data from text",
            "rules":       ["extract entities", "validate schema"],
            "inputs":      ["raw_text", "schema"],
            "output_type": "structured_json",
            "confidence":  0.85,
        },
        {
            "agent_name":  "analyst",
            "domain":      "analysis",
            "description": "Analyses extracted data for patterns",
            "rules":       ["analyze pattern", "score relevance", "rank results"],
            "inputs":      ["structured_data", "query"],
            "output_type": "analysis_report",
            "confidence":  0.80,
        },
        {
            "agent_name":  "reporter",
            "domain":      "reporting",
            "description": "Summarises analysis into actionable output",
            "rules":       ["summarize findings", "format output"],
            "inputs":      ["analysis_report"],
            "output_type": "summary",
            "confidence":  0.75,
        },
    ]


@pytest.fixture
def weak_agent_pool():
    """Agents that should trigger mutations."""
    return [
        {
            "agent_name":  "weak_extractor",
            "domain":      "extraction",
            "description": "Extracts data poorly",
            "rules":       [],
            "inputs":      ["raw_text"],
            "output_type": "json",
            "confidence":  0.40,
        },
        {
            "agent_name":  "strong_analyst",
            "domain":      "analysis",
            "description": "Analyses data with high accuracy",
            "rules":       ["deep analysis", "cross-reference sources", "validate claims"],
            "inputs":      ["structured_data", "query", "context"],
            "output_type": "analysis",
            "confidence":  0.90,
        },
    ]
