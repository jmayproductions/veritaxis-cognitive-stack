"""
Tests for Resolution Strategy Selection & Immutable Audit Trail

This module tests the final resolution layer including:
- Strategy evaluation and selection
- Resolution execution
- Audit trail creation and verification
- Edge cases and failure modes

TESTING PHILOSOPHY:
- Test ALL strategies individually
- Test strategy selection logic
- Test audit trail integrity
- Test legal defensibility features
- Test replay attack detection
- Test tamper detection

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

import pytest
from datetime import datetime
from typing import List

from conflict_resolution.resolution_models import (
    ResolutionStrategy,
    ResolutionDecision,
    ResolutionContext,
    ResolutionPolicy,
    ResolutionOutcome,
    StrategyEvaluation,
    StrategyPrecondition,
    PreconditionType,
    RejectionReason,
    EntityOutcome,
    UncertaintySummary,
    AppliedConstraint,
    generate_resolution_id,
    compute_resolution_hash,
    CONSERVATIVE_POLICY,
    BALANCED_POLICY,
    AGGRESSIVE_POLICY,
)

from conflict_resolution.resolution_engine import (
    PreconditionEvaluator,
    StrategyEvaluatorEngine,
    StrategySelector,
    ResolutionEngine,
    resolve_conflict,
)

from conflict_resolution.audit_trail import (
    AuditTrail,
    AuditEntry,
    AuditTrailValidator,
    create_audit_entry,
    verify_audit_chain,
)

# Mock data structures for testing
from conflict_resolution.conflict_models import DetectedConflict as ConflictInstance, ConflictType, ResolutionClass
from conflict_resolution.weight_models import WeightedEntity, WeightBreakdown, ComponentScore, WeightComponent


# ============================================================================
# TEST FIXTURES
# ============================================================================

@pytest.fixture
def sample_weighted_entities():
    """Create sample weighted entities matching resolution_engine's expected API."""
    from types import SimpleNamespace
    def _make_entity(entity_id, composite_weight, authority, confidence, diversity):
        breakdown = SimpleNamespace(
            authority_score=SimpleNamespace(value=authority),
            diversity_score=SimpleNamespace(value=diversity),
        )
        return SimpleNamespace(
            entity_id=entity_id,
            entity_type="agent",
            composite_weight=composite_weight,
            confidence=confidence,
            breakdown=breakdown,
        )
    return [
        _make_entity("agent_A", 0.85, authority=0.9, confidence=0.8, diversity=0.7),
        _make_entity("agent_B", 0.45, authority=0.4, confidence=0.7, diversity=0.6),
        _make_entity("agent_C", 0.30, authority=0.3, confidence=0.6, diversity=0.5),
    ]


@pytest.fixture
def sample_conflicts():
    """Create sample conflicts matching resolution_engine's expected API."""
    from types import SimpleNamespace
    return [
        SimpleNamespace(
            conflict_id="conflict_1",
            conflict_type=ConflictType.AGENT_DISAGREEMENT,
            severity=0.6,
            severity_score=0.6,
            entities=["agent_A", "agent_B"],
            involved_entities=["agent_A", "agent_B"],
            resolution_class=ResolutionClass.VOTING,
            recommended_resolution_class=ResolutionClass.VOTING,
        ),
        SimpleNamespace(
            conflict_id="conflict_2",
            conflict_type=ConflictType.PRIORITY_COLLISION,
            severity=0.5,
            severity_score=0.5,
            entities=["agent_B", "agent_C"],
            involved_entities=["agent_B", "agent_C"],
            resolution_class=ResolutionClass.PRIORITY_BASED,
            recommended_resolution_class=ResolutionClass.PRIORITY_BASED,
        ),
    ]


@pytest.fixture
def sample_context(sample_conflicts, sample_weighted_entities):
    """Create sample resolution context."""
    return ResolutionContext(
        conflicts=sample_conflicts,
        weighted_entities=sample_weighted_entities,
        confidence_threshold=0.5,
        risk_tolerance=0.5,
    )


# ============================================================================
# PRECONDITION EVALUATOR TESTS
# ============================================================================

def test_weight_separation_sufficient(sample_context):
    """Test weight separation precondition with sufficient separation."""
    precond = PreconditionEvaluator.evaluate_weight_separation(
        sample_context,
        threshold=0.1
    )
    
    assert precond.precondition_type == PreconditionType.WEIGHT_SEPARATION
    assert precond.is_satisfied is True
    assert precond.actual_value == pytest.approx(0.40, abs=0.01)  # 0.85 - 0.45
    assert precond.threshold_value == 0.1


def test_weight_separation_insufficient(sample_context):
    """Test weight separation precondition with insufficient separation."""
    precond = PreconditionEvaluator.evaluate_weight_separation(
        sample_context,
        threshold=0.5  # Too high - will fail
    )
    
    assert precond.is_satisfied is False
    assert precond.actual_value < precond.threshold_value


def test_confidence_minimum_satisfied(sample_context):
    """Test confidence minimum precondition - satisfied."""
    precond = PreconditionEvaluator.evaluate_confidence_minimum(
        sample_context,
        threshold=0.5
    )
    
    assert precond.precondition_type == PreconditionType.CONFIDENCE_MINIMUM
    assert precond.is_satisfied is True
    # Average confidence: (0.8 + 0.7 + 0.6) / 3 ≈ 0.7
    assert precond.actual_value > 0.5


def test_authority_threshold_satisfied(sample_context):
    """Test authority threshold precondition - satisfied."""
    precond = PreconditionEvaluator.evaluate_authority_threshold(
        sample_context,
        threshold=0.7
    )
    
    assert precond.precondition_type == PreconditionType.AUTHORITY_THRESHOLD
    assert precond.is_satisfied is True
    # agent_A has authority=0.9 > 0.7
    assert precond.actual_value == 0.9


def test_independence_verified(sample_context):
    """Test independence verification precondition."""
    precond = PreconditionEvaluator.evaluate_independence_verified(
        sample_context,
        correlation_threshold=0.8
    )
    
    assert precond.precondition_type == PreconditionType.INDEPENDENCE_VERIFIED
    # Should check diversity scores


def test_majority_achieved(sample_context):
    """Test majority achievement precondition."""
    precond = PreconditionEvaluator.evaluate_majority_achieved(
        sample_context,
        threshold=0.5
    )
    
    assert precond.precondition_type == PreconditionType.MAJORITY_ACHIEVED
    # agent_A has majority of weight


def test_policy_applies_no_constraints(sample_context):
    """Test policy applies precondition with no constraints."""
    precond = PreconditionEvaluator.evaluate_policy_applies(sample_context)
    
    assert precond.precondition_type == PreconditionType.POLICY_APPLIES
    assert precond.is_satisfied is False  # No policy constraints


def test_policy_applies_with_constraints(sample_context):
    """Test policy applies precondition with constraints."""
    sample_context.policy_constraints.append(
        AppliedConstraint(
            constraint_type="regulatory",
            constraint_source="GDPR",
            constraint_description="Data privacy requirement",
            entities_excluded=["agent_C"],
        )
    )
    
    precond = PreconditionEvaluator.evaluate_policy_applies(sample_context)
    assert precond.is_satisfied is True


def test_deferral_safe_low_severity(sample_context):
    """Test deferral safe precondition with low severity conflicts."""
    precond = PreconditionEvaluator.evaluate_deferral_safe(sample_context)
    
    assert precond.precondition_type == PreconditionType.DEFERRAL_SAFE
    assert precond.is_satisfied is True  # All conflicts < 0.8 severity


def test_inaction_safe(sample_context):
    """Test inaction safe precondition."""
    precond = PreconditionEvaluator.evaluate_inaction_safe(sample_context)
    
    assert precond.precondition_type == PreconditionType.INACTION_SAFE
    # Should check if conflicts require action


# ============================================================================
# STRATEGY EVALUATOR TESTS
# ============================================================================

def test_evaluate_weighted_dominance(sample_context):
    """Test WEIGHTED_DOMINANCE strategy evaluation."""
    evaluator = StrategyEvaluatorEngine(BALANCED_POLICY)
    evaluation = evaluator.evaluate_weighted_dominance(sample_context)
    
    assert evaluation.strategy == ResolutionStrategy.WEIGHTED_DOMINANCE
    assert evaluation.is_applicable is True
    assert len(evaluation.preconditions) == 3
    assert all(p.is_satisfied for p in evaluation.preconditions)
    assert evaluation.confidence_score > 0.0


def test_evaluate_majority_consensus(sample_context):
    """Test MAJORITY_CONSENSUS strategy evaluation."""
    evaluator = StrategyEvaluatorEngine(BALANCED_POLICY)
    evaluation = evaluator.evaluate_majority_consensus(sample_context)
    
    assert evaluation.strategy == ResolutionStrategy.MAJORITY_CONSENSUS
    # May or may not be applicable depending on independence


def test_evaluate_authority_override(sample_context):
    """Test AUTHORITY_OVERRIDE strategy evaluation."""
    evaluator = StrategyEvaluatorEngine(BALANCED_POLICY)
    evaluation = evaluator.evaluate_authority_override(sample_context)
    
    assert evaluation.strategy == ResolutionStrategy.AUTHORITY_OVERRIDE
    # Should be applicable (agent_A has authority=0.9)
    assert evaluation.is_applicable is True


def test_evaluate_policy_precedence_no_policy(sample_context):
    """Test POLICY_PRECEDENCE evaluation with no policy."""
    evaluator = StrategyEvaluatorEngine(BALANCED_POLICY)
    evaluation = evaluator.evaluate_policy_precedence(sample_context)
    
    assert evaluation.strategy == ResolutionStrategy.POLICY_PRECEDENCE
    assert evaluation.is_applicable is False
    assert evaluation.rejection_reason == RejectionReason.PRECONDITION_FAILED


def test_evaluate_all_strategies(sample_context):
    """Test that ALL strategies are evaluated."""
    evaluator = StrategyEvaluatorEngine(BALANCED_POLICY)
    evaluations = evaluator.evaluate_all_strategies(sample_context)
    
    # Should have exactly 7 strategies
    assert len(evaluations) == 7
    
    strategies = [e.strategy for e in evaluations]
    assert ResolutionStrategy.WEIGHTED_DOMINANCE in strategies
    assert ResolutionStrategy.MAJORITY_CONSENSUS in strategies
    assert ResolutionStrategy.AUTHORITY_OVERRIDE in strategies
    assert ResolutionStrategy.POLICY_PRECEDENCE in strategies
    assert ResolutionStrategy.RISK_MINIMIZATION in strategies
    assert ResolutionStrategy.DEFERRED_EXECUTION in strategies
    assert ResolutionStrategy.NO_ACTION in strategies
    
    # At least some should be applicable
    applicable_count = sum(1 for e in evaluations if e.is_applicable)
    assert applicable_count > 0


# ============================================================================
# STRATEGY SELECTOR TESTS
# ============================================================================

def test_strategy_selector_balanced_policy(sample_context):
    """Test strategy selection with BALANCED_POLICY."""
    evaluator = StrategyEvaluatorEngine(BALANCED_POLICY)
    evaluations = evaluator.evaluate_all_strategies(sample_context)
    
    selector = StrategySelector(BALANCED_POLICY)
    selected = selector.select_strategy(evaluations)
    
    assert selected.is_applicable is True
    # BALANCED_POLICY prefers WEIGHTED_DOMINANCE after POLICY_PRECEDENCE
    # (and POLICY_PRECEDENCE should fail due to no policy constraints)


def test_strategy_selector_conservative_policy(sample_context):
    """Test strategy selection with CONSERVATIVE_POLICY."""
    evaluator = StrategyEvaluatorEngine(CONSERVATIVE_POLICY)
    evaluations = evaluator.evaluate_all_strategies(sample_context)
    
    selector = StrategySelector(CONSERVATIVE_POLICY)
    selected = selector.select_strategy(evaluations)
    
    assert selected.is_applicable is True
    # CONSERVATIVE_POLICY prefers POLICY_PRECEDENCE, then RISK_MINIMIZATION


def test_strategy_selector_aggressive_policy(sample_context):
    """Test strategy selection with AGGRESSIVE_POLICY."""
    evaluator = StrategyEvaluatorEngine(AGGRESSIVE_POLICY)
    evaluations = evaluator.evaluate_all_strategies(sample_context)
    
    selector = StrategySelector(AGGRESSIVE_POLICY)
    selected = selector.select_strategy(evaluations)
    
    assert selected.is_applicable is True
    # AGGRESSIVE_POLICY prefers AUTHORITY_OVERRIDE first


def test_strategy_selector_no_applicable():
    """Test strategy selector with no applicable strategies."""
    # Create evaluations where all strategies are rejected
    evaluations = [
        StrategyEvaluation(
            strategy=strategy,
            is_applicable=False,
            preconditions=[],
            tradeoffs=[],
            rejection_reason=RejectionReason.PRECONDITION_FAILED,
            confidence_score=0.0,
        )
        for strategy in ResolutionStrategy
    ]
    
    selector = StrategySelector(BALANCED_POLICY)
    
    with pytest.raises(ValueError, match="No applicable strategies"):
        selector.select_strategy(evaluations)


# ============================================================================
# RESOLUTION ENGINE TESTS
# ============================================================================

def test_resolution_engine_basic(sample_context):
    """Test basic resolution engine execution."""
    engine = ResolutionEngine(BALANCED_POLICY)
    decision = engine.resolve(sample_context)
    
    assert isinstance(decision, ResolutionDecision)
    assert decision.resolution_id is not None
    assert decision.selected_strategy in ResolutionStrategy
    assert len(decision.evaluated_strategies) == 7
    assert decision.outcome is not None
    assert decision.uncertainty_summary is not None


def test_resolution_weighted_dominance(sample_context):
    """Test resolution using WEIGHTED_DOMINANCE."""
    engine = ResolutionEngine(BALANCED_POLICY)
    decision = engine.resolve(sample_context)
    
    # Should likely select WEIGHTED_DOMINANCE
    # agent_A should win
    if decision.selected_strategy == ResolutionStrategy.WEIGHTED_DOMINANCE:
        assert len(decision.outcome.winning_entities) > 0
        winner = decision.outcome.winning_entities[0]
        assert winner.entity_id == "agent_A"


def test_resolution_execution_authorized(sample_context):
    """Test execution authorization logic."""
    engine = ResolutionEngine(BALANCED_POLICY)
    decision = engine.resolve(sample_context)
    
    # With balanced policy and good confidence, should be authorized
    if decision.uncertainty_summary.overall_confidence >= 0.5:
        assert decision.execution_authorized is True


def test_resolution_execution_rejected_low_confidence():
    """Test execution rejection due to low confidence."""
    # Create context with low-confidence entities
    from types import SimpleNamespace
    low_confidence_entities = [
        SimpleNamespace(
            entity_id="agent_A",
            entity_type="agent",
            composite_weight=0.5,
            confidence=0.2,  # Very low
            confidence_score=0.2,
            severity=0.5,
            severity_score=0.5,
            resolution_class=ResolutionClass.VOTING,
            recommended_resolution_class=ResolutionClass.VOTING,
            breakdown=SimpleNamespace(
                authority_score=SimpleNamespace(value=0.5),
                diversity_score=SimpleNamespace(value=0.5),
            ),
        ),
    ]
    
    from types import SimpleNamespace as _SN
    context = ResolutionContext(
        conflicts=[_SN(
            conflict_id="conflict_1",
            conflict_type=ConflictType.AGENT_DISAGREEMENT,
            severity_score=0.5,
            severity=0.5,
            involved_entities=[],
            entities=["agent_A"],
            recommended_resolution_class=ResolutionClass.VOTING,
            resolution_class=ResolutionClass.VOTING,
            blocking=False,
            reproducibility_hash="hash1",
        )],
        weighted_entities=low_confidence_entities,
        confidence_threshold=0.5,
    )
    
    engine = ResolutionEngine(BALANCED_POLICY)
    decision = engine.resolve(context)
    
    # Should reject due to low confidence
    assert decision.execution_authorized is False
    assert "confidence" in decision.authorization_reason.lower()


def test_resolution_reproducibility(sample_context):
    """Test that resolution is reproducible."""
    engine = ResolutionEngine(BALANCED_POLICY)
    
    decision1 = engine.resolve(sample_context)
    decision2 = engine.resolve(sample_context)
    
    # Should produce same strategy selection
    assert decision1.selected_strategy == decision2.selected_strategy
    
    # Reproducibility hashes should match (if timestamps match)
    # Note: In practice, timestamps would differ, making resolution_ids different
    # But selected strategy should be identical


def test_resolution_with_policy_constraints(sample_context):
    """Test resolution with policy constraints."""
    sample_context.policy_constraints.append(
        AppliedConstraint(
            constraint_type="regulatory",
            constraint_source="GDPR",
            constraint_description="Exclude agent_C",
            entities_excluded=["agent_C"],
        )
    )
    
    engine = ResolutionEngine(BALANCED_POLICY)
    decision = engine.resolve(sample_context)
    
    # Policy constraint should be applied
    assert len(decision.applied_constraints) > 0


# ============================================================================
# AUDIT TRAIL TESTS
# ============================================================================

def test_audit_trail_creation():
    """Test audit trail initialization."""
    trail = AuditTrail(trail_id="test_trail")
    
    assert trail.trail_id == "test_trail"
    assert len(trail.entries) == 0
    assert trail.latest_entry is None
    assert trail.latest_hash == "genesis"


def test_audit_trail_append(sample_context):
    """Test appending entry to audit trail."""
    trail = AuditTrail()
    
    # Create resolution decision
    engine = ResolutionEngine()
    decision = engine.resolve(sample_context)
    
    # Append to trail
    entry = trail.append(decision, audit_reason="Test resolution")
    
    assert isinstance(entry, AuditEntry)
    assert entry.resolution_id == decision.resolution_id
    assert entry.selected_strategy == decision.selected_strategy.value
    assert entry.previous_entry_hash == "genesis"
    assert len(trail.entries) == 1


def test_audit_trail_chaining(sample_context):
    """Test audit trail hash chaining."""
    trail = AuditTrail()
    engine = ResolutionEngine()
    
    import dataclasses
    from datetime import timedelta
    base_ts = datetime.utcnow()
    # Append multiple decisions
    ctx1 = dataclasses.replace(sample_context, context_timestamp=base_ts)
    decision1 = engine.resolve(ctx1)
    entry1 = trail.append(decision1)

    # Modify context slightly to get different resolution_id
    ctx2 = dataclasses.replace(sample_context, context_timestamp=base_ts + timedelta(seconds=1))
    decision2 = engine.resolve(ctx2)
    entry2 = trail.append(decision2)
    
    # Check chaining
    assert entry1.previous_entry_hash == "genesis"
    assert entry2.previous_entry_hash == entry1.entry_hash
    assert trail.verify_chain_integrity() is True


def test_audit_trail_replay_detection(sample_context):
    """Test replay attack detection."""
    trail = AuditTrail()
    engine = ResolutionEngine()
    
    decision = engine.resolve(sample_context)
    trail.append(decision)
    
    # Try to append same decision again
    with pytest.raises(ValueError, match="already exists"):
        trail.append(decision)


def test_audit_trail_export_import(sample_context):
    """Test audit trail export and import."""
    trail = AuditTrail(trail_id="export_test")
    engine = ResolutionEngine()
    
    # Add some entries
    decision = engine.resolve(sample_context)
    trail.append(decision)
    
    # Export
    json_str = trail.export_to_json()
    assert "export_test" in json_str
    
    # Import
    imported_trail = AuditTrail.import_from_json(json_str)
    
    assert imported_trail.trail_id == "export_test"
    assert len(imported_trail.entries) == 1
    assert imported_trail.verify_chain_integrity() is True


def test_audit_trail_integrity_verification(sample_context):
    """Test audit trail integrity verification."""
    trail = AuditTrail()
    engine = ResolutionEngine()
    
    import dataclasses
    from datetime import timedelta
    base_ts = datetime.utcnow()
    # Add entries
    for i in range(3):
        ctx = dataclasses.replace(sample_context, context_timestamp=base_ts + timedelta(seconds=i + 1))
        decision = engine.resolve(ctx)
        trail.append(decision)

    # Verify integrity
    assert trail.verify_chain_integrity() is True
    
    # Manually corrupt chain (in real scenario, this would be prevented)
    # We'd need to break the frozen dataclass to test this properly
    # But we can test the verification logic


def test_audit_entry_hash_computation(sample_context):
    """Test audit entry hash computation."""
    engine = ResolutionEngine()
    decision = engine.resolve(sample_context)
    
    entry = create_audit_entry(decision, previous_hash="test_hash")
    
    assert entry.entry_hash is not None
    assert len(entry.entry_hash) == 64  # SHA-256 hash
    assert entry.previous_entry_hash == "test_hash"


def test_verify_audit_chain_function():
    """Test verify_audit_chain utility function."""
    # Empty chain
    assert verify_audit_chain([]) is True
    
    # Single entry
    entry1 = AuditEntry(
        entry_id="entry_1",
        previous_entry_hash="genesis",
        entry_timestamp=datetime.utcnow(),
        resolution_id="res_1",
        selected_strategy="WEIGHTED_DOMINANCE",
        execution_authorized=True,
        winning_entity_ids=["agent_A"],
        losing_entity_ids=["agent_B"],
        evaluated_strategies=[],
        conflict_ids=["conflict_1"],
        applied_constraints=[],
        overall_confidence=0.8,
        uncertainty_acceptable=True,
        engine_version="1.0.0",
        reproducibility_hash="hash123",
    )
    
    assert verify_audit_chain([entry1]) is True


# ============================================================================
# AUDIT TRAIL VALIDATOR TESTS
# ============================================================================

def test_audit_trail_validator_valid_trail(sample_context):
    """Test validator with valid trail."""
    trail = AuditTrail()
    engine = ResolutionEngine()
    
    import dataclasses
    from datetime import timedelta
    base_ts = datetime.utcnow()
    for i in range(3):
        ctx = dataclasses.replace(sample_context, context_timestamp=base_ts + timedelta(seconds=i + 1))
        decision = engine.resolve(ctx)
        trail.append(decision)

    validator = AuditTrailValidator()
    findings = validator.validate_trail(trail)
    
    assert findings['valid'] is True
    assert len(findings['errors']) == 0
    assert findings['statistics']['total_entries'] == 3


def test_audit_trail_validator_statistics(sample_context):
    """Test validator statistics computation."""
    trail = AuditTrail()
    engine = ResolutionEngine()
    
    decision = engine.resolve(sample_context)
    trail.append(decision)
    
    validator = AuditTrailValidator()
    findings = validator.validate_trail(trail)
    
    stats = findings['statistics']
    assert 'total_entries' in stats
    assert 'authorized_executions' in stats
    assert 'rejected_executions' in stats
    assert 'strategies_used' in stats


def test_detect_replay_attempts(sample_context):
    """Test replay attempt detection."""
    trail = AuditTrail()
    engine = ResolutionEngine()
    
    # Add some entries (would need same conflict IDs to trigger replay detection)
    decision = engine.resolve(sample_context)
    trail.append(decision)
    
    validator = AuditTrailValidator()
    replays = validator.detect_replay_attempts(trail)
    
    # Single entry shouldn't have replays
    assert len(replays) == 0


# ============================================================================
# POLICY TESTS
# ============================================================================

def test_conservative_policy():
    """Test conservative policy settings."""
    assert CONSERVATIVE_POLICY.name == "conservative"
    assert CONSERVATIVE_POLICY.minimum_confidence == 0.7
    assert CONSERVATIVE_POLICY.minimum_weight_separation == 0.2
    assert CONSERVATIVE_POLICY.maximum_risk_tolerance == 0.2
    assert CONSERVATIVE_POLICY.require_unanimous_for_high_risk is True
    
    # Check strategy preferences
    assert CONSERVATIVE_POLICY.strategy_preference_order[0] == ResolutionStrategy.POLICY_PRECEDENCE


def test_balanced_policy():
    """Test balanced policy settings."""
    assert BALANCED_POLICY.name == "balanced"
    assert BALANCED_POLICY.minimum_confidence == 0.5
    assert BALANCED_POLICY.minimum_weight_separation == 0.1
    assert BALANCED_POLICY.maximum_risk_tolerance == 0.5


def test_aggressive_policy():
    """Test aggressive policy settings."""
    assert AGGRESSIVE_POLICY.name == "aggressive"
    assert AGGRESSIVE_POLICY.minimum_confidence == 0.3
    assert AGGRESSIVE_POLICY.allow_no_action is False
    
    # Check strategy preferences
    assert AGGRESSIVE_POLICY.strategy_preference_order[0] == ResolutionStrategy.AUTHORITY_OVERRIDE


def test_policy_preference_rank():
    """Test policy preference ranking."""
    rank = BALANCED_POLICY.prefers_strategy(ResolutionStrategy.WEIGHTED_DOMINANCE)
    assert rank >= 0
    
    # Strategy not in order should return -1
    # (all strategies should be in order for these policies)


# ============================================================================
# UTILITY FUNCTION TESTS
# ============================================================================

def test_generate_resolution_id(sample_context):
    """Test resolution ID generation."""
    id1 = generate_resolution_id(sample_context)
    id2 = generate_resolution_id(sample_context)
    
    assert id1.startswith("resolution_")
    # Same context should generate same ID (if timestamp same)
    # But in practice, timestamps differ


def test_compute_resolution_hash(sample_context):
    """Test resolution hash computation."""
    engine = ResolutionEngine()
    decision = engine.resolve(sample_context)
    
    hash1 = compute_resolution_hash(decision)
    hash2 = compute_resolution_hash(decision)
    
    assert hash1 == hash2  # Deterministic
    assert len(hash1) == 64  # SHA-256


def test_resolution_decision_validation(sample_context):
    """Test resolution decision validation."""
    engine = ResolutionEngine()
    decision = engine.resolve(sample_context)
    
    # Decision should be valid
    assert decision.resolution_id is not None
    assert decision.selected_strategy in [e.strategy for e in decision.evaluated_strategies]
    
    # Selected strategy must be applicable
    selected_eval = next(
        e for e in decision.evaluated_strategies
        if e.strategy == decision.selected_strategy
    )
    assert selected_eval.is_applicable is True


# ============================================================================
# EDGE CASE TESTS
# ============================================================================

def test_resolution_with_empty_conflicts():
    """Test resolution with no conflicts."""
    context = ResolutionContext(
        conflicts=[],
        weighted_entities=[],
    )
    
    engine = ResolutionEngine()
    
    # Should handle gracefully (may fail or return NO_ACTION)
    try:
        decision = engine.resolve(context)
        # If successful, should select a passive strategy
        assert decision.selected_strategy in (ResolutionStrategy.NO_ACTION, ResolutionStrategy.DEFERRED_EXECUTION)
    except ValueError:
        # May fail due to no applicable strategies - also acceptable
        pass


def test_resolution_with_single_entity():
    """Test resolution with single entity (no conflict)."""
    from types import SimpleNamespace
    single_entity = [
        SimpleNamespace(
            entity_id="agent_A",
            entity_type="agent",
            composite_weight=0.8,
            confidence=0.8,
            confidence_score=0.8,
            severity=0.5,
            severity_score=0.5,
            resolution_class=ResolutionClass.VOTING,
            recommended_resolution_class=ResolutionClass.VOTING,
            breakdown=SimpleNamespace(
                authority_score=SimpleNamespace(value=0.8),
                diversity_score=SimpleNamespace(value=0.7),
            ),
        ),
    ]
    
    from types import SimpleNamespace as _SN
    context = ResolutionContext(
        conflicts=[_SN(
            conflict_id="conflict_1",
            conflict_type=ConflictType.AGENT_DISAGREEMENT,
            severity_score=0.5,
            severity=0.5,
            involved_entities=[],
            entities=["agent_A"],
            recommended_resolution_class=ResolutionClass.VOTING,
            resolution_class=ResolutionClass.VOTING,
            blocking=False,
            reproducibility_hash="hash1",
        )],
        weighted_entities=single_entity,
    )
    
    engine = ResolutionEngine()
    decision = engine.resolve(context)
    
    # Single entity should win by default
    assert len(decision.outcome.winning_entities) > 0


def test_convenience_function_resolve_conflict(sample_context):
    """Test convenience function for resolution."""
    decision = resolve_conflict(sample_context, policy=BALANCED_POLICY)
    
    assert isinstance(decision, ResolutionDecision)
    assert decision.selected_strategy in ResolutionStrategy


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_complete_resolution_pipeline(sample_context):
    """Test complete resolution pipeline with audit trail."""
    # Create audit trail
    trail = AuditTrail(trail_id="integration_test")
    
    # Resolve conflict
    engine = ResolutionEngine(BALANCED_POLICY)
    decision = engine.resolve(sample_context, audit_trail_hash=trail.latest_hash)
    
    # Append to trail
    entry = trail.append(decision, audit_reason="Integration test")
    
    # Verify everything
    assert decision.resolution_id is not None
    assert entry.entry_hash is not None
    assert trail.verify_chain_integrity() is True
    
    # Validate trail
    validator = AuditTrailValidator()
    findings = validator.validate_trail(trail)
    assert findings['valid'] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
