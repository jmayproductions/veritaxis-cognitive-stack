"""
Tests for Data Retention Policy Engine
"""

import pytest
from datetime import datetime, timedelta
from mayskull.governance.retention_policy import (
    DataRetentionEngine,
    RetentionPolicy,
    DataCategory,
    RetentionAction
)


class TestDataRetentionEngine:
    """Test data retention functionality"""
    
    def test_create_retention_engine(self):
        """Test creating retention engine"""
        engine = DataRetentionEngine()
        assert engine is not None
        # Should have default policies loaded
        assert len(engine.policies) > 0
    
    def test_retention_policy_object(self):
        """Test retention policy object"""
        policy = RetentionPolicy(
            policy_id="TEST_POLICY",
            name="Test Policy",
            category=DataCategory.USER_DATA,
            retention_days=365,
            action=RetentionAction.DELETE,
            legal_basis="Test basis"
        )
        
        assert policy.policy_id == "TEST_POLICY"
        assert policy.retention_days == 365
        assert policy.action == RetentionAction.DELETE
        
        # Test expiration check
        old_timestamp = datetime.utcnow() - timedelta(days=400)
        assert policy.is_expired(old_timestamp) == True
        
        recent_timestamp = datetime.utcnow() - timedelta(days=10)
        assert policy.is_expired(recent_timestamp) == False
    
    def test_add_policy(self):
        """Test adding a policy"""
        engine = DataRetentionEngine()
        
        policy = RetentionPolicy(
            policy_id="CUSTOM_POLICY",
            name="Custom Policy",
            category=DataCategory.CACHE,
            retention_days=7,
            action=RetentionAction.DELETE,
            legal_basis="Performance optimization"
        )
        
        engine.add_policy(policy)
        
        retrieved = engine.get_policy("CUSTOM_POLICY")
        assert retrieved is not None
        assert retrieved.policy_id == "CUSTOM_POLICY"
    
    def test_list_policies(self):
        """Test listing policies"""
        engine = DataRetentionEngine()
        
        all_policies = engine.list_policies()
        assert len(all_policies) > 0
        
        # Filter by category
        user_data_policies = engine.list_policies(category=DataCategory.USER_DATA)
        assert all(p.category == DataCategory.USER_DATA for p in user_data_policies)
    
    def test_check_expiration(self):
        """Test expiration checking"""
        engine = DataRetentionEngine()
        
        # Very old data should be expired
        old_timestamp = datetime.utcnow() - timedelta(days=3000)
        policy = engine.check_expiration(old_timestamp, DataCategory.USER_DATA)
        assert policy is not None
        
        # Recent data should not be expired
        recent_timestamp = datetime.utcnow() - timedelta(days=1)
        policy = engine.check_expiration(recent_timestamp, DataCategory.USER_DATA)
        assert policy is None
    
    def test_policy_to_dict(self):
        """Test policy serialization"""
        policy = RetentionPolicy(
            policy_id="TEST",
            name="Test",
            category=DataCategory.AUDIT_LOGS,
            retention_days=2555,
            action=RetentionAction.ARCHIVE,
            legal_basis="Compliance"
        )
        
        policy_dict = policy.to_dict()
        assert policy_dict["policy_id"] == "TEST"
        assert policy_dict["retention_days"] == 2555
    
    def test_default_policies_loaded(self):
        """Test that default policies are loaded"""
        engine = DataRetentionEngine()
        
        # Check for expected default policies
        assert engine.get_policy("USER_DATA_RETENTION") is not None
        assert engine.get_policy("AUDIT_LOG_RETENTION") is not None
        assert engine.get_policy("CACHE_RETENTION") is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
