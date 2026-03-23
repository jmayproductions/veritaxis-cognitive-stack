"""
Tests for Agent Mining Engine v1.0
"""
import json

import pytest

from layer_1_engines.agent_mining_engine import AgentMiningEngine, ExtractionMode

# ── Sample document covering all entity types ──────────────────────────────

SAMPLE_MD = """
# Optimization Module

## Algorithm: Gradient Descent

Input: learning_rate, parameters, loss_function
Output: optimized_parameters

Step 1: Initialize parameters randomly
Step 2: Compute gradient of loss function
Step 3: Update parameters using learning rate
Step 4: IF loss < threshold THEN stop ELSE goto Step 2
Step 5: Return optimized parameters

## Code Example

```python
def gradient_descent(params, lr=0.01, epochs=100):
    for epoch in range(epochs):
        grad = compute_gradient(params)
        params = params - lr * grad
        if loss(params) < 0.001:
            break
    return params
```

## Logic Rules

IF gradient_norm > 10 THEN apply gradient clipping
IF loss increases THEN reduce learning_rate by 50%
WHEN patience_counter > 5 THEN trigger early stopping

## Scoring Metrics

- convergence_threshold = 0.001
- max_iterations = 1000
- learning_rate = 0.01
- score_weight = 0.85

## Pipeline

DataLoader → Preprocessor → Model → LossCompute → Optimizer → Validator
"""


@pytest.fixture
def ame():
    return AgentMiningEngine(confidence_threshold=0.5)


def test_run_on_string(ame):
    result = ame.run_string(SAMPLE_MD)
    assert len(result.agents) > 0
    assert len(result.extracted_entities) > 0
    assert result.stats["total_agents"] > 0


def test_entity_types_detected(ame):
    result = ame.run_string(SAMPLE_MD)
    types = {e.entity_type.value for e in result.extracted_entities}
    assert len(types) >= 2


def test_code_block_extracted(ame):
    result = ame.run_string(SAMPLE_MD)
    code_entities = [
        e for e in result.extracted_entities if e.entity_type.value == "code_block"
    ]
    assert len(code_entities) >= 1
    assert code_entities[0].confidence > 0.9


def test_agents_have_rules(ame):
    result = ame.run_string(SAMPLE_MD)
    for agent in result.agents:
        assert len(agent.rules) > 0
        assert agent.agent_name


def test_packager_md(ame):
    result = ame.run_string(SAMPLE_MD)
    md = ame.packager.to_md(result.agents[0])
    assert "# AGENT:" in md
    assert "## RULES" in md
    assert "## INPUTS" in md


def test_packager_json(ame):
    result = ame.run_string(SAMPLE_MD)
    j = ame.packager.to_json(result.agents[0])
    assert "agent_name" in j
    assert isinstance(j["rules"], list)
    assert isinstance(j["inputs"], list)


def test_packager_json_string_valid(ame):
    result = ame.run_string(SAMPLE_MD)
    j_str = ame.packager.to_json_string(result.agents[0])
    parsed = json.loads(j_str)
    assert "agent_name" in parsed


def test_search_index(ame):
    ame.run_string(SAMPLE_MD)
    results = ame.search("gradient")
    assert len(results) > 0


def test_algorithm_only_mode(ame):
    result = ame.run_string(SAMPLE_MD, mode=ExtractionMode.ALGORITHM_ONLY)
    types = {e.entity_type.value for e in result.extracted_entities}
    assert "code_block" not in types


def test_code_only_mode(ame):
    result = ame.run_string(SAMPLE_MD, mode=ExtractionMode.CODE_ONLY)
    if result.extracted_entities:
        types = {e.entity_type.value for e in result.extracted_entities}
        assert all(t == "code_block" for t in types)


def test_export_agents(ame, tmp_path):
    result = ame.run_string(SAMPLE_MD)
    written = ame.export_agents(result, str(tmp_path), format="md")
    assert len(written) > 0
    for path in written:
        assert path.endswith(".md")
        from pathlib import Path
        assert Path(path).exists()


def test_export_hybrid(ame, tmp_path):
    result = ame.run_string(SAMPLE_MD)
    written = ame.export_agents(result, str(tmp_path), format="hybrid")
    md_files = [p for p in written if p.endswith(".md")]
    json_files = [p for p in written if p.endswith(".json")]
    assert len(md_files) > 0
    assert len(json_files) > 0


def test_stats_populated(ame):
    result = ame.run_string(SAMPLE_MD)
    assert "total_entities" in result.stats
    assert "total_agents" in result.stats
    assert result.stats["chunks"] > 0


def test_get_ame_agent_registry():
    from layer_1_engines.agent_mining_engine import get_ame_agent
    reg = get_ame_agent()
    assert reg["id"] == "agent_mining_engine"
    assert "engine" in reg
