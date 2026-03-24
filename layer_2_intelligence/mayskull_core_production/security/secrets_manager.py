"""
MaySkull Security - Secrets Manager
Enhanced secrets management with vault integration, key rotation, and encryption.
"""

import os
import json
import hashlib
import base64
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime, timedelta
from enum import Enum
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import logging

logger = logging.getLogger(__name__)


class VaultBackend(str, Enum):
    """Supported vault backends"""
    LOCAL = "local"
    HASHICORP = "hashicorp"
    AWS = "aws"
    AZURE = "azure"


class SecretRotationPolicy:
    """Policy for secret rotation"""
    def __init__(
        self,
        rotation_days: int = 90,
        warning_days: int = 7,
        critical_days: int = 1
    ):
        self.rotation_days = rotation_days
        self.warning_days = warning_days
        self.critical_days = critical_days


class Secret:
    """Represents a managed secret"""
    def __init__(
        self,
        name: str,
        value: str,
        created_at: Optional[datetime] = None,
        expires_at: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.name = name
        self._value = value
        self.created_at = created_at or datetime.utcnow()
        self.expires_at = expires_at
        self.metadata = metadata or {}
        self.accessed_count = 0
        self.last_accessed = None

    @property
    def value(self) -> str:
        """Get secret value with access tracking"""
        self.accessed_count += 1
        self.last_accessed = datetime.utcnow()
        return self._value

    @property
    def age_days(self) -> int:
        """Age of secret in days"""
        return (datetime.utcnow() - self.created_at).days

    @property
    def is_expired(self) -> bool:
        """Check if secret is expired"""
        if not self.expires_at:
            return False
        return datetime.utcnow() > self.expires_at

    def needs_rotation(self, policy: SecretRotationPolicy) -> bool:
        """Check if secret needs rotation"""
        return self.age_days >= policy.rotation_days


class SecretsManager:
    """
    Enhanced secrets manager with encryption, rotation, and vault integration.
    
    Features:
    - Encrypt secrets at rest
    - Load from environment variables
    - Load from vault (HashiCorp Vault, AWS Secrets Manager)
    - Key rotation with policies
    - Access auditing
    - Secret expiration
    """
    
    def __init__(
        self,
        backend: VaultBackend = VaultBackend.LOCAL,
        vault_type: Optional[str] = None,
        vault_config: Optional[Dict[str, Any]] = None,
        encryption_key: Optional[bytes] = None,
        rotation_policy: Optional[SecretRotationPolicy] = None
    ):
        self.backend = backend
        self.vault_type = vault_type or backend.value
        self.vault_config = vault_config or {}
        self.rotation_policy = rotation_policy or SecretRotationPolicy()
        
        # Initialize encryption
        if encryption_key:
            self.cipher = Fernet(encryption_key)
        else:
            # Generate from environment or master key
            self.cipher = self._init_cipher()
        
        # Secret storage
        self._secrets: Dict[str, Secret] = {}
        self._access_log: List[Dict[str, Any]] = []
        
        # Load secrets
        self._load_secrets()

    def _init_cipher(self) -> Fernet:
        """Initialize encryption cipher"""
        # Try to load from environment
        key = os.getenv('MAYSKULL_SECRETS_KEY')
        
        if key:
            return Fernet(key.encode())
        
        # Generate from master password
        master_password = os.getenv('MAYSKULL_MASTER_PASSWORD', 'CHANGE_ME_IN_PRODUCTION')
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'mayskull_salt',  # Should be random and stored
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
        return Fernet(key)

    def _load_secrets(self):
        """Load secrets from all configured sources"""
        # 1. Load from environment variables
        self._load_from_env()
        
        # 2. Load from vault if configured
        if self.vault_type:
            self._load_from_vault()
        
        # 3. Load from encrypted file if exists
        self._load_from_file()
        
        logger.info(f"Loaded {len(self._secrets)} secrets")

    def _load_from_env(self):
        """Load secrets from environment variables"""
        env_patterns = [
            'OPENAI_API_KEY',
            'ANTHROPIC_API_KEY',
            'GOOGLE_API_KEY',
            'AZURE_OPENAI_API_KEY',
            'POSTGRES_PASSWORD',
            'REDIS_PASSWORD',
            'JWT_SECRET',
            'API_KEY',
        ]
        
        for pattern in env_patterns:
            value = os.getenv(pattern)
            if value:
                self._secrets[pattern] = Secret(
                    name=pattern,
                    value=value,
                    metadata={'source': 'environment'}
                )
                logger.debug(f"Loaded secret from environment: {pattern}")

    def _load_from_vault(self):
        """Load secrets from vault (HashiCorp Vault, AWS Secrets Manager, etc.)"""
        if self.vault_type == 'hashicorp':
            self._load_from_hashicorp_vault()
        elif self.vault_type == 'aws':
            self._load_from_aws_secrets_manager()
        elif self.vault_type == 'azure':
            self._load_from_azure_key_vault()
        else:
            logger.warning(f"Unsupported vault type: {self.vault_type}")

    def _load_from_hashicorp_vault(self):
        """Load from HashiCorp Vault"""
        try:
            import hvac
            
            client = hvac.Client(
                url=self.vault_config.get('url', 'http://localhost:8200'),
                token=self.vault_config.get('token')
            )
            
            if client.is_authenticated():
                # Read secrets from specified path
                path = self.vault_config.get('path', 'secret/mayskull')
                response = client.secrets.kv.v2.read_secret_version(path=path)
                
                for key, value in response['data']['data'].items():
                    self._secrets[key] = Secret(
                        name=key,
                        value=value,
                        metadata={'source': 'hashicorp_vault', 'path': path}
                    )
                    logger.debug(f"Loaded secret from Vault: {key}")
            else:
                logger.error("Vault authentication failed")
        except ImportError:
            logger.warning("hvac package not installed. Install with: pip install hvac")
        except Exception as e:
            logger.error(f"Failed to load from Vault: {e}")

    def _load_from_aws_secrets_manager(self):
        """Load from AWS Secrets Manager"""
        try:
            import boto3
            
            client = boto3.client('secretsmanager', region_name=self.vault_config.get('region', 'us-east-1'))
            
            secret_name = self.vault_config.get('secret_name', 'mayskull/secrets')
            response = client.get_secret_value(SecretId=secret_name)
            
            secrets = json.loads(response['SecretString'])
            for key, value in secrets.items():
                self._secrets[key] = Secret(
                    name=key,
                    value=value,
                    metadata={'source': 'aws_secrets_manager', 'secret_name': secret_name}
                )
                logger.debug(f"Loaded secret from AWS Secrets Manager: {key}")
        except ImportError:
            logger.warning("boto3 package not installed. Install with: pip install boto3")
        except Exception as e:
            logger.error(f"Failed to load from AWS Secrets Manager: {e}")

    def _load_from_azure_key_vault(self):
        """Load from Azure Key Vault"""
        try:
            from azure.identity import DefaultAzureCredential
            from azure.keyvault.secrets import SecretClient
            
            vault_url = self.vault_config.get('vault_url')
            credential = DefaultAzureCredential()
            client = SecretClient(vault_url=vault_url, credential=credential)
            
            # List and load all secrets
            for secret_properties in client.list_properties_of_secrets():
                secret = client.get_secret(secret_properties.name)
                self._secrets[secret.name] = Secret(
                    name=secret.name,
                    value=secret.value,
                    metadata={'source': 'azure_key_vault', 'vault_url': vault_url}
                )
                logger.debug(f"Loaded secret from Azure Key Vault: {secret.name}")
        except ImportError:
            logger.warning("azure-keyvault-secrets package not installed")
        except Exception as e:
            logger.error(f"Failed to load from Azure Key Vault: {e}")

    def _load_from_file(self):
        """Load encrypted secrets from file"""
        secrets_file = Path('.secrets.enc')
        if secrets_file.exists():
            try:
                encrypted_data = secrets_file.read_bytes()
                decrypted_data = self.cipher.decrypt(encrypted_data)
                secrets_dict = json.loads(decrypted_data)
                
                for key, data in secrets_dict.items():
                    if key not in self._secrets:  # Don't override existing
                        self._secrets[key] = Secret(
                            name=key,
                            value=data['value'],
                            created_at=datetime.fromisoformat(data.get('created_at', datetime.utcnow().isoformat())),
                            metadata={'source': 'encrypted_file'}
                        )
                        logger.debug(f"Loaded secret from encrypted file: {key}")
            except Exception as e:
                logger.error(f"Failed to load from encrypted file: {e}")

    def get(self, name: str, default: Optional[str] = None) -> Optional[str]:
        """Get secret value with access logging"""
        if name in self._secrets:
            secret = self._secrets[name]
            
            # Log access
            self._access_log.append({
                'secret': name,
                'timestamp': datetime.utcnow().isoformat(),
                'action': 'access'
            })
            
            # Check expiration
            if secret.is_expired:
                logger.warning(f"Secret '{name}' is expired")
                return default
            
            return secret.value
        
        return default

    def set(
        self,
        name: str,
        value: str,
        expires_in_days: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Set/update a secret"""
        expires_at = None
        if expires_in_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_in_days)
        
        self._secrets[name] = Secret(
            name=name,
            value=value,
            expires_at=expires_at,
            metadata=metadata or {}
        )
        
        # Log change
        self._access_log.append({
            'secret': name,
            'timestamp': datetime.utcnow().isoformat(),
            'action': 'set'
        })
        
        logger.info(f"Secret '{name}' updated")

    def rotate_secret(self, name: str, new_value: str):
        """Rotate a secret (keep old value for grace period)"""
        if name not in self._secrets:
            raise KeyError(f"Secret '{name}' not found")
        
        old_secret = self._secrets[name]
        
        # Store old value in metadata for rollback
        self.set(
            name=name,
            value=new_value,
            metadata={
                **old_secret.metadata,
                'previous_value': old_secret._value,
                'rotated_at': datetime.utcnow().isoformat()
            }
        )
        
        # Log rotation
        self._access_log.append({
            'secret': name,
            'timestamp': datetime.utcnow().isoformat(),
            'action': 'rotate'
        })
        
        logger.info(f"Secret '{name}' rotated")

    def check_rotation_needed(self) -> List[str]:
        """Check which secrets need rotation"""
        needs_rotation = []
        
        for name, secret in self._secrets.items():
            if secret.needs_rotation(self.rotation_policy):
                needs_rotation.append(name)
                logger.warning(f"Secret '{name}' needs rotation (age: {secret.age_days} days)")
        
        return needs_rotation

    def save_to_file(self, filepath: Optional[Path] = None):
        """Save secrets to encrypted file"""
        filepath = filepath or Path('.secrets.enc')
        
        # Prepare data
        secrets_dict = {}
        for name, secret in self._secrets.items():
            secrets_dict[name] = {
                'value': secret._value,
                'created_at': secret.created_at.isoformat(),
                'metadata': secret.metadata
            }
        
        # Encrypt and save
        json_data = json.dumps(secrets_dict).encode()
        encrypted_data = self.cipher.encrypt(json_data)
        filepath.write_bytes(encrypted_data)
        
        logger.info(f"Secrets saved to {filepath}")

    def get_audit_log(self) -> List[Dict[str, Any]]:
        """Get access audit log"""
        return self._access_log.copy()

    def export_for_vault(self, output_file: str = 'secrets_export.json'):
        """Export secrets for vault import"""
        export_data = {}
        for name, secret in self._secrets.items():
            export_data[name] = secret._value
        
        with open(output_file, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        logger.info(f"Secrets exported to {output_file}")

    def validate_secrets(self) -> Dict[str, Any]:
        """Validate all secrets"""
        report = {
            'total': len(self._secrets),
            'expired': 0,
            'needs_rotation': 0,
            'healthy': 0,
            'details': []
        }
        
        for name, secret in self._secrets.items():
            status = 'healthy'
            if secret.is_expired:
                status = 'expired'
                report['expired'] += 1
            elif secret.needs_rotation(self.rotation_policy):
                status = 'needs_rotation'
                report['needs_rotation'] += 1
            else:
                report['healthy'] += 1
            
            report['details'].append({
                'name': name,
                'age_days': secret.age_days,
                'status': status,
                'accessed_count': secret.accessed_count
            })
        
        return report


# Global instance
_manager: Optional[SecretsManager] = None


def get_secrets_manager() -> SecretsManager:
    """Get or create global secrets manager"""
    global _manager
    if _manager is None:
        # Check for vault configuration
        vault_type = os.getenv('MAYSKULL_VAULT_TYPE')
        vault_config = {}
        
        if vault_type:
            vault_config = {
                'url': os.getenv('VAULT_URL'),
                'token': os.getenv('VAULT_TOKEN'),
                'path': os.getenv('VAULT_PATH', 'secret/mayskull'),
                'region': os.getenv('AWS_REGION', 'us-east-1'),
                'secret_name': os.getenv('AWS_SECRET_NAME', 'mayskull/secrets'),
                'vault_url': os.getenv('AZURE_VAULT_URL')
            }
        
        _manager = SecretsManager(vault_type=vault_type, vault_config=vault_config)
    
    return _manager


def get_secret(name: str, default: Optional[str] = None) -> Optional[str]:
    """Convenience function to get a secret"""
    return get_secrets_manager().get(name, default)
