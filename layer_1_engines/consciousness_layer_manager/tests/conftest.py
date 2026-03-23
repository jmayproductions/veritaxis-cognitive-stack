"""Shared fixtures for CLM tests."""
import pytest
from typing import Any, Dict


@pytest.fixture
def clm_advisory():
    from layer_1_engines.consciousness_layer_manager import ConsciousnessLayerManager
    return ConsciousnessLayerManager(mode="advisory")


@pytest.fixture
def clm_semi():
    from layer_1_engines.consciousness_layer_manager import ConsciousnessLayerManager
    return ConsciousnessLayerManager(mode="semi_autonomous")


@pytest.fixture
def clm_auto():
    from layer_1_engines.consciousness_layer_manager import ConsciousnessLayerManager
    return ConsciousnessLayerManager(mode="autonomous")


def _always_success(task, ctx) -> Dict[str, Any]:
    return {"status": "done", "output": f"completed {task.task_id}", "confidence": 0.9}


def _always_fail(task, ctx) -> Dict[str, Any]:
    return {"status": "failed", "output": "intentional failure", "confidence": 0.1}


def _always_crash(task, ctx):
    raise RuntimeError("executor crash")
