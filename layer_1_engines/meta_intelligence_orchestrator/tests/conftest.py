"""Shared fixtures for MIO tests."""
import pytest
from typing import Any, Dict


@pytest.fixture
def default_registry():
    from layer_1_engines.meta_intelligence_orchestrator.models import SystemSpec
    return {
        "AME": SystemSpec("AME", "document mining",   domains=["extraction"]),
        "ASC": SystemSpec("ASC", "swarm composition", domains=["analysis"]),
        "AEE": SystemSpec("AEE", "evolution",         domains=["optimization"]),
    }


@pytest.fixture
def mio_production():
    from layer_1_engines.meta_intelligence_orchestrator import MetaIntelligenceOrchestrator
    return MetaIntelligenceOrchestrator(mode="production")


@pytest.fixture
def mio_builder():
    from layer_1_engines.meta_intelligence_orchestrator import MetaIntelligenceOrchestrator
    return MetaIntelligenceOrchestrator(mode="builder")


@pytest.fixture
def mio_research():
    from layer_1_engines.meta_intelligence_orchestrator import MetaIntelligenceOrchestrator
    return MetaIntelligenceOrchestrator(mode="research")


def make_executor(confidence: float = 0.80, status: str = "done"):
    """Factory: returns a stub executor with controllable confidence/status."""
    def _executor(system_id: str, query: str, ctx: Dict, budget: int) -> Dict[str, Any]:
        return {
            "system":      system_id,
            "output":      f"{system_id} result",
            "confidence":  confidence,
            "tokens_used": 500,
            "status":      status,
        }
    return _executor


def crashing_executor(system_id, query, ctx, budget):
    raise RuntimeError("intentional crash")
