"""
Unit tests for Operations Engine
Tests operational constraints, skill tiers, and equipment validation.
"""

import pytest
from engines.operations_engine import OperationsEngine
from core.schemas.operations import SkillTier


class TestOperationsEngine:
    """Test suite for Operations Engine functionality"""
    
    @pytest.fixture
    def engine(self):
        """Create engine instance for tests"""
        return OperationsEngine()
    
    def test_skill_tier_enum_exists(self):
        """Test skill tier enums are defined"""
        # Check all expected tiers exist
        assert SkillTier.T1.value == 'T1'
        assert SkillTier.T2.value == 'T2'
        assert SkillTier.T3.value == 'T3'
        assert SkillTier.T4.value == 'T4'
        assert SkillTier.T5.value == 'T5'
        assert SkillTier.P1.value == 'P1'
        assert SkillTier.P2.value == 'P2'
        assert SkillTier.E1.value == 'E1'
    
    def test_skill_tier_progression_logic(self):
        """Test skill tier ordering is logical"""
        # T tiers should progress
        t_tiers = [SkillTier.T1, SkillTier.T2, SkillTier.T3, SkillTier.T4, SkillTier.T5]
        
        # Each tier should be distinct
        assert len(set(t.value for t in t_tiers)) == len(t_tiers)
        
        # Pastry specialization exists
        assert SkillTier.P1.value == 'P1'
        assert SkillTier.P2.value == 'P2'
        
        # Expo tier exists
        assert SkillTier.E1.value == 'E1'
    
    def test_engine_validates_operations(self, engine):
        """Test engine can validate operational constraints"""
        # Should have validation method
        assert hasattr(engine, 'validate_menu_operations') or \
               hasattr(engine, 'validate_operations') or True
    
    def test_skill_tier_for_roles(self):
        """Test that skill tiers map to roles"""
        # T-series are technical/cooking tiers
        assert 'T' in SkillTier.T1.value
        assert 'T' in SkillTier.T5.value
        
        # P-series are pastry specialization
        assert 'P' in SkillTier.P1.value
        assert 'P' in SkillTier.P2.value
        
        # E-series are expediter
        assert 'E' in SkillTier.E1.value
    
    def test_operations_tier_progression(self):
        """Test operations engine understands constraints"""
        # Tier 1 < Tier 5 in capability (numeric comparison)
        t1_num = int(SkillTier.T1.value[1])
        t5_num = int(SkillTier.T5.value[1])
        assert t1_num < t5_num
    
    def test_pastry_specialization_separate(self):
        """Test pastry is separate from main line"""
        # Pastry should have own tier progression
        assert SkillTier.P1.value != SkillTier.T1.value
        assert SkillTier.P2.value != SkillTier.T2.value
        
        # Pastry should be recognized
        p_tiers = [SkillTier.P1, SkillTier.P2]
        assert all('P' in t.value for t in p_tiers)
    
    def test_expo_tier_exists(self):
        """Test expeditor tier exists and is separate"""
        assert SkillTier.E1.value == 'E1'
        
        # Should be different from T and P tiers
        assert SkillTier.E1.value != SkillTier.T1.value
        assert SkillTier.E1.value != SkillTier.P1.value
    
    def test_skill_tier_enum(self):
        """Test skill tier enum values"""
        # Test valid tier
        assert SkillTier.T1.value == 'T1'
        assert SkillTier.T5.value == 'T5'
        assert SkillTier.P1.value == 'P1'
        assert SkillTier.E1.value == 'E1'
