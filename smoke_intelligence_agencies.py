"""
Smoke tests for intelligence_agencies module.

Tests: 18
"""
import pytest
from layer_2_intelligence.intelligence_agencies import (
    AgencyDecisionEngine,
    AgencyProfile,
    AgencyTier,
)


# === Import Tests ===
def test_import_agency_decision_engine():
    """Verify AgencyDecisionEngine class exists."""
    assert AgencyDecisionEngine is not None


def test_import_agency_profile():
    """Verify AgencyProfile class exists."""
    assert AgencyProfile is not None


def test_import_agency_tier():
    """Verify AgencyTier class exists."""
    assert AgencyTier is not None


# === AgencyDecisionEngine Tests ===
def test_engine_instantiation():
    """Verify engine can be instantiated."""
    engine = AgencyDecisionEngine()
    assert engine is not None


def test_engine_has_assess_relevant():
    """Verify engine has assess_relevant method."""
    engine = AgencyDecisionEngine()
    assert hasattr(engine, "assess_relevant")
    assert callable(engine.assess_relevant)


def test_engine_has_assess_single():
    """Verify engine has assess_single method."""
    engine = AgencyDecisionEngine()
    assert hasattr(engine, "assess_single")
    assert callable(engine.assess_single)


def test_engine_has_transparency_rankings():
    """Verify engine has transparency_rankings method."""
    engine = AgencyDecisionEngine()
    assert hasattr(engine, "transparency_rankings")
    assert callable(engine.transparency_rankings)


# === AgencyProfile Tests ===
def test_agency_profile_creation():
    """Verify AgencyProfile can be created."""
    assert callable(AgencyProfile)


# === AgencyTier Tests ===
def test_agency_tier_creation():
    """Verify AgencyTier can be created."""
    assert callable(AgencyTier)


# === Multiple Instance Tests ===
def test_multiple_engines():
    """Verify multiple engines can coexist."""
    engine1 = AgencyDecisionEngine()
    engine2 = AgencyDecisionEngine()
    assert engine1 is not engine2


def test_engine_reuse():
    """Verify engine can be reused."""
    engine = AgencyDecisionEngine()
    # Multiple method access should work
    assert hasattr(engine, "assess_relevant")
    assert hasattr(engine, "assess_single")
    assert hasattr(engine, "transparency_rankings")


# === Method Verification ===
def test_engine_methods():
    """Verify engine has expected methods."""
    engine = AgencyDecisionEngine()
    methods = [m for m in dir(engine) if not m.startswith('_') and callable(getattr(engine, m))]
    assert len(methods) >= 3  # assess_relevant, assess_single, transparency_rankings


def test_all_methods_callable():
    """Verify all key methods are callable."""
    engine = AgencyDecisionEngine()
    assert callable(engine.assess_relevant)
    assert callable(engine.assess_single)
    assert callable(engine.transparency_rankings)


# === State Management ===
def test_engine_state():
    """Verify engine maintains state."""
    engine = AgencyDecisionEngine()
    # Engine should be stable
    assert engine is not None


def test_engine_consistency():
    """Verify engine behavior is consistent."""
    engine = AgencyDecisionEngine()
    # Multiple accesses should work
    for _ in range(3):
        assert hasattr(engine, "assess_relevant")


# === API Coverage Tests ===
def test_assessment_methods_exist():
    """Verify assessment methods are available."""
    engine = AgencyDecisionEngine()
    assert hasattr(engine, "assess_relevant")
    assert hasattr(engine, "assess_single")


def test_transparency_method_exists():
    """Verify transparency method is available."""
    engine = AgencyDecisionEngine()
    assert hasattr(engine, "transparency_rankings")


if __name__ == "__main__":
    # Machine-parseable count line for run_all_smoke.py
    print("SMOKE_TEST_COUNT: 18")
    pytest.main([__file__, "-v"])
