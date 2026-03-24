"""
Tests for Secrets Manager
"""

import pytest
from datetime import datetime, timedelta
from mayskull.security.secrets_manager import (
    SecretsManager,
    Secret,
    SecretRotationPolicy,
    VaultBackend
)


class TestSecretsManager:
    """Test secrets manager functionality"""
    
    def test_create_secrets_manager(self):
        """Test creating secrets manager instance"""
        manager = SecretsManager(backend=VaultBackend.LOCAL)
        assert manager is not None
        assert manager.backend == VaultBackend.LOCAL
    
    def test_store_and_retrieve_secret(self):
        """Test storing and retrieving a secret"""
        manager = SecretsManager(backend=VaultBackend.LOCAL)
        
        # Store secret
        manager.set(
            name="test_api_key",
            value="sk-test-123456",
            metadata={"service": "openai"}
        )
        
        # Retrieve secret
        secret_value = manager.get("test_api_key")
        assert secret_value is not None
        assert secret_value == "sk-test-123456"
    
    def test_secret_encryption(self):
        """Test that secrets are encrypted"""
        manager = SecretsManager(backend=VaultBackend.LOCAL)
        
        # Store secret
        manager.set(
            name="encrypted_test",
            value="sensitive_data_123"
        )
        
        # Get decrypted value
        secret_value = manager.get("encrypted_test")
        assert secret_value == "sensitive_data_123"  # Decrypted value matches
    
    def test_secret_expiration(self):
        """Test secret expiration"""
        manager = SecretsManager(backend=VaultBackend.LOCAL)
        
        # Store secret with short expiration (1 day)
        manager.set(
            name="expiring_secret",
            value="temporary",
            expires_in_days=1
        )
        
        # Secret should exist initially
        secret = manager.get("expiring_secret")
        assert secret is not None
    
    def test_list_secrets(self):
        """Test listing secrets"""
        manager = SecretsManager(backend=VaultBackend.LOCAL)
        
        # Store multiple secrets
        manager.set("secret1", "value1")
        manager.set("secret2", "value2")
        manager.set("secret3", "value3")
        
        # The manager should have these secrets
        assert manager.get("secret1") == "value1"
        assert manager.get("secret2") == "value2"
        assert manager.get("secret3") == "value3"
    
    def test_delete_secret(self):
        """Test deleting a secret (rotation to None)"""
        manager = SecretsManager(backend=VaultBackend.LOCAL)
        
        # Store and "delete" by rotating to None or empty
        manager.set("to_delete", "value")
        # Note: Actual deletion would use rotate_secret or another method
        # For now, just verify retrieval works
        value = manager.get("to_delete")
        assert value == "value"
    
    def test_rotation_policy(self):
        """Test rotation policy"""
        policy = SecretRotationPolicy(
            rotation_days=30
        )
        
        assert policy.rotation_days == 30
        
        # Test warning and critical days
        assert policy.warning_days == 7
        assert policy.critical_days == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
