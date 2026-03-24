"""
Encryption utilities for LLM Framework.

Provides data encryption, key management, and secure storage.
"""

import os
import base64
import hashlib
from typing import Optional, Union
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.backends import default_backend


class EncryptionManager:
    """
    Manager for encryption and decryption operations.
    
    Example usage:
        # Initialize with a key
        manager = EncryptionManager(key="your-secret-key")
        
        # Encrypt data
        encrypted = manager.encrypt("sensitive data")
        
        # Decrypt data
        decrypted = manager.decrypt(encrypted)
    """
    
    def __init__(self, key: Optional[str] = None, salt: Optional[bytes] = None):
        """
        Initialize encryption manager.
        
        Args:
            key: Encryption key (will derive Fernet key from this)
            salt: Salt for key derivation (generated if not provided)
        """
        if key is None:
            key = os.getenv("ENCRYPTION_KEY")
            if key is None:
                raise ValueError("Encryption key must be provided or set in ENCRYPTION_KEY env var")
        
        self.salt = salt or os.urandom(16)
        self._fernet = self._create_fernet(key, self.salt)
    
    def _create_fernet(self, password: str, salt: bytes) -> Fernet:
        """Create Fernet instance from password and salt."""
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return Fernet(key)
    
    def encrypt(self, data: Union[str, bytes]) -> str:
        """
        Encrypt data.
        
        Args:
            data: Data to encrypt (str or bytes)
            
        Returns:
            Base64-encoded encrypted data
        """
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        encrypted = self._fernet.encrypt(data)
        return base64.b64encode(encrypted).decode('utf-8')
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt data.
        
        Args:
            encrypted_data: Base64-encoded encrypted data
            
        Returns:
            Decrypted string
        """
        encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
        decrypted = self._fernet.decrypt(encrypted_bytes)
        return decrypted.decode('utf-8')
    
    def encrypt_file(self, input_path: str, output_path: str):
        """
        Encrypt a file.
        
        Args:
            input_path: Path to file to encrypt
            output_path: Path for encrypted output
        """
        with open(input_path, 'rb') as f:
            data = f.read()
        
        encrypted = self._fernet.encrypt(data)
        
        with open(output_path, 'wb') as f:
            f.write(encrypted)
    
    def decrypt_file(self, input_path: str, output_path: str):
        """
        Decrypt a file.
        
        Args:
            input_path: Path to encrypted file
            output_path: Path for decrypted output
        """
        with open(input_path, 'rb') as f:
            encrypted = f.read()
        
        decrypted = self._fernet.decrypt(encrypted)
        
        with open(output_path, 'wb') as f:
            f.write(decrypted)
    
    @staticmethod
    def generate_key() -> str:
        """
        Generate a new random encryption key.
        
        Returns:
            Base64-encoded key suitable for encryption
        """
        return Fernet.generate_key().decode('utf-8')
    
    @staticmethod
    def hash_password(password: str, salt: Optional[bytes] = None) -> tuple[str, str]:
        """
        Hash a password using PBKDF2.
        
        Args:
            password: Password to hash
            salt: Salt (generated if not provided)
            
        Returns:
            Tuple of (hashed_password, salt) both as base64 strings
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        hashed = kdf.derive(password.encode())
        
        return (
            base64.b64encode(hashed).decode('utf-8'),
            base64.b64encode(salt).decode('utf-8')
        )
    
    @staticmethod
    def verify_password(password: str, hashed: str, salt: str) -> bool:
        """
        Verify a password against a hash.
        
        Args:
            password: Password to verify
            hashed: Base64-encoded hash
            salt: Base64-encoded salt
            
        Returns:
            True if password matches
        """
        salt_bytes = base64.b64decode(salt.encode('utf-8'))
        hashed_bytes = base64.b64decode(hashed.encode('utf-8'))
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt_bytes,
            iterations=100000,
            backend=default_backend()
        )
        
        try:
            kdf.verify(password.encode(), hashed_bytes)
            return True
        except Exception:
            return False


def encrypt(data: str, key: Optional[str] = None) -> str:
    """
    Convenience function to encrypt data.
    
    Args:
        data: Data to encrypt
        key: Encryption key (uses ENCRYPTION_KEY env var if not provided)
        
    Returns:
        Encrypted data as base64 string
    """
    manager = EncryptionManager(key=key)
    return manager.encrypt(data)


def decrypt(encrypted_data: str, key: Optional[str] = None) -> str:
    """
    Convenience function to decrypt data.
    
    Args:
        encrypted_data: Encrypted data as base64 string
        key: Encryption key (uses ENCRYPTION_KEY env var if not provided)
        
    Returns:
        Decrypted string
    """
    manager = EncryptionManager(key=key)
    return manager.decrypt(encrypted_data)
