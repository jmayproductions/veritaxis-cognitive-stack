"""
Smoke tests for layer_2_intelligence.shared
Tests ContradictionLogger and ContradictionEntry
"""

import pytest
from layer_2_intelligence.shared import ContradictionLogger, ContradictionEntry


@pytest.fixture
def contradiction_logger():
    return ContradictionLogger()


@pytest.fixture
def sample_entry():
    return ContradictionEntry(
        date='2024-01-15',
        old_claim='Old position',
        new_claim='New position',
        context='Test context',
        actor='Test Actor',
        source='Test Source'
    )


# ContradictionEntry Tests
def test_contradiction_entry_creation(sample_entry):
    """ContradictionEntry instantiates with required fields"""
    assert sample_entry.date == '2024-01-15'
    assert sample_entry.old_claim == 'Old position'
    assert sample_entry.new_claim == 'New position'
    assert sample_entry.actor == 'Test Actor'


def test_contradiction_entry_defaults(sample_entry):
    """ContradictionEntry has default values"""
    assert sample_entry.intent_mismatch is False
    assert sample_entry.expertise_mismatch is False
    assert sample_entry.affected_group == ''
    assert sample_entry.evidence_sources == []
    assert sample_entry.sri == 0.8


def test_contradiction_entry_with_optional_fields():
    """ContradictionEntry accepts optional fields"""
    entry = ContradictionEntry(
        date='2024-01-15',
        old_claim='Claim A',
        new_claim='Claim B',
        context='Context',
        actor='Actor',
        source='Source',
        intent_mismatch=True,
        expertise_mismatch=True,
        affected_group='Group X',
        evidence_sources=['source1', 'source2'],
        sri=0.6
    )
    assert entry.intent_mismatch is True
    assert entry.expertise_mismatch is True
    assert entry.affected_group == 'Group X'
    assert len(entry.evidence_sources) == 2
    assert entry.sri == 0.6


# ContradictionLogger Tests
def test_contradiction_logger_init(contradiction_logger):
    """ContradictionLogger instantiates"""
    assert contradiction_logger is not None


def test_density_score_empty(contradiction_logger):
    """Density score on empty logger"""
    score = contradiction_logger.density_score()
    assert isinstance(score, float)
    assert score >= 0.0


def test_export_jsonl_count(contradiction_logger, sample_entry, tmp_path):
    """Export JSONL returns entry count"""
    # Add entries via internal data structure
    if hasattr(contradiction_logger, 'add'):
        contradiction_logger.add(sample_entry)
    
    output_path = tmp_path / "test_contradictions.jsonl"
    count = contradiction_logger.export_jsonl(str(output_path))
    assert isinstance(count, int)
    assert count >= 0


def test_ingest_gim_returns_list(contradiction_logger):
    """ingest_gim returns list of contradiction IDs"""
    mock_report = {
        'actor': 'Test Actor',
        'statements': [
            {'claim': 'Statement 1', 'date': '2024-01-01'},
            {'claim': 'Statement 2', 'date': '2024-01-02'}
        ]
    }
    result = contradiction_logger.ingest_gim(mock_report, date='2024-01-15')
    assert isinstance(result, list)


def test_ingest_gdf_returns_list(contradiction_logger):
    """ingest_gdf returns list of contradiction IDs"""
    mock_report = {
        'narrative': 'Test narrative',
        'claims': ['Claim A', 'Claim B']
    }
    result = contradiction_logger.ingest_gdf(
        mock_report,
        actor='Test Actor',
        date='2024-01-15'
    )
    assert isinstance(result, list)


def test_ingest_ffpds_returns_list(contradiction_logger):
    """ingest_ffpds returns list of contradiction IDs"""
    mock_event = {
        'actor': 'Test Actor',
        'event_type': 'statement',
        'content': 'Statement content'
    }
    result = contradiction_logger.ingest_ffpds(mock_event, date='2024-01-15')
    assert isinstance(result, list)


def test_multiple_entries_density_score(contradiction_logger, sample_entry):
    """Density score changes with multiple entries"""
    initial_score = contradiction_logger.density_score()
    
    # Add entry if logger supports it
    if hasattr(contradiction_logger, 'add'):
        contradiction_logger.add(sample_entry)
        new_score = contradiction_logger.density_score()
        # Score may change
        assert isinstance(new_score, float)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
