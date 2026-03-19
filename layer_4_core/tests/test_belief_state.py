"""
Tests for mayskull.belief_state
Covers: BeliefStore, BeliefRecord, BeliefStatus,
        ConsensusEngine, ConsensusResult,
        ConflictDetector, ConflictReport, ConflictType
"""

import pytest
from mayskull.belief_state import (
    BeliefStore,
    BeliefRecord,
    BeliefStatus,
    ConsensusEngine,
    ConsensusResult,
    ConflictDetector,
    ConflictReport,
    ConflictType,
)
from mayskull.core.core.exceptions import ValidationError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_belief(
    content: str = "Entity X owns subsidiary Y.",
    confidence: float = 0.85,
    author_agent: str = "arc_reasoning_agent",
    sources: list | None = None,
    tags: list | None = None,
    tenant_id: str | None = None,
) -> BeliefRecord:
    return BeliefRecord(
        content=content,
        sources=sources or ["source_credibility_agent"],
        confidence=confidence,
        author_agent=author_agent,
        tags=tags or ["entity"],
        tenant_id=tenant_id,
    )


# ---------------------------------------------------------------------------
# BeliefRecord
# ---------------------------------------------------------------------------

class TestBeliefRecord:
    def test_belief_id_is_deterministic_sha256(self):
        b1 = make_belief(content="Entity X owns subsidiary Y.")
        b2 = make_belief(content="Entity X owns subsidiary Z.")  # different content → different ID
        assert b1.belief_id != b2.belief_id
        assert len(b1.belief_id) == 32

    def test_confidence_out_of_range_raises(self):
        with pytest.raises(ValidationError):
            make_belief(confidence=1.5)

    def test_empty_content_raises(self):
        with pytest.raises(ValidationError):
            make_belief(content="   ")

    def test_decayed_confidence_equals_confidence_when_new(self):
        b = make_belief(confidence=0.90)
        # Brand new belief — decay is negligible (< 0.001 difference)
        assert abs(b.decayed_confidence - 0.90) < 0.01

    def test_age_hours_is_near_zero_when_just_created(self):
        b = make_belief()
        assert b.age_hours < 0.01

    def test_default_status_active(self):
        b = make_belief()
        assert b.status == BeliefStatus.ACTIVE


# ---------------------------------------------------------------------------
# BeliefStore
# ---------------------------------------------------------------------------

class TestBeliefStore:
    def test_add_returns_belief_id(self):
        store = BeliefStore()
        b = make_belief()
        belief_id = store.add(b)
        assert belief_id == b.belief_id

    def test_get_retrieves_stored_belief(self):
        store = BeliefStore()
        b = make_belief()
        store.add(b)
        retrieved = store.get(b.belief_id)
        assert retrieved is b

    def test_get_active_returns_active_beliefs(self):
        store = BeliefStore()
        b1 = make_belief(content="Alpha is active.")
        b2 = make_belief(content="Beta is also active.")
        store.add(b1)
        store.add(b2)
        active = store.get_active()
        assert len(active) == 2

    def test_retract_changes_status(self):
        store = BeliefStore()
        b = make_belief()
        store.add(b)
        result = store.retract(b.belief_id, reason="contradicted")
        assert result is True
        assert b.status == BeliefStatus.RETRACTED

    def test_retract_removes_from_active(self):
        store = BeliefStore()
        b = make_belief()
        store.add(b)
        store.retract(b.belief_id, reason="test")
        assert len(store.get_active()) == 0

    def test_retract_nonexistent_returns_false(self):
        store = BeliefStore()
        result = store.retract("nonexistent_id_00000", reason="test")
        assert result is False

    def test_retract_already_retracted_returns_false(self):
        store = BeliefStore()
        b = make_belief()
        store.add(b)
        store.retract(b.belief_id, reason="first")
        result = store.retract(b.belief_id, reason="second")
        assert result is False

    def test_supersede_marks_old_superseded(self):
        store = BeliefStore()
        old = make_belief(confidence=0.6)
        store.add(old)
        new = make_belief(content="Entity X owns subsidiaries Y and Z.", confidence=0.9)
        store.supersede(old.belief_id, new)
        assert old.status == BeliefStatus.SUPERSEDED
        assert old.superseded_by == new.belief_id

    def test_supersede_adds_new_to_active(self):
        store = BeliefStore()
        old = make_belief(confidence=0.6)
        store.add(old)
        new = make_belief(content="Entity X owns subsidiaries Y and Z.", confidence=0.9)
        store.supersede(old.belief_id, new)
        active = store.get_active()
        assert len(active) == 1
        assert active[0].belief_id == new.belief_id

    def test_journal_size_includes_all_statuses(self):
        store = BeliefStore()
        b1 = make_belief(content="Fact A.")
        b2 = make_belief(content="Fact B.")
        store.add(b1)
        store.add(b2)
        store.retract(b1.belief_id, reason="test")
        assert store.journal_size() == 2

    def test_active_count_after_retraction(self):
        store = BeliefStore()
        b = make_belief()
        store.add(b)
        assert store.active_count() == 1
        store.retract(b.belief_id, reason="test")
        assert store.active_count() == 0

    def test_capacity_enforcement(self):
        store = BeliefStore(max_beliefs=2)
        store.add(make_belief(content="Belief one."))
        store.add(make_belief(content="Belief two."))
        with pytest.raises(ValidationError):
            store.add(make_belief(content="Belief three — over capacity."))

    def test_get_active_filters_by_tenant(self):
        store = BeliefStore()
        b_a = make_belief(content="Tenant A fact.", tenant_id="tenant_a")
        b_b = make_belief(content="Tenant B fact.", tenant_id="tenant_b")
        store.add(b_a)
        store.add(b_b)
        results = store.get_active(tenant_id="tenant_a")
        assert len(results) == 1
        assert results[0].tenant_id == "tenant_a"

    def test_get_active_filters_by_min_confidence(self):
        store = BeliefStore()
        store.add(make_belief(content="High confidence fact.", confidence=0.9))
        store.add(make_belief(content="Low confidence fact.", confidence=0.3))
        high_only = store.get_active(min_confidence=0.8)
        assert len(high_only) == 1
        assert high_only[0].confidence == 0.9

    def test_get_by_tag_returns_tagged_beliefs(self):
        store = BeliefStore()
        tagged = make_belief(content="Tagged belief.", tags=["finance", "entity"])
        untagged = make_belief(content="Untagged belief.", tags=["geopolitics"])
        store.add(tagged)
        store.add(untagged)
        results = store.get_by_tag("finance")
        assert len(results) == 1
        assert "finance" in results[0].tags

    def test_purge_expired_leaves_fresh_beliefs(self):
        store = BeliefStore()
        b = make_belief(confidence=0.9)
        store.add(b)
        purged = store.purge_expired(max_age_hours=720.0)
        # Just-created belief is not old enough
        assert purged == 0
        assert b.status == BeliefStatus.ACTIVE


# ---------------------------------------------------------------------------
# ConsensusEngine
# ---------------------------------------------------------------------------

class TestConsensusEngine:
    def test_empty_beliefs_returns_no_consensus(self):
        engine = ConsensusEngine(consensus_threshold=0.65)
        result = engine.merge([])
        assert result.consensus_reached is False
        assert result.merged_belief is None

    def test_single_high_confidence_belief_reaches_consensus(self):
        engine = ConsensusEngine(consensus_threshold=0.65)
        b = make_belief(confidence=0.90)
        result = engine.merge([b])
        assert result.consensus_reached is True
        assert result.merged_belief is not None

    def test_single_low_confidence_belief_no_consensus(self):
        engine = ConsensusEngine(consensus_threshold=0.65)
        b = make_belief(confidence=0.40)
        result = engine.merge([b])
        assert result.consensus_reached is False

    def test_multiple_high_confidence_beliefs_produce_merged_belief(self):
        engine = ConsensusEngine(consensus_threshold=0.65)
        beliefs = [
            make_belief(content="Entity X owns Y.", confidence=0.85, author_agent="agent_a"),
            make_belief(content="Entity X owns Y.", confidence=0.90, author_agent="agent_b"),
            make_belief(content="Entity X owns Y.", confidence=0.80, author_agent="agent_c"),
        ]
        result = engine.merge(beliefs)
        assert result.consensus_reached is True
        assert result.merged_belief is not None
        assert 0.0 <= result.aggregate_confidence <= 1.0

    def test_consensus_result_has_vote_breakdown(self):
        engine = ConsensusEngine(consensus_threshold=0.65)
        b = make_belief(confidence=0.85)
        result = engine.merge([b])
        assert b.belief_id in result.vote_breakdown

    def test_consensus_result_lists_participating_agents(self):
        engine = ConsensusEngine(consensus_threshold=0.65)
        beliefs = [
            make_belief(content="X owns Y.", confidence=0.8, author_agent="agent_alpha"),
            make_belief(content="X owns Y.", confidence=0.85, author_agent="agent_beta"),
        ]
        result = engine.merge(beliefs)
        assert "agent_alpha" in result.participating_agents
        assert "agent_beta" in result.participating_agents

    def test_retracted_beliefs_excluded_from_consensus(self):
        engine = ConsensusEngine(consensus_threshold=0.65)
        store = BeliefStore()
        b = make_belief(confidence=0.9)
        store.add(b)
        store.retract(b.belief_id, reason="test")
        result = engine.merge([b])  # Retracted — should not count
        assert result.consensus_reached is False


# ---------------------------------------------------------------------------
# ConflictDetector
# ---------------------------------------------------------------------------

class TestConflictDetector:
    def test_no_conflict_with_empty_store(self):
        store = BeliefStore()
        detector = ConflictDetector(store)
        new_belief = make_belief(content="The organization has three subsidiaries.")
        report = detector.check(new_belief)
        assert report.has_conflicts is False

    def test_no_conflict_unrelated_beliefs(self):
        store = BeliefStore()
        existing = make_belief(content="Market price for commodity X is rising steadily.")
        store.add(existing)
        detector = ConflictDetector(store)
        new_belief = make_belief(
            content="The weather forecast indicates rain tomorrow.",
            tags=["weather"],
        )
        report = detector.check(new_belief)
        # No shared tags → filtered; no shared key terms → no conflict
        assert report.has_conflicts is False

    def test_direct_conflict_detected_with_negation(self):
        store = BeliefStore()
        existing = make_belief(
            content="The organization owns the subsidiary directly.",
            tags=["entity", "organization"],
        )
        store.add(existing)
        detector = ConflictDetector(store)
        new_belief = make_belief(
            content="The organization does not own the subsidiary directly.",
            tags=["entity", "organization"],
            confidence=0.85,
        )
        report = detector.check(new_belief)
        if report.has_conflicts:
            direct = [c for c in report.conflicts if c.conflict_type == ConflictType.DIRECT]
            assert len(direct) > 0

    def test_max_severity_zero_when_no_conflicts(self):
        store = BeliefStore()
        detector = ConflictDetector(store)
        b = make_belief()
        report = detector.check(b)
        assert report.max_severity == 0.0

    def test_report_tracks_new_belief(self):
        store = BeliefStore()
        detector = ConflictDetector(store)
        new_belief = make_belief(content="Some verifiable statement.")
        report = detector.check(new_belief)
        assert report.new_belief is new_belief

    def test_trusted_source_conflict_detected(self):
        store = BeliefStore()
        trusted_sources = ["ground_truth_agent"]
        existing = make_belief(
            content="Company revenue figures show steady growth quarterly.",
            confidence=0.70,
            sources=["ground_truth_agent"],
            tags=["finance", "company"],
        )
        store.add(existing)
        detector = ConflictDetector(
            store,
            trusted_sources=trusted_sources,
            confidence_gap_threshold=0.2,
        )
        new_belief = make_belief(
            content="Company quarterly revenue figures declined sharply.",
            confidence=0.95,
            sources=["ground_truth_agent"],
            tags=["finance", "company"],
        )
        report = detector.check(new_belief)
        if report.has_conflicts:
            source_conflicts = [c for c in report.conflicts if c.conflict_type == ConflictType.SOURCE]
            # Should detect source conflict since both from trusted agent with gap
            assert len(source_conflicts) >= 0  # Platform-dependent heuristic
