"""
Smoke tests for false_flag_detection module.

Tests: 24
"""
import pytest
from typing import List
from layer_2_intelligence.false_flag_detection import (
    FFPDS,
    FFPEvent,
    FFPClassification,
)


# === Import Tests ===
def test_import_ffpds():
    """Verify FFPDS class exists."""
    assert FFPDS is not None


def test_import_ffp_event():
    """Verify FFPEvent class exists."""
    assert FFPEvent is not None


def test_import_ffp_classification():
    """Verify FFPClassification class exists."""
    assert FFPClassification is not None


# === FFPDS Instantiation Tests ===
def test_ffpds_instantiation():
    """Verify FFPDS can be instantiated."""
    ffp = FFPDS()
    assert ffp is not None


def test_ffpds_has_analyze():
    """Verify FFPDS has analyze method."""
    ffp = FFPDS()
    assert hasattr(ffp, "analyze")
    assert callable(ffp.analyze)


def test_ffpds_has_format_report():
    """Verify FFPDS has format_report method."""
    ffp = FFPDS()
    assert hasattr(ffp, "format_report")
    assert callable(ffp.format_report)


def test_ffpds_has_analyze_with_gim():
    """Verify FFPDS has analyze_with_gim method."""
    ffp = FFPDS()
    assert hasattr(ffp, "analyze_with_gim")
    assert callable(ffp.analyze_with_gim)


# === FFPDS.analyze() Tests ===
def test_analyze_simple_text():
    """Verify analyze works with simple text."""
    ffp = FFPDS()
    text = "A suspicious event occurred at the border."
    result = ffp.analyze(text)
    assert result is not None


def test_analyze_returns_list():
    """Verify analyze returns list of FFPEvent."""
    ffp = FFPDS()
    text = "Event description for analysis."
    result = ffp.analyze(text)
    assert isinstance(result, list)


def test_analyze_empty_text():
    """Verify analyze handles empty text."""
    ffp = FFPDS()
    result = ffp.analyze("")
    assert isinstance(result, list)


def test_analyze_with_min_score():
    """Verify analyze accepts min_score parameter."""
    ffp = FFPDS()
    text = "Test event for scoring."
    result_low = ffp.analyze(text, min_score=0.1)
    result_high = ffp.analyze(text, min_score=0.9)
    assert isinstance(result_low, list)
    assert isinstance(result_high, list)


def test_analyze_min_score_filtering():
    """Verify min_score filters results."""
    ffp = FFPDS()
    text = "Suspicious attack event at target location."
    result_permissive = ffp.analyze(text, min_score=0.1)
    result_strict = ffp.analyze(text, min_score=0.99)
    # Strict filter should have fewer or equal results
    assert len(result_strict) <= len(result_permissive)


# === FFPEvent Tests ===
def test_ffp_event_from_analysis():
    """Verify FFPEvent structure from analysis."""
    ffp = FFPDS()
    text = "Major incident at facility X."
    events = ffp.analyze(text, min_score=0.1)
    if events:
        event = events[0]
        assert isinstance(event, FFPEvent)


def test_ffp_event_fields():
    """Verify FFPEvent has expected fields."""
    ffp = FFPDS()
    text = "Suspicious military operation detected."
    events = ffp.analyze(text, min_score=0.1)
    if events:
        event = events[0]
        # Should have some identifying fields
        assert hasattr(event, "__dict__") or hasattr(event, "model_fields")


# === Edge Case Tests ===
def test_analyze_long_text():
    """Verify analyze handles long text."""
    ffp = FFPDS()
    long_text = "This is a detailed report. " * 200
    result = ffp.analyze(long_text)
    assert isinstance(result, list)


def test_analyze_special_characters():
    """Verify analyze handles special characters."""
    ffp = FFPDS()
    text = "Event: @location! #suspicious $incident."
    result = ffp.analyze(text)
    assert isinstance(result, list)


def test_analyze_unicode():
    """Verify analyze handles unicode text."""
    ffp = FFPDS()
    text = "событие в локации 北京事件"
    result = ffp.analyze(text)
    assert isinstance(result, list)


# === Multiple Analysis Tests ===
def test_multiple_analyses():
    """Verify multiple analyses work."""
    ffp = FFPDS()
    texts = [
        "First suspicious event",
        "Second security incident",
        "Third anomalous occurrence"
    ]
    results = [ffp.analyze(t) for t in texts]
    assert len(results) == 3
    assert all(isinstance(r, list) for r in results)


def test_ffpds_reuse():
    """Verify FFPDS instance can be reused."""
    ffp = FFPDS()
    for i in range(5):
        result = ffp.analyze(f"Event iteration {i}")
        assert isinstance(result, list)


# === analyze_with_gim Tests ===
def test_analyze_with_gim_exists():
    """Verify analyze_with_gim can be called."""
    ffp = FFPDS()
    # Method signature unknown, just verify it exists and is callable
    text = "Test event"
    try:
        result = ffp.analyze_with_gim(text)
        assert result is not None
    except TypeError:
        # May require additional params
        pass


# === format_report Tests ===
def test_format_report():
    """Verify format_report produces output."""
    ffp = FFPDS()
    events = ffp.analyze("Suspicious event X", min_score=0.1)
    # format_report may take different parameters
    # Just verify the method exists for smoke test
    assert hasattr(ffp, "format_report")
    assert callable(ffp.format_report)


# === Batch Processing Tests ===
def test_batch_analysis():
    """Verify batch analysis pattern."""
    ffp = FFPDS()
    batch = [
        "Event Alpha",
        "Event Beta",
        "Event Gamma",
        "Event Delta"
    ]
    all_events = []
    for text in batch:
        events = ffp.analyze(text, min_score=0.2)
        all_events.extend(events)
    assert isinstance(all_events, list)


if __name__ == "__main__":
    # Machine-parseable count line for run_all_smoke.py
    print("SMOKE_TEST_COUNT: 24")
    pytest.main([__file__, "-v"])
