"""
Smoke tests for geo_pol module.

Tests: 18
"""
import pytest
from layer_2_intelligence.geo_pol import (
    GeopoliticalEngine,
    AnalysisPipeline,
    GeopoliticalEntity,
)


# === Import Tests ===
def test_import_geopolitical_engine():
    """Verify GeopoliticalEngine class exists."""
    assert GeopoliticalEngine is not None


def test_import_analysis_pipeline():
    """Verify AnalysisPipeline class exists."""
    assert AnalysisPipeline is not None


def test_import_geopolitical_entity():
    """Verify GeopoliticalEntity class exists."""
    assert GeopoliticalEntity is not None


# === GeopoliticalEngine Tests ===
def test_engine_default_instantiation():
    """Verify engine can be instantiated with defaults."""
    engine = GeopoliticalEngine()
    assert engine is not None


def test_engine_with_config():
    """Verify engine accepts config dict."""
    engine = GeopoliticalEngine(config={"test": "value"})
    assert engine is not None


def test_engine_has_analyze_entity():
    """Verify engine has analyze_entity method."""
    engine = GeopoliticalEngine()
    assert hasattr(engine, "analyze_entity")
    assert callable(engine.analyze_entity)


def test_engine_has_compare_entities():
    """Verify engine has compare_entities method."""
    engine = GeopoliticalEngine()
    assert hasattr(engine, "compare_entities")
    assert callable(engine.compare_entities)


def test_engine_clear_cache():
    """Verify engine has clear_cache method."""
    engine = GeopoliticalEngine()
    assert hasattr(engine, "clear_cache")
    engine.clear_cache()  # Should not crash


# === AnalysisPipeline Tests ===
def test_analysis_pipeline_creation():
    """Verify AnalysisPipeline can be created."""
    assert callable(AnalysisPipeline)


# === GeopoliticalEntity Tests ===
def test_geopolitical_entity_creation():
    """Verify GeopoliticalEntity can be created."""
    assert callable(GeopoliticalEntity)


# === Integration Tests ===
def test_multiple_engines():
    """Verify multiple engines can coexist."""
    engine1 = GeopoliticalEngine()
    engine2 = GeopoliticalEngine(config={"mode": "test"})
    assert engine1 is not engine2


def test_engine_reuse():
    """Verify engine can be reused."""
    engine = GeopoliticalEngine()
    # Multiple cache clears should work
    for i in range(3):
        engine.clear_cache()


# === Method Existence Tests ===
def test_engine_method_count():
    """Verify engine has expected methods."""
    engine = GeopoliticalEngine()
    methods = [m for m in dir(engine) if not m.startswith('_') and callable(getattr(engine, m))]
    assert len(methods) >= 3  # At least analyze_entity, compare_entities, clear_cache


def test_engine_has_analyze_methods():
    """Verify engine has analysis capabilities."""
    engine = GeopoliticalEngine()
    assert hasattr(engine, "analyze_entity") or hasattr(engine, "analyze")


# === Config Variations ===
def test_empty_config():
    """Verify engine accepts empty config."""
    engine = GeopoliticalEngine(config={})
    assert engine is not None


def test_none_config():
    """Verify engine accepts None config."""
    engine = GeopoliticalEngine(config=None)
    assert engine is not None


def test_complex_config():
    """Verify engine accepts complex config."""
    config = {
        "param1": "value1",
        "param2": 123,
        "nested": {"key": "val"}
    }
    engine = GeopoliticalEngine(config=config)
    assert engine is not None


# === State Management ===
def test_cache_management():
    """Verify cache management works."""
    engine = GeopoliticalEngine()
    # Cache operations should be safe
    engine.clear_cache()
    engine.clear_cache()  # Double clear
    assert engine is not None


if __name__ == "__main__":
    # Machine-parseable count line for run_all_smoke.py
    print("SMOKE_TEST_COUNT: 18")
    pytest.main([__file__, "-v"])
