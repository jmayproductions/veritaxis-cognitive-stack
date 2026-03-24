"""
Security utilities for LLM Framework.

Provides secrets management, API key handling, and security best practices.
"""

import os
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from pathlib import Path
import json


class SecretsProvider(ABC):
    """Abstract base class for secrets providers."""
    
    @abstractmethod
    def get_secret(self, key: str) -> Optional[str]:
        """
        Retrieve a secret by key.
        
        Args:
            key: Secret identifier
            
        Returns:
            Secret value or None if not found
        """
        pass
    
    @abstractmethod
    def set_secret(self, key: str, value: str) -> bool:
        """
        Store a secret.
        
        Args:
            key: Secret identifier
            value: Secret value
            
        Returns:
            True if successful
        """
        pass
    
    @abstractmethod
    def delete_secret(self, key: str) -> bool:
        """
        Delete a secret.
        
        Args:
            key: Secret identifier
            
        Returns:
            True if successful
        """
        pass
    
    @abstractmethod
    def list_secrets(self) -> list:
        """
        List all secret keys (not values).
        
        Returns:
            List of secret keys
        """
        pass


class EnvironmentSecretsProvider(SecretsProvider):
    """Secrets provider using environment variables."""
    
    def get_secret(self, key: str) -> Optional[str]:
        """Get secret from environment variable."""
        return os.getenv(key)
    
    def set_secret(self, key: str, value: str) -> bool:
        """Set environment variable (for current process only)."""
        os.environ[key] = value
        return True
    
    def delete_secret(self, key: str) -> bool:
        """Delete environment variable."""
        if key in os.environ:
            del os.environ[key]
            return True
        return False
    
    def list_secrets(self) -> list:
        """List environment variables (filtered for common secret patterns)."""
        secret_patterns = ["API_KEY", "SECRET", "TOKEN", "PASSWORD", "CREDENTIALS"]
        return [
            key for key in os.environ.keys()
            if any(pattern in key.upper() for pattern in secret_patterns)
        ]


class DotEnvSecretsProvider(SecretsProvider):
    """Secrets provider using .env file."""
    
    def __init__(self, env_file: str = ".env"):
        """
        Initialize with .env file path.
        
        Args:
            env_file: Path to .env file
        """
        self.env_file = Path(env_file)
        self._secrets: Dict[str, str] = {}
        self._load_env_file()
    
    def _load_env_file(self):
        """Load secrets from .env file."""
        if self.env_file.exists():
            with open(self.env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        self._secrets[key.strip()] = value.strip().strip('"\'')
    
    def _save_env_file(self):
        """Save secrets to .env file."""
        with open(self.env_file, 'w') as f:
            for key, value in self._secrets.items():
                f.write(f'{key}="{value}"\n')
    
    def get_secret(self, key: str) -> Optional[str]:
        """Get secret from .env file."""
        return self._secrets.get(key)
    
    def set_secret(self, key: str, value: str) -> bool:
        """Set secret in .env file."""
        self._secrets[key] = value
        self._save_env_file()
        return True
    
    def delete_secret(self, key: str) -> bool:
        """Delete secret from .env file."""
        if key in self._secrets:
            del self._secrets[key]
            self._save_env_file()
            return True
        return False
    
    def list_secrets(self) -> list:
        """List all secret keys in .env file."""
        return list(self._secrets.keys())


class AWSSecretsManagerProvider(SecretsProvider):
    """Secrets provider using AWS Secrets Manager."""
    
    def __init__(self, region: str = "us-east-1"):
        """
        Initialize AWS Secrets Manager client.
        
        Args:
            region: AWS region
        """
        self.region = region
        self._client = None
    
    def _get_client(self):
        """Lazy initialization of boto3 client."""
        if self._client is None:
            try:
                import boto3
                self._client = boto3.client('secretsmanager', region_name=self.region)
            except ImportError:
                raise ImportError(
                    "boto3 is required for AWS Secrets Manager. "
                    "Install with: pip install boto3"
                )
        return self._client
    
    def get_secret(self, key: str) -> Optional[str]:
        """Get secret from AWS Secrets Manager."""
        try:
            client = self._get_client()
            response = client.get_secret_value(SecretId=key)
            return response.get('SecretString')
        except Exception as e:
            print(f"Error retrieving secret {key}: {e}")
            return None
    
    def set_secret(self, key: str, value: str) -> bool:
        """Create or update secret in AWS Secrets Manager."""
        try:
            client = self._get_client()
            try:
                # Try to update existing secret
                client.update_secret(SecretId=key, SecretString=value)
            except client.exceptions.ResourceNotFoundException:
                # Create new secret if it doesn't exist
                client.create_secret(Name=key, SecretString=value)
            return True
        except Exception as e:
            print(f"Error setting secret {key}: {e}")
            return False
    
    def delete_secret(self, key: str) -> bool:
        """Delete secret from AWS Secrets Manager."""
        try:
            client = self._get_client()
            client.delete_secret(SecretId=key, ForceDeleteWithoutRecovery=True)
            return True
        except Exception as e:
            print(f"Error deleting secret {key}: {e}")
            return False
    
    def list_secrets(self) -> list:
        """List all secrets in AWS Secrets Manager."""
        try:
            client = self._get_client()
            response = client.list_secrets()
            return [secret['Name'] for secret in response.get('SecretList', [])]
        except Exception as e:
            print(f"Error listing secrets: {e}")
            return []


class HashiCorpVaultProvider(SecretsProvider):
    """Secrets provider using HashiCorp Vault."""
    
    def __init__(self, vault_url: str, token: Optional[str] = None, mount_point: str = "secret"):
        """
        Initialize Vault client.
        
        Args:
            vault_url: Vault server URL
            token: Vault token (or set VAULT_TOKEN env var)
            mount_point: KV mount point
        """
        self.vault_url = vault_url
        self.token = token or os.getenv("VAULT_TOKEN")
        self.mount_point = mount_point
        self._client = None
    
    def _get_client(self):
        """Lazy initialization of hvac client."""
        if self._client is None:
            try:
                import hvac
                self._client = hvac.Client(url=self.vault_url, token=self.token)
            except ImportError:
                raise ImportError(
                    "hvac is required for HashiCorp Vault. "
                    "Install with: pip install hvac"
                )
        return self._client
    
    def get_secret(self, key: str) -> Optional[str]:
        """Get secret from Vault."""
        try:
            client = self._get_client()
            response = client.secrets.kv.v2.read_secret_version(
                path=key,
                mount_point=self.mount_point
            )
            return response['data']['data'].get('value')
        except Exception as e:
            print(f"Error retrieving secret {key}: {e}")
            return None
    
    def set_secret(self, key: str, value: str) -> bool:
        """Set secret in Vault."""
        try:
            client = self._get_client()
            client.secrets.kv.v2.create_or_update_secret(
                path=key,
                secret={'value': value},
                mount_point=self.mount_point
            )
            return True
        except Exception as e:
            print(f"Error setting secret {key}: {e}")
            return False
    
    def delete_secret(self, key: str) -> bool:
        """Delete secret from Vault."""
        try:
            client = self._get_client()
            client.secrets.kv.v2.delete_metadata_and_all_versions(
                path=key,
                mount_point=self.mount_point
            )
            return True
        except Exception as e:
            print(f"Error deleting secret {key}: {e}")
            return False
    
    def list_secrets(self) -> list:
        """List secrets in Vault."""
        try:
            client = self._get_client()
            response = client.secrets.kv.v2.list_secrets(
                path='',
                mount_point=self.mount_point
            )
            return response['data']['keys']
        except Exception as e:
            print(f"Error listing secrets: {e}")
            return []


class SecretsManager:
    """
    Unified secrets manager with multiple backend support.
    
    Example usage:
        # Use environment variables
        secrets = SecretsManager(provider="env")
        api_key = secrets.get("OPENAI_API_KEY")
        
        # Use AWS Secrets Manager
        secrets = SecretsManager(provider="aws", region="us-west-2")
        api_key = secrets.get("prod/openai/api_key")
        
        # Use HashiCorp Vault
        secrets = SecretsManager(
            provider="vault",
            vault_url="http://localhost:8200"
        )
        api_key = secrets.get("openai/api_key")
    """
    
    def __init__(self, provider: str = "env", **kwargs):
        """
        Initialize secrets manager.
        
        Args:
            provider: Provider type ("env", "dotenv", "aws", "vault")
            **kwargs: Provider-specific arguments
        """
        self.provider = self._create_provider(provider, **kwargs)
    
    def _create_provider(self, provider_type: str, **kwargs) -> SecretsProvider:
        """Create secrets provider instance."""
        providers = {
            "env": EnvironmentSecretsProvider,
            "dotenv": DotEnvSecretsProvider,
            "aws": AWSSecretsManagerProvider,
            "vault": HashiCorpVaultProvider,
        }
        
        provider_class = providers.get(provider_type)
        if not provider_class:
            raise ValueError(f"Unknown provider: {provider_type}")
        
        return provider_class(**kwargs)
    
    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get secret value.
        
        Args:
            key: Secret key
            default: Default value if secret not found
            
        Returns:
            Secret value or default
        """
        value = self.provider.get_secret(key)
        return value if value is not None else default
    
    def set(self, key: str, value: str) -> bool:
        """
        Set secret value.
        
        Args:
            key: Secret key
            value: Secret value
            
        Returns:
            True if successful
        """
        return self.provider.set_secret(key, value)
    
    def delete(self, key: str) -> bool:
        """
        Delete secret.
        
        Args:
            key: Secret key
            
        Returns:
            True if successful
        """
        return self.provider.delete_secret(key)
    
    def list(self) -> list:
        """
        List all secret keys.
        
        Returns:
            List of secret keys
        """
        return self.provider.list_secrets()
    
    def get_api_key(self, service: str) -> Optional[str]:
        """
        Get API key for a service using common naming conventions.
        
        Args:
            service: Service name (e.g., "openai", "anthropic")
            
        Returns:
            API key or None
        """
        # Try common naming patterns
        patterns = [
            f"{service.upper()}_API_KEY",
            f"{service.upper()}_KEY",
            f"{service}_api_key",
            f"{service}_key",
        ]
        
        for pattern in patterns:
            key = self.get(pattern)
            if key:
                return key
        
        return None


# Global default secrets manager
_default_secrets_manager: Optional[SecretsManager] = None


def get_secrets_manager() -> SecretsManager:
    """Get or create the default secrets manager."""
    global _default_secrets_manager
    
    if _default_secrets_manager is None:
        # Auto-detect best provider
        provider = os.getenv("SECRETS_PROVIDER", "env")
        _default_secrets_manager = SecretsManager(provider=provider)
    
    return _default_secrets_manager


def set_default_secrets_manager(manager: SecretsManager):
    """Set the default secrets manager."""
    global _default_secrets_manager
    _default_secrets_manager = manager


# Convenience functions
def get_secret(key: str, default: Optional[str] = None) -> Optional[str]:
    """Get secret using default secrets manager."""
    return get_secrets_manager().get(key, default)


def get_api_key(service: str) -> Optional[str]:
    """Get API key for a service."""
    return get_secrets_manager().get_api_key(service)
