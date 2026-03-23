"""
Smoke tests for layer_2_intelligence.smim
Tests SMIM (Social Mobility / Impact Morality), SMIMProfile, SMIMAxes
"""

import pytest
from layer_2_intelligence.smim import SMIM, SMIMProfile, SMIMAxes


@pytest.fixture
def smim_engine():
    return SMIM()


@pytest.fixture
def sample_axes():
    return SMIMAxes(
        origin_score=6.0,
        mobility_impact=7.0,
        philanthropic_impact=5.0,
        harmful_wealth_use=4.0,
        transparency_score=8.0
    )


# SMIMAxes Tests
def test_smim_axes_creation():
    """SMIMAxes instantiates with defaults"""
    axes = SMIMAxes()
    assert axes.origin_score == 5.0
    assert axes.mobility_impact == 5.0
    assert axes.philanthropic_impact == 5.0
    assert axes.harmful_wealth_use == 5.0
    assert axes.transparency_score == 5.0


def test_smim_axes_with_values(sample_axes):
    """SMIMAxes accepts custom values"""
    assert sample_axes.origin_score == 6.0
    assert sample_axes.mobility_impact == 7.0
    assert sample_axes.philanthropic_impact == 5.0
    assert sample_axes.harmful_wealth_use == 4.0
    assert sample_axes.transparency_score == 8.0


# SMIMProfile Tests
def test_smim_profile_creation():
    """SMIMProfile instantiates with required fields"""
    profile = SMIMProfile(actor_name='Test Actor')
    assert profile.actor_name == 'Test Actor'
    assert profile.actor_type == 'individual'


def test_smim_profile_defaults():
    """SMIMProfile has expected default values"""
    profile = SMIMProfile(actor_name='Test')
    assert profile.raw_score == 0.0
    assert profile.final_score == 0.0
    assert profile.wea_score == 0.0
    assert profile.sjf_factor == 0.0
    assert profile.tier == ''
    assert profile.esa_modifiers == []
    assert profile.wfi_score is None
    assert profile.cchi_score is None
    assert profile.obfuscation_count == 0


def test_smim_profile_with_axes(sample_axes):
    """SMIMProfile can be created with custom axes"""
    profile = SMIMProfile(
        actor_name='Test Actor',
        axes=sample_axes,
        raw_score=50.0,
        final_score=45.0
    )
    assert profile.axes == sample_axes
    assert profile.raw_score == 50.0
    assert profile.final_score == 45.0


# SMIM Engine Tests
def test_smim_engine_init(smim_engine):
    """SMIM engine instantiates"""
    assert smim_engine is not None


def test_evaluate_basic(smim_engine):
    """SMIM.evaluate() returns SMIMProfile"""
    profile = smim_engine.evaluate(
        actor_name='Test Actor',
        actor_type='individual'
    )
    assert isinstance(profile, SMIMProfile)
    assert profile.actor_name == 'Test Actor'
    assert profile.actor_type == 'individual'


def test_evaluate_with_axes(smim_engine, sample_axes):
    """SMIM.evaluate() accepts custom axes"""
    profile = smim_engine.evaluate(
        actor_name='Test Actor',
        axes=sample_axes
    )
    assert isinstance(profile, SMIMProfile)
    assert profile.axes == sample_axes


def test_evaluate_with_scores(smim_engine):
    """SMIM.evaluate() accepts WFI and CCHI scores"""
    profile = smim_engine.evaluate(
        actor_name='Test Actor',
        wfi_score=0.7,
        cchi_score=0.85
    )
    assert isinstance(profile, SMIMProfile)
    assert profile.wfi_score == 0.7
    assert profile.cchi_score == 0.85


def test_evaluate_with_obfuscation(smim_engine):
    """SMIM.evaluate() handles obfuscation count"""
    profile = smim_engine.evaluate(
        actor_name='Test Actor',
        obfuscation_count=3
    )
    assert isinstance(profile, SMIMProfile)
    assert profile.obfuscation_count == 3


def test_evaluate_with_sjf_context(smim_engine):
    """SMIM.evaluate() accepts SJF context"""
    profile = smim_engine.evaluate(
        actor_name='Test Actor',
        sjf_context='regional'
    )
    assert isinstance(profile, SMIMProfile)
    # SJF factor should be calculated based on context


def test_format_report(smim_engine):
    """SMIM.format_report() returns string report"""
    profile = SMIMProfile(
        actor_name='Test Actor',
        raw_score=50.0,
        final_score=45.0,
        tier='Mid-Tier'
    )
    report = smim_engine.format_report(profile)
    assert isinstance(report, str)
    assert 'Test Actor' in report


def test_from_text(smim_engine):
    """SMIM.from_text() parses text and returns profile"""
    sample_text = "Test Actor is a business leader with significant wealth."
    profile = smim_engine.from_text(
        text=sample_text,
        actor_name='Test Actor'
    )
    assert isinstance(profile, SMIMProfile)
    assert profile.actor_name == 'Test Actor'


def test_from_text_with_kwargs(smim_engine):
    """SMIM.from_text() accepts additional kwargs"""
    sample_text = "Corporate executive analysis."
    profile = smim_engine.from_text(
        text=sample_text,
        actor_name='Corporate Exec',
        actor_type='executive',
        wfi_score=0.6
    )
    assert isinstance(profile, SMIMProfile)
    assert profile.actor_type == 'executive'
    assert profile.wfi_score == 0.6


def test_full_evaluation_pipeline(smim_engine, sample_axes):
    """Full SMIM evaluation pipeline"""
    # Evaluate
    profile = smim_engine.evaluate(
        actor_name='Full Test Actor',
        actor_type='billionaire',
        axes=sample_axes,
        wfi_score=0.75,
        cchi_score=0.82,
        obfuscation_count=2,
        sjf_context='global'
    )
    
    # Format report
    report = smim_engine.format_report(profile)
    
    assert isinstance(profile, SMIMProfile)
    assert isinstance(report, str)
    assert profile.actor_name == 'Full Test Actor'
    assert 'billionaire' in report.lower() or 'Full Test Actor' in report


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
