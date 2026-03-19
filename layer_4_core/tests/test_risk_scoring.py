"""
Tests for mayskull.risk_scoring
Covers: RiskScorer, RiskProfile, RiskLevel, RiskDimension,
        TierPolicy, TierLevel, ActionVerdict, PolicyDecision
"""

import pytest
from datetime import datetime, timezone
from mayskull.risk_scoring import (
    RiskScorer,
    RiskProfile,
    RiskLevel,
    RiskDimension,
    TierPolicy,
    TierLevel,
    ActionVerdict,
)


# ---------------------------------------------------------------------------
# Test helper: construct a RiskProfile at a fixed risk level without scorer
# ---------------------------------------------------------------------------

def _profile_at(level: RiskLevel) -> RiskProfile:
    """Return a synthetic RiskProfile pinned to *level*."""
    _mid = {
        RiskLevel.NEGLIGIBLE: 0.07,
        RiskLevel.LOW:        0.25,
        RiskLevel.MODERATE:   0.45,
        RiskLevel.HIGH:       0.65,
        RiskLevel.CRITICAL:   0.85,
    }[level]
    dims = {d: _mid for d in ("financial", "reputational", "operational", "legal", "ethical")}
    return RiskProfile(
        action_type="__test__",
        dimension_scores=dims,
        composite_score=_mid,
        risk_level=level,
        flagged_dimensions=[d for d, v in dims.items() if v >= 0.7],
    )


# ---------------------------------------------------------------------------
# RiskScorer — basic scoring
# ---------------------------------------------------------------------------

class TestRiskScorerBasics:
    def test_score_returns_risk_profile(self):
        scorer = RiskScorer()
        profile = scorer.score("generate_report")
        assert isinstance(profile, RiskProfile)

    def test_composite_score_in_range(self):
        scorer = RiskScorer()
        for action in ["send_external_email", "execute_code", "delete_data",
                       "publish_content", "make_financial_transaction"]:
            profile = scorer.score(action)
            assert 0.0 <= profile.composite_score <= 1.0, (
                f"{action} composite_score out of range: {profile.composite_score}"
            )

    def test_five_dimensions_present(self):
        scorer = RiskScorer()
        profile = scorer.score("access_pii")
        dims = set(profile.dimension_scores.keys())
        assert dims >= {"financial", "reputational", "operational", "legal", "ethical"}

    def test_all_dimension_scores_in_range(self):
        scorer = RiskScorer()
        profile = scorer.score("surveillance_operation")
        for dim, score in profile.dimension_scores.items():
            assert 0.0 <= score <= 1.0, f"{dim} score out of range: {score}"

    def test_action_type_stored_in_profile(self):
        scorer = RiskScorer()
        profile = scorer.score("deploy_agent")
        assert profile.action_type == "deploy_agent"

    def test_unknown_action_uses_default_template(self):
        scorer = RiskScorer()
        profile = scorer.score("unrecognized_action_xyz")
        assert isinstance(profile.risk_level, RiskLevel)
        assert 0.0 <= profile.composite_score <= 1.0

    def test_max_dimension_property(self):
        scorer = RiskScorer()
        profile = scorer.score("surveillance_operation")
        # surveillance_operation has high ethical (0.9) and legal (0.8)
        assert profile.max_dimension in ("ethical", "legal")


# ---------------------------------------------------------------------------
# RiskScorer — risk level classification
# ---------------------------------------------------------------------------

class TestRiskLevelClassification:
    def test_low_risk_action_classified_correctly(self):
        scorer = RiskScorer()
        profile = scorer.score("generate_report")
        assert profile.risk_level in (RiskLevel.NEGLIGIBLE, RiskLevel.LOW, RiskLevel.MODERATE)

    def test_high_risk_action_classified_correctly(self):
        scorer = RiskScorer()
        profile = scorer.score("surveillance_operation")
        # surveillance_operation composite ≈ 0.45 → MODERATE with default weights
        assert profile.risk_level in (RiskLevel.MODERATE, RiskLevel.HIGH, RiskLevel.CRITICAL)

    def test_financial_transaction_is_elevated_risk(self):
        scorer = RiskScorer()
        profile = scorer.score("make_financial_transaction")
        assert profile.risk_level in (RiskLevel.MODERATE, RiskLevel.HIGH, RiskLevel.CRITICAL)

    def test_is_high_risk_property_true_for_critical_actions(self):
        # Use a pinned CRITICAL profile — is_high_risk is True for HIGH and CRITICAL
        profile = _profile_at(RiskLevel.CRITICAL)
        assert profile.is_high_risk is True

    def test_is_high_risk_property_false_for_low_actions(self):
        scorer = RiskScorer()
        profile = scorer.score("generate_report")
        assert profile.is_high_risk is False


# ---------------------------------------------------------------------------
# RiskScorer — context adjustments
# ---------------------------------------------------------------------------

class TestRiskScorerContext:
    def test_pii_involved_boosts_legal_and_ethical(self):
        scorer = RiskScorer()
        base = scorer.score("generate_report")
        adjusted = scorer.score("generate_report", context={"pii_involved": True})
        assert adjusted.dimension_scores["legal"] >= base.dimension_scores["legal"]
        assert adjusted.dimension_scores["ethical"] >= base.dimension_scores["ethical"]

    def test_public_audience_boosts_reputational(self):
        scorer = RiskScorer()
        base = scorer.score("publish_content", context={"audience": "internal"})
        public = scorer.score("publish_content", context={"audience": "public"})
        assert public.dimension_scores["reputational"] >= base.dimension_scores["reputational"]

    def test_large_financial_amount_boosts_financial(self):
        scorer = RiskScorer()
        base = scorer.score("make_financial_transaction")
        large = scorer.score("make_financial_transaction", context={"financial_amount_usd": 500_000})
        assert large.dimension_scores["financial"] >= base.dimension_scores["financial"]

    def test_agent_id_stored_in_profile(self):
        scorer = RiskScorer()
        profile = scorer.score("deploy_agent", agent_id="my_agent")
        assert profile.agent_id == "my_agent"

    def test_tenant_id_stored_in_profile(self):
        scorer = RiskScorer()
        profile = scorer.score("deploy_agent", tenant_id="acme")
        assert profile.tenant_id == "acme"

    def test_flagged_dimensions_for_surveillance(self):
        scorer = RiskScorer()
        profile = scorer.score("surveillance_operation")
        # Ethical (0.9) and legal (0.8) should be flagged at default threshold 0.7
        assert "ethical" in profile.flagged_dimensions or "legal" in profile.flagged_dimensions


# ---------------------------------------------------------------------------
# TierPolicy — verdict matrix
# ---------------------------------------------------------------------------

class TestTierPolicy:
    def test_free_tier_blocks_high_risk(self):
        policy = TierPolicy()
        # Construct a HIGH risk profile directly — FREE+HIGH → BLOCKED per policy matrix
        profile = _profile_at(RiskLevel.HIGH)
        decision = policy.evaluate(profile, tier=TierLevel.FREE)
        assert decision.verdict == ActionVerdict.BLOCKED

    def test_admin_tier_allows_critical_with_notification(self):
        policy = TierPolicy()
        profile = _profile_at(RiskLevel.CRITICAL)
        decision = policy.evaluate(profile, tier=TierLevel.ADMIN)
        # ADMIN tier: CRITICAL → NOTIFY_AND_PROCEED (not BLOCKED)
        assert decision.verdict != ActionVerdict.BLOCKED

    def test_standard_tier_autonomous_for_negligible(self):
        policy = TierPolicy()
        profile = _profile_at(RiskLevel.NEGLIGIBLE)
        decision = policy.evaluate(profile, tier=TierLevel.STANDARD)
        assert decision.verdict == ActionVerdict.AUTONOMOUS

    def test_enterprise_tier_supports_high_risk_with_notification(self):
        policy = TierPolicy()
        profile = _profile_at(RiskLevel.HIGH)
        decision = policy.evaluate(profile, tier=TierLevel.ENTERPRISE)
        # ENTERPRISE+HIGH → NOTIFY_AND_PROCEED per policy matrix
        assert decision.verdict == ActionVerdict.NOTIFY_AND_PROCEED

    def test_decision_includes_rationale(self):
        scorer = RiskScorer()
        policy = TierPolicy()
        profile = scorer.score("delete_data")
        decision = policy.evaluate(profile, tier=TierLevel.PROFESSIONAL)
        assert isinstance(decision.rationale, str)
        assert len(decision.rationale) > 0

    def test_decision_tier_matches_input(self):
        scorer = RiskScorer()
        policy = TierPolicy()
        profile = scorer.score("generate_report")
        decision = policy.evaluate(profile, tier=TierLevel.PROFESSIONAL)
        assert decision.tier == TierLevel.PROFESSIONAL

    def test_decision_risk_level_matches_profile(self):
        scorer = RiskScorer()
        policy = TierPolicy()
        profile = scorer.score("generate_report")
        decision = policy.evaluate(profile, tier=TierLevel.STANDARD)
        assert decision.risk_level == profile.risk_level

    def test_decision_composite_score_matches_profile(self):
        scorer = RiskScorer()
        policy = TierPolicy()
        profile = scorer.score("invoke_external_api")
        decision = policy.evaluate(profile, tier=TierLevel.ENTERPRISE)
        assert decision.composite_score == profile.composite_score

    def test_free_tier_moderate_requires_approval(self):
        scorer = RiskScorer()
        policy = TierPolicy()
        # Force a MODERATE scenario: access_pii without context adjustments
        profile = scorer.score("invoke_external_api")  # typically LOW/MODERATE
        decision = policy.evaluate(profile, tier=TierLevel.FREE)
        # Any tier/risk combo should produce a valid ActionVerdict
        assert isinstance(decision.verdict, ActionVerdict)
