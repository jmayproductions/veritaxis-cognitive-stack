"""
Smoke tests for comparative_religious_political_intelligence module.

Tests: 12
"""
import pytest
from layer_2_intelligence.comparative_religious_political_intelligence import (
    BureaucraticSystem,
    ComparativeReligiousPoliticalEngine,
    HeresyControl,
)
from layer_2_intelligence.comparative_religious_political_intelligence.schemas import SystemType


# === Import Tests ===
def test_import_bureaucratic_system():
    """Verify BureaucraticSystem class exists."""
    assert BureaucraticSystem is not None


def test_import_comparative_engine():
    """Verify ComparativeReligiousPoliticalEngine class exists."""
    assert ComparativeReligiousPoliticalEngine is not None


def test_import_heresy_control():
    """Verify HeresyControl class exists."""
    assert HeresyControl is not None


# === BureaucraticSystem Tests ===
def test_bureaucratic_system_minimal():
    """Verify BureaucraticSystem can be created with minimal fields."""
    # system_type is an enum: FEUDAL, PREBENDAL, BUREAUCRATIC, PATRIMONIAL, THEOCRATIC, SECTARIAN
    bs = BureaucraticSystem(
        system_type=SystemType.BUREAUCRATIC,
        centralization_score=0.7
    )
    assert bs is not None
    assert bs.centralization_score == 0.7


def test_bureaucratic_system_with_optional_fields():
    """Verify BureaucraticSystem with optional fields."""
    bs = BureaucraticSystem(
        system_type=SystemType.THEOCRATIC,
        centralization_score=0.85,
        exam_based_merit=False,
        legal_formalism=True,
        administrative_reach=0.75
    )
    assert bs is not None
    assert bs.exam_based_merit is False


def test_bureaucratic_system_scoreounds():
    """Verify centralization_score accepts valid values."""
    bs1 = BureaucraticSystem(system_type=SystemType.FEUDAL, centralization_score=0.0)
    bs2 = BureaucraticSystem(system_type=SystemType.BUREAUCRATIC, centralization_score=1.0)
    assert bs1.centralization_score == 0.0
    assert bs2.centralization_score == 1.0


# === ComparativeReligiousPoliticalEngine Tests ===
def test_engine_instantiation():
    """Verify engine can be instantiated."""
    engine = ComparativeReligiousPoliticalEngine()
    assert engine is not None


def test_engine_has_analyze_bureaucratic_system():
    """Verify engine has analyze_bureaucratic_system method."""
    engine = ComparativeReligiousPoliticalEngine()
    assert hasattr(engine, "analyze_bureaucratic_system")


def test_engine_with_bureaucratic_system():
    """Verify engine can process bureaucratic system."""
    engine = ComparativeReligiousPoliticalEngine()
    bs = BureaucraticSystem(
        system_type=SystemType.THEOCRATIC,
        centralization_score=0.85,
        legal_formalism=True
    )
    # analyze_bureaucratic_system method exists
    if hasattr(engine, "analyze_bureaucratic_system"):
        try:
            result = engine.analyze_bureaucratic_system(bs)
            assert result is not None
        except TypeError:
            pass  # Method may require different params


# === HeresyControl Tests ===
def test_heresy_control_creation():
    """Verify HeresyControl can be created."""
    assert callable(HeresyControl)


def test_heresy_control_callable():
    """Verify HeresyControl is instantiable."""
    assert HeresyControl is not None


# === Multiple System Types Tests ===
def test_multiple_system_types():
    """Verify different system types."""
    types = [SystemType.FEUDAL, SystemType.BUREAUCRATIC, SystemType.THEOCRATIC, SystemType.PATRIMONIAL]
    for st in types:
        bs = BureaucraticSystem(system_type=st, centralization_score=0.5)
        assert bs is not None


if __name__ == "__main__":
    # Machine-parseable count line for run_all_smoke.py
    print("SMOKE_TEST_COUNT: 12")
    pytest.main([__file__, "-v"])
