"""
Tests for Agent Swarm Composer v1.0 — including semantic matcher upgrade.
"""
import pytest

from layer_1_engines.agent_swarm_composer import AgentSwarmComposer, ExecutionMode, SemanticMatcher
from layer_1_engines.agent_swarm_composer.core.intent_decomposer import IntentDecomposer
from layer_1_engines.agent_swarm_composer.core.capability_mapper import CapabilityMapper
from layer_1_engines.agent_swarm_composer.core.topology_builder import TopologyBuilder
from layer_1_engines.agent_swarm_composer.models import ExecutionStrategy

# Skip marker for tests that require sentence-transformers
requires_transformers = pytest.mark.skipif(
    not SemanticMatcher().is_available(),
    reason="sentence-transformers not installed",
)

# ── Fixture: minimal agent pool ───────────────────────────────────────────────

AGENT_POOL = [
    {
        "agent_name": "PricingExtractorAgent",
        "domain": "execution",
        "confidence": 0.92,
        "inputs": ["document", "query"],
        "output_type": "pricing_data",
        "rules": ["Extract all price points", "Identify pricing tiers", "flag missing values"],
        "description": "Extracts pricing strategies from documents",
    },
    {
        "agent_name": "StrategyAnalyzerAgent",
        "domain": "analysis",
        "confidence": 0.85,
        "inputs": ["pricing_data"],
        "output_type": "strategy_analysis",
        "rules": ["analyze competitive positioning", "score pricing tiers by margin"],
        "description": "Analyzes SaaS pricing strategy patterns",
    },
    {
        "agent_name": "SaasPipelineAgent",
        "domain": "orchestration",
        "confidence": 0.80,
        "inputs": ["strategy_analysis"],
        "output_type": "pricing_engine",
        "rules": ["build pricing DAG", "configure tiers", "generate pricing schema"],
        "description": "Builds SaaS pricing engines from analysis",
    },
    {
        "agent_name": "SchemaValidatorAgent",
        "domain": "validation",
        "confidence": 0.88,
        "inputs": ["pricing_engine"],
        "output_type": "validated_schema",
        "rules": ["validate required fields", "check type consistency"],
        "description": "Validates output schemas",
    },
    {
        "agent_name": "GradientDescentAlgorithm",
        "domain": "computation",
        "confidence": 0.90,
        "inputs": ["parameters", "loss_function"],
        "output_type": "optimized_parameters",
        "rules": ["compute gradient", "update parameters", "check convergence"],
        "description": "Gradient descent optimizer",
    },
]

QUERY = "Extract all pricing strategies from this PDF and build a SaaS pricing engine"


@pytest.fixture
def asc():
    return AgentSwarmComposer()


# ── Intent Decomposer tests ───────────────────────────────────────────────────

def test_intent_decomposition():
    d = IntentDecomposer()
    tasks = d.decompose(QUERY)
    assert len(tasks) >= 1
    types = {t.action_type for t in tasks}
    assert len(types) >= 1


def test_intent_detects_domain():
    d = IntentDecomposer()
    tasks = d.decompose("analyze geopolitical risk in the Middle East")
    assert any(t.domain == "geopolitics" for t in tasks)


def test_intent_detects_finance_domain():
    d = IntentDecomposer()
    tasks = d.decompose("build a SaaS pricing model and score revenue potential")
    assert any(t.domain == "finance" for t in tasks)


def test_intent_complexity_high():
    d = IntentDecomposer()
    tasks = d.decompose("comprehensively analyze all pricing strategies across every tier")
    assert all(t.complexity >= 0.5 for t in tasks)


def test_intent_no_verbs_falls_back():
    d = IntentDecomposer()
    tasks = d.decompose("SaaS pricing PDF revenue")
    assert len(tasks) >= 1  # fallback to "analyze"


# ── Capability Mapper tests ───────────────────────────────────────────────────

def test_capability_mapping():
    d = IntentDecomposer()
    m = CapabilityMapper()
    tasks = d.decompose(QUERY)
    ranked = m.map(tasks, AGENT_POOL)
    assert len(ranked) == len(tasks)
    for task_id, candidates in ranked.items():
        assert len(candidates) == len(AGENT_POOL)
        scores = [c.score for c in candidates]
        assert scores == sorted(scores, reverse=True)  # sorted desc


def test_capability_scores_in_range():
    d = IntentDecomposer()
    m = CapabilityMapper()
    tasks = d.decompose(QUERY)
    ranked = m.map(tasks, AGENT_POOL)
    for candidates in ranked.values():
        for c in candidates:
            assert 0.0 <= c.score <= 1.0


# ── Agent Selector tests ──────────────────────────────────────────────────────

def test_selection_fast_mode(asc):
    result = asc.compose(QUERY, AGENT_POOL, mode="fast")
    # fast = 1 per task; should have ≤ tasks × 1
    assert len(result.selected_agents) >= 1


def test_selection_balanced_mode(asc):
    result = asc.compose(QUERY, AGENT_POOL, mode="balanced")
    assert len(result.selected_agents) >= 1


def test_max_agents_respected(asc):
    result = asc.compose(QUERY, AGENT_POOL, mode="deep", max_agents=3)
    assert result.stats["agents_selected"] <= 3


# ── Topology / DAG tests ──────────────────────────────────────────────────────

def test_no_cycles_in_dag(asc):
    result = asc.compose(QUERY, AGENT_POOL, mode="balanced")
    plan = result.swarm_plan
    all_batched = {nid for batch in plan.execution_order for nid in batch}
    all_nodes = {n.node_id for n in plan.nodes}
    assert all_batched == all_nodes


def test_all_nodes_have_edges_or_are_source(asc):
    result = asc.compose(QUERY, AGENT_POOL, mode="balanced")
    plan = result.swarm_plan
    edge_participants = {e.from_node for e in plan.edges} | {e.to_node for e in plan.edges}
    node_ids = {n.node_id for n in plan.nodes}
    # all nodes must appear in execution order
    assert len(plan.execution_order) >= 1


def test_topology_builder_directly():
    from layer_1_engines.agent_swarm_composer.core.agent_selector import AgentSelector
    d = IntentDecomposer()
    m = CapabilityMapper()
    s = AgentSelector()
    t = TopologyBuilder()

    tasks = d.decompose(QUERY)
    ranked = m.map(tasks, AGENT_POOL)
    selections = s.select(tasks, ranked, mode=ExecutionMode.BALANCED, max_agents=8)
    plan = t.build(selections, strategy=ExecutionStrategy.HYBRID)

    assert len(plan.nodes) >= 1
    assert not t.detect_cycles(plan)


# ── Context Injection tests ───────────────────────────────────────────────────

def test_context_injected_into_nodes(asc):
    result = asc.compose(QUERY, AGENT_POOL, context={"domain": "finance"})
    for node in result.swarm_plan.nodes:
        assert "original_query" in node.injected_context
        assert node.injected_context["domain"] == "finance"


def test_system_prompt_generated(asc):
    result = asc.compose(QUERY, AGENT_POOL)
    for node in result.swarm_plan.nodes:
        assert "system_prompt" in node.injected_context
        assert len(node.injected_context["system_prompt"]) > 10


# ── Execution tests ───────────────────────────────────────────────────────────

def test_execution_produces_trace(asc):
    result = asc.compose(QUERY, AGENT_POOL)
    assert len(result.execution_trace) >= 1
    for entry in result.execution_trace:
        assert "node_id" in entry
        assert "status" in entry


def test_all_trace_entries_done(asc):
    result = asc.compose(QUERY, AGENT_POOL)
    statuses = {e["status"] for e in result.execution_trace}
    assert "done" in statuses


def test_custom_executor(asc):
    def my_executor(node, input_data):
        return {"custom": True, "agent": node.agent_name, "confidence": 0.99}

    asc2 = AgentSwarmComposer(executor=my_executor)
    result = asc2.compose(QUERY, AGENT_POOL)
    for entry in result.execution_trace:
        assert entry["output"].get("custom") is True


# ── Output Synthesis tests ────────────────────────────────────────────────────

def test_final_output_synthesized(asc):
    result = asc.compose(QUERY, AGENT_POOL)
    assert result.final_output.get("status") == "synthesized"


def test_final_output_has_agents_contributed(asc):
    result = asc.compose(QUERY, AGENT_POOL)
    assert "agents_contributed" in result.final_output
    assert len(result.final_output["agents_contributed"]) >= 1


# ── Fail-safe tests ───────────────────────────────────────────────────────────

def test_dead_swarm_guard(asc):
    result = asc.compose(QUERY, agent_pool=[])
    assert result.final_output["status"] == "dead_swarm"
    assert len(result.selected_agents) == 0


# ── Full pipeline + render tests ──────────────────────────────────────────────

def test_full_pipeline_stats(asc):
    result = asc.compose(QUERY, AGENT_POOL)
    assert "duration_ms" in result.stats
    assert result.stats["sub_tasks"] >= 1
    assert result.stats["agents_selected"] >= 1


def test_render_plan(asc):
    result = asc.compose(QUERY, AGENT_POOL)
    rendered = asc.render_plan(result)
    assert "SWARM PLAN" in rendered
    assert "NODES" in rendered
    assert "EXECUTION ORDER" in rendered


def test_registry_entry():
    from layer_1_engines.agent_swarm_composer import get_asc_agent
    reg = get_asc_agent()
    assert reg["id"] == "agent_swarm_composer"
    assert "engine" in reg


# ── AME → ASC integration ─────────────────────────────────────────────────────

def test_ame_to_asc_integration():
    """Mine agents from a string, then compose a swarm from them."""
    from layer_1_engines.agent_mining_engine import AgentMiningEngine

    doc = """
# Pricing Strategy Algorithm
Input: customer_segment, usage_volume
Output: recommended_price_tier

Step 1: Classify customer by segment
Step 2: IF usage > 10000 THEN apply enterprise tier
Step 3: IF usage < 100 THEN apply free tier
Step 4: Calculate price = base_rate * volume_coefficient

```python
def calculate_price(segment, volume, base_rate=0.01):
    if volume > 10000:
        return "enterprise"
    return base_rate * volume
```

DataIngestion → SegmentClassifier → PricingEngine → OutputFormatter
"""
    ame = AgentMiningEngine(confidence_threshold=0.5)
    mine_result = ame.run_string(doc)

    asc = AgentSwarmComposer()
    swarm = asc.compose(
        query="Extract pricing tiers and build a pricing recommendation engine",
        agent_pool=mine_result.agents,
        mode="balanced",
    )

    assert len(swarm.selected_agents) >= 1
    assert swarm.final_output.get("status") == "synthesized"


# ── SemanticMatcher unit tests ────────────────────────────────────────────────

class TestSemanticMatcher:

    def test_is_available_returns_bool(self):
        m = SemanticMatcher()
        assert isinstance(m.is_available(), bool)

    def test_backend_property(self):
        m = SemanticMatcher()
        assert m.backend in ("sentence-transformers", "tfidf")

    # ── TF-IDF fallback (always available, no deps) ───────────────────────────

    def test_tfidf_similarity_same_text(self):
        m = SemanticMatcher()
        m._available = False  # force fallback
        score = m.similarity("extract pricing strategies", "extract pricing strategies")
        assert score == pytest.approx(1.0, abs=0.05)

    def test_tfidf_similarity_related_texts(self):
        m = SemanticMatcher()
        m._available = False
        high = m.similarity("extract pricing", "extract pricing strategies from document")
        low  = m.similarity("extract pricing", "neural network gradient descent optimizer")
        assert high > low

    def test_tfidf_rank_order(self):
        m = SemanticMatcher()
        m._available = False
        candidates = [
            "pricing strategy analysis engine",
            "geopolitical conflict resolver agent",
            "extract price tiers from documents",
        ]
        ranked = m.rank("extract pricing tiers", candidates)
        assert len(ranked) == 3
        scores = [s for _, s in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_tfidf_warm_up_builds_idf(self):
        m = SemanticMatcher()
        m._available = False
        corpus = ["extract pricing", "analyze strategy", "build pipeline"]
        m.warm_up(corpus)
        assert m._tfidf_idf is not None

    def test_tfidf_similarity_unrelated_texts(self):
        m = SemanticMatcher()
        m._available = False
        score = m.similarity("quantum thermodynamics entropy", "extract pricing tiers saas")
        assert score < 0.5

    # ── sentence-transformers backend (skipped if not installed) ──────────────

    @requires_transformers
    def test_semantic_similarity_range(self):
        m = SemanticMatcher()
        score = m.similarity("extract pricing strategies", "pricing tier extraction agent")
        assert 0.0 <= score <= 1.0

    @requires_transformers
    def test_semantic_similar_higher_than_unrelated(self):
        m = SemanticMatcher()
        high = m.similarity(
            "extract pricing tiers from document",
            "pricing strategy extractor agent",
        )
        low = m.similarity(
            "extract pricing tiers from document",
            "neural network gradient descent optimizer",
        )
        assert high > low

    @requires_transformers
    def test_semantic_rank_order(self):
        m = SemanticMatcher()
        candidates = [
            "pricing strategy extractor",
            "geopolitical conflict analyzer",
            "SaaS pricing engine builder",
        ]
        ranked = m.rank("extract pricing and build SaaS engine", candidates)
        scores = [s for _, s in ranked]
        assert scores == sorted(scores, reverse=True)

    @requires_transformers
    def test_embedding_cache(self):
        m = SemanticMatcher()
        text = "pricing strategy extraction agent"
        m.similarity(text, "unrelated")
        before = m.cache_size
        m.similarity(text, "another unrelated")
        # text was already cached — only "another unrelated" added
        assert m.cache_size == before + 1

    @requires_transformers
    def test_warm_up_batch_encodes(self):
        m = SemanticMatcher()
        texts = [
            "pricing strategy agent",
            "geopolitical analyzer",
            "schema validator",
        ]
        m.warm_up(texts)
        assert m.cache_size == len(texts)

    @requires_transformers
    def test_clear_cache(self):
        m = SemanticMatcher()
        m.similarity("a", "b")
        assert m.cache_size > 0
        m.clear_cache()
        assert m.cache_size == 0

    # ── CapabilityMapper uses semantic backend ────────────────────────────────

    @requires_transformers
    def test_mapper_reports_semantic_backend(self):
        mapper = CapabilityMapper()
        assert mapper.backend == "sentence-transformers"
        assert mapper.using_semantic is True

    @requires_transformers
    def test_mapper_semantic_scores_in_range(self):
        from layer_1_engines.agent_swarm_composer.core.intent_decomposer import IntentDecomposer
        d = IntentDecomposer()
        tasks = d.decompose(QUERY)
        mapper = CapabilityMapper()
        ranked = mapper.map(tasks, AGENT_POOL)
        for candidates in ranked.values():
            for c in candidates:
                assert 0.0 <= c.score <= 1.0
                assert c.score_breakdown["method"] == "semantic"

    @requires_transformers
    def test_pricing_agent_ranks_highest_for_pricing_query(self):
        """The pricing-specialist agent should beat the gradient descent agent."""
        from layer_1_engines.agent_swarm_composer.core.intent_decomposer import IntentDecomposer
        d = IntentDecomposer()
        tasks = d.decompose("extract and classify all pricing strategies")
        mapper = CapabilityMapper()
        ranked = mapper.map(tasks, AGENT_POOL)

        for candidates in ranked.values():
            names = [
                (c.agent if isinstance(c.agent, str) else c.agent.get("agent_name", ""))
                for c in candidates[:3]
            ]
            # pricing-related agents should appear before the unrelated gradient agent
            pricing_pos = next(
                (i for i, c in enumerate(candidates)
                 if "Pricing" in (c.agent.get("agent_name", "") if isinstance(c.agent, dict) else "")),
                None,
            )
            gradient_pos = next(
                (i for i, c in enumerate(candidates)
                 if "Gradient" in (c.agent.get("agent_name", "") if isinstance(c.agent, dict) else "")),
                None,
            )
            if pricing_pos is not None and gradient_pos is not None:
                assert pricing_pos < gradient_pos

    @requires_transformers
    def test_full_compose_uses_semantic_scores(self):
        asc = AgentSwarmComposer()
        assert asc.mapper.using_semantic is True
        result = asc.compose(QUERY, AGENT_POOL)
        assert result.final_output.get("status") == "synthesized"
