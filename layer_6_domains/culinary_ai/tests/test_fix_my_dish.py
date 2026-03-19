"""
Unit tests for Fix My Dish Engine
Tests diagnosis logic, fix recommendations, and validation.
"""

import pytest
from engines.fix_my_dish import FixMyDishEngine
from core.schemas.canon import CuisineAnchor
from core.schemas.errors import ValidationError


class TestFixMyDishEngine:
    """Test suite for Fix My Dish functionality"""
    
    @pytest.fixture
    def engine(self):
        """Create engine instance for tests"""
        return FixMyDishEngine()
    
    def test_diagnose_flat_dish(self, engine):
        """Test diagnosis of flat/boring dishes"""
        result = engine.diagnose_and_fix(
            symptoms=['flat'],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        assert result is not None
        assert result.diagnosis.failure_type == 'too_flat'
        assert result.primary_fix.action_type == 'add'
        assert result.primary_fix.target in ['acid', 'bitter']
        assert result.explanation is not None
    
    def test_diagnose_muddy_dish(self, engine):
        """Test diagnosis of muddy/confused flavors"""
        result = engine.diagnose_and_fix(
            symptoms=['muddy'],
            cuisine_anchor=CuisineAnchor.THAI
        )
        
        assert result is not None
        # Muddy can be classified as various failure types
        assert result.diagnosis.failure_type in ['muddy', 'unbalanced', 'one_note']
        assert result.primary_fix is not None
    
    def test_diagnose_multiple_symptoms(self, engine):
        """Test diagnosis with multiple symptoms"""
        result = engine.diagnose_and_fix(
            symptoms=['flat', 'boring'],
            cuisine_anchor=CuisineAnchor.FRENCH
        )
        
        assert result is not None
        assert result.primary_fix is not None
        # Should have secondary fix or forbidden actions
        assert result.secondary_fix is not None or len(result.forbidden_actions) > 0
    
    def test_cuisine_specific_fixes(self, engine):
        """Test that fixes respect cuisine canon"""
        italian_result = engine.diagnose_and_fix(
            symptoms=['flat'],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        thai_result = engine.diagnose_and_fix(
            symptoms=['flat'],
            cuisine_anchor=CuisineAnchor.THAI
        )
        
        # Both should fix flatness but may use different approaches
        assert italian_result.primary_fix.target in ['acid', 'bitter']
        assert thai_result.primary_fix.target in ['acid', 'bitter']
        # Should have canon rationale
        assert italian_result.canon_rationale is not None
    
    def test_invalid_symptoms(self, engine):
        """Test validation of invalid symptoms"""
        with pytest.raises(ValidationError) as exc_info:
            engine.diagnose_and_fix(
                symptoms=['not_a_real_symptom'],
                cuisine_anchor=CuisineAnchor.ITALIAN
            )
        
        assert 'IF-005' in str(exc_info.value)
    
    def test_texture_issues(self, engine):
        """Test diagnosis of texture problems"""
        result = engine.diagnose_and_fix(
            symptoms=['mushy'],
            cuisine_anchor=CuisineAnchor.FRENCH
        )
        
        assert result is not None
        assert 'texture' in result.diagnosis.failure_layer.lower() or \
               'technique' in result.diagnosis.failure_layer.lower()
    
    def test_urgency_levels(self, engine):
        """Test that urgent issues are flagged correctly"""
        result = engine.diagnose_and_fix(
            symptoms=['flat'],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        # Flat dishes usually need immediate fix
        assert result.primary_fix.urgency in ['immediate', 'normal']
    
    def test_dosage_precision(self, engine):
        """Test that fixes include proper dosage"""
        result = engine.diagnose_and_fix(
            symptoms=['flat'],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        # Should specify micro/small/moderate dosage
        assert result.primary_fix.dosage in ['micro', 'small', 'moderate']
    
    def test_forbidden_actions(self, engine):
        """Test that forbidden actions are listed"""
        result = engine.diagnose_and_fix(
            symptoms=['flat'],
            cuisine_anchor=CuisineAnchor.ITALIAN
        )
        
        # Should have forbidden actions to prevent overcorrection
        assert len(result.forbidden_actions) > 0
        # Common forbidden action for flat dishes
        assert any('salt' in action.lower() for action in result.forbidden_actions)
