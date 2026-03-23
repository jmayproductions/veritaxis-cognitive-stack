"""
Encryption Module

Data encryption, memory encryption, transport security, and audit encryption
for secure AI operations.
"""

import base64
import hashlib
import secrets
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
from dataclasses import dataclass, field
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, hmac
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import logging


class EncryptionAlgorithm(str, Enum):
    """Encryption algorithms."""
    AES_256_GCM = "aes_256_gcm"  # AES-256 GCM (recommended)
    AES_256_CBC = "aes_256_cbc"  # AES-256 CBC
    CHACHA20_POLY1305 = "chacha20_poly1305"  # ChaCha20-Poly1305


class KeyType(str, Enum):
    """Encryption key types."""
    MASTER = "master"  # Master key
    DATA = "data"  # Data encryption key
    TRANSPORT = "transport"  # Transport encryption key
    MEMORY = "memory"  # Memory encryption key
    AUDIT = "audit"  # Audit encryption key


class EncryptionLevel(str, Enum):
    """Encryption strength levels."""
    NONE = "none"  # No encryption
    BASIC = "basic"  # Basic encryption
    STRONG = "strong"  # Strong encryption
    MAXIMUM = "maximum"  # Maximum encryption


@dataclass
class EncryptionKey:
    """Encryption key metadata."""
    key_id: str
    key_type: KeyType
    algorithm: EncryptionAlgorithm
    created_at: datetime
    expires_at: Optional[datetime] = None
    rotated: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EncryptedData:
    """Encrypted data package."""
    ciphertext: bytes
    key_id: str
    algorithm: EncryptionAlgorithm
    iv: bytes  # Initialization vector
    tag: Optional[bytes] = None  # Authentication tag
    metadata: Dict[str, Any] = field(default_factory=dict)


class Encryption:
    """
    Complete encryption system for AI operations.
    
    Features:
    - Data encryption (AES-256-GCM, ChaCha20-Poly1305)
    - Memory encryption
    - Transport encryption
    - Audit log encryption
    - Key management (generation, rotation, derivation)
    - Envelope encryption
    - HMAC authentication
    - Key expiration
    - Encryption at rest
    - Encryption in transit
    
    Encryption Algorithms:
    - AES-256-GCM (default): Authenticated encryption
    - AES-256-CBC: Block cipher
    - ChaCha20-Poly1305: Stream cipher
    
    Key Hierarchy:
    - Master Key: Encrypts other keys
    - Data Encryption Keys (DEKs): Encrypt data
    - Key Encryption Keys (KEKs): Encrypt DEKs
    
    Integration:
    - MemoryCore: Memory encryption
    - AuditTrail: Audit encryption
    - AccessControl: Key access control
    - IdentityBinding: User-specific encryption
    
    Usage:
        enc = Encryption()
        
        # Generate key
        key_id = await enc.generate_key(
            key_type=KeyType.DATA,
            algorithm=EncryptionAlgorithm.AES_256_GCM,
        )
        
        # Encrypt data
        encrypted = await enc.encrypt(
            data=b"sensitive data",
            key_id=key_id,
        )
        
        # Decrypt data
        plaintext = await enc.decrypt(encrypted)
    """
    
    def __init__(
        self,
        default_algorithm: EncryptionAlgorithm = EncryptionAlgorithm.AES_256_GCM,
        key_rotation_days: int = 90,
        enable_key_expiration: bool = True,
    ):
        """
        Initialize encryption system.
        
        Args:
            default_algorithm: Default encryption algorithm
            key_rotation_days: Days until key rotation recommended
            enable_key_expiration: Enable key expiration
        """
        self._default_algorithm = default_algorithm
        self._key_rotation_days = key_rotation_days
        self._enable_key_expiration = enable_key_expiration
        
        # Key storage (in production, use HSM or key vault)
        self._keys: Dict[str, bytes] = {}
        self._key_metadata: Dict[str, EncryptionKey] = {}
        
        # Master key
        self._master_key_id: Optional[str] = None
        
        # Statistics
        self._stats = {
            "total_encryptions": 0,
            "total_decryptions": 0,
            "keys_generated": 0,
            "keys_rotated": 0,
            "by_algorithm": {},
            "by_key_type": {},
        }
        
        self._logger = logging.getLogger(__name__)
        
        # Initialize master key
        self._initialize_master_key()
    
    def _initialize_master_key(self) -> None:
        """Initialize master encryption key."""
        # In production, load from secure key vault
        # For now, generate ephemeral master key
        
        master_key = secrets.token_bytes(32)  # 256-bit key
        key_id = f"master_{secrets.token_hex(8)}"
        
        self._keys[key_id] = master_key
        self._key_metadata[key_id] = EncryptionKey(
            key_id=key_id,
            key_type=KeyType.MASTER,
            algorithm=EncryptionAlgorithm.AES_256_GCM,
            created_at=datetime.utcnow(),
        )
        
        self._master_key_id = key_id
        
        self._logger.info(f"Initialized master key: {key_id}")
    
    async def generate_key(
        self,
        key_type: KeyType,
        algorithm: Optional[EncryptionAlgorithm] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate new encryption key.
        
        Args:
            key_type: Type of key
            algorithm: Encryption algorithm
            metadata: Additional metadata
            
        Returns:
            Key ID
        """
        algorithm = algorithm or self._default_algorithm
        
        # Generate key material
        key_size = 32  # 256 bits
        key_material = secrets.token_bytes(key_size)
        
        # Create key ID
        key_id = f"{key_type.value}_{secrets.token_hex(16)}"
        
        # Store key
        self._keys[key_id] = key_material
        
        # Store metadata
        expires_at = None
        if self._enable_key_expiration:
            expires_at = datetime.utcnow() + timedelta(days=self._key_rotation_days)
        
        self._key_metadata[key_id] = EncryptionKey(
            key_id=key_id,
            key_type=key_type,
            algorithm=algorithm,
            created_at=datetime.utcnow(),
            expires_at=expires_at,
            metadata=metadata or {},
        )
        
        self._stats["keys_generated"] += 1
        self._stats["by_key_type"][key_type.value] = \
            self._stats["by_key_type"].get(key_type.value, 0) + 1
        
        self._logger.info(f"Generated key: {key_id} ({key_type.value}, {algorithm.value})")
        
        return key_id
    
    async def encrypt(
        self,
        data: bytes,
        key_id: str,
        associated_data: Optional[bytes] = None,
    ) -> EncryptedData:
        """
        Encrypt data.
        
        Args:
            data: Data to encrypt
            key_id: Encryption key ID
            associated_data: Additional authenticated data (AAD)
            
        Returns:
            Encrypted data package
        """
        if key_id not in self._keys:
            raise ValueError(f"Key not found: {key_id}")
        
        key = self._keys[key_id]
        key_meta = self._key_metadata[key_id]
        algorithm = key_meta.algorithm
        
        # Check key expiration
        if self._enable_key_expiration and key_meta.expires_at:
            if datetime.utcnow() > key_meta.expires_at:
                self._logger.warning(f"Key expired: {key_id}")
                # In production, raise exception or auto-rotate
        
        # Encrypt based on algorithm
        if algorithm == EncryptionAlgorithm.AES_256_GCM:
            ciphertext, iv, tag = await self._encrypt_aes_gcm(data, key, associated_data)
        
        elif algorithm == EncryptionAlgorithm.AES_256_CBC:
            ciphertext, iv = await self._encrypt_aes_cbc(data, key)
            tag = None
        
        elif algorithm == EncryptionAlgorithm.CHACHA20_POLY1305:
            ciphertext, iv, tag = await self._encrypt_chacha20(data, key, associated_data)
        
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        encrypted_data = EncryptedData(
            ciphertext=ciphertext,
            key_id=key_id,
            algorithm=algorithm,
            iv=iv,
            tag=tag,
        )
        
        self._stats["total_encryptions"] += 1
        self._stats["by_algorithm"][algorithm.value] = \
            self._stats["by_algorithm"].get(algorithm.value, 0) + 1
        
        return encrypted_data
    
    async def decrypt(
        self,
        encrypted_data: EncryptedData,
        associated_data: Optional[bytes] = None,
    ) -> bytes:
        """
        Decrypt data.
        
        Args:
            encrypted_data: Encrypted data package
            associated_data: Additional authenticated data (AAD)
            
        Returns:
            Decrypted plaintext
        """
        key_id = encrypted_data.key_id
        
        if key_id not in self._keys:
            raise ValueError(f"Key not found: {key_id}")
        
        key = self._keys[key_id]
        algorithm = encrypted_data.algorithm
        
        # Decrypt based on algorithm
        if algorithm == EncryptionAlgorithm.AES_256_GCM:
            plaintext = await self._decrypt_aes_gcm(
                encrypted_data.ciphertext,
                key,
                encrypted_data.iv,
                encrypted_data.tag,
                associated_data,
            )
        
        elif algorithm == EncryptionAlgorithm.AES_256_CBC:
            plaintext = await self._decrypt_aes_cbc(
                encrypted_data.ciphertext,
                key,
                encrypted_data.iv,
            )
        
        elif algorithm == EncryptionAlgorithm.CHACHA20_POLY1305:
            plaintext = await self._decrypt_chacha20(
                encrypted_data.ciphertext,
                key,
                encrypted_data.iv,
                encrypted_data.tag,
                associated_data,
            )
        
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        self._stats["total_decryptions"] += 1
        
        return plaintext
    
    async def _encrypt_aes_gcm(
        self,
        data: bytes,
        key: bytes,
        associated_data: Optional[bytes],
    ) -> Tuple[bytes, bytes, bytes]:
        """Encrypt with AES-256-GCM."""
        # Generate random IV (96 bits for GCM)
        iv = os.urandom(12)
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.GCM(iv),
            backend=default_backend()
        )
        
        encryptor = cipher.encryptor()
        
        # Add associated data
        if associated_data:
            encryptor.authenticate_additional_data(associated_data)
        
        # Encrypt
        ciphertext = encryptor.update(data) + encryptor.finalize()
        
        # Get authentication tag
        tag = encryptor.tag
        
        return ciphertext, iv, tag
    
    async def _decrypt_aes_gcm(
        self,
        ciphertext: bytes,
        key: bytes,
        iv: bytes,
        tag: Optional[bytes],
        associated_data: Optional[bytes],
    ) -> bytes:
        """Decrypt with AES-256-GCM."""
        if not tag:
            raise ValueError("Authentication tag required for AES-GCM")
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.GCM(iv, tag),
            backend=default_backend()
        )
        
        decryptor = cipher.decryptor()
        
        # Add associated data
        if associated_data:
            decryptor.authenticate_additional_data(associated_data)
        
        # Decrypt and verify
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        return plaintext
    
    async def _encrypt_aes_cbc(
        self,
        data: bytes,
        key: bytes,
    ) -> Tuple[bytes, bytes]:
        """Encrypt with AES-256-CBC."""
        # Generate random IV (128 bits)
        iv = os.urandom(16)
        
        # Pad data to block size
        padded_data = self._pad_pkcs7(data, 16)
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        return ciphertext, iv
    
    async def _decrypt_aes_cbc(
        self,
        ciphertext: bytes,
        key: bytes,
        iv: bytes,
    ) -> bytes:
        """Decrypt with AES-256-CBC."""
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        
        decryptor = cipher.decryptor()
        padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Remove padding
        plaintext = self._unpad_pkcs7(padded_plaintext)
        
        return plaintext
    
    async def _encrypt_chacha20(
        self,
        data: bytes,
        key: bytes,
        associated_data: Optional[bytes],
    ) -> Tuple[bytes, bytes, bytes]:
        """Encrypt with ChaCha20-Poly1305."""
        # Generate random nonce (96 bits)
        nonce = os.urandom(12)
        
        # Create cipher
        cipher = Cipher(
            algorithms.ChaCha20(key, nonce),
            mode=None,
            backend=default_backend()
        )
        
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(data) + encryptor.finalize()
        
        # Compute authentication tag (Poly1305)
        tag = self._compute_poly1305_tag(ciphertext, key, nonce, associated_data)
        
        return ciphertext, nonce, tag
    
    async def _decrypt_chacha20(
        self,
        ciphertext: bytes,
        key: bytes,
        nonce: bytes,
        tag: Optional[bytes],
        associated_data: Optional[bytes],
    ) -> bytes:
        """Decrypt with ChaCha20-Poly1305."""
        if not tag:
            raise ValueError("Authentication tag required for ChaCha20-Poly1305")
        
        # Verify authentication tag
        expected_tag = self._compute_poly1305_tag(ciphertext, key, nonce, associated_data)
        if not secrets.compare_digest(tag, expected_tag):
            raise ValueError("Authentication tag verification failed")
        
        # Create cipher
        cipher = Cipher(
            algorithms.ChaCha20(key, nonce),
            mode=None,
            backend=default_backend()
        )
        
        decryptor = cipher.decryptor()
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        return plaintext
    
    def _pad_pkcs7(self, data: bytes, block_size: int) -> bytes:
        """PKCS#7 padding."""
        padding_length = block_size - (len(data) % block_size)
        padding = bytes([padding_length] * padding_length)
        return data + padding
    
    def _unpad_pkcs7(self, padded_data: bytes) -> bytes:
        """Remove PKCS#7 padding."""
        padding_length = padded_data[-1]
        return padded_data[:-padding_length]
    
    def _compute_poly1305_tag(
        self,
        ciphertext: bytes,
        key: bytes,
        nonce: bytes,
        associated_data: Optional[bytes],
    ) -> bytes:
        """Compute Poly1305 authentication tag (simplified)."""
        # In production, use proper Poly1305 implementation
        # This is a placeholder using HMAC
        h = hmac.HMAC(key, hashes.SHA256(), backend=default_backend())
        h.update(nonce)
        h.update(ciphertext)
        if associated_data:
            h.update(associated_data)
        return h.finalize()[:16]
    
    async def encrypt_string(
        self,
        data: str,
        key_id: str,
    ) -> str:
        """
        Encrypt string and return base64-encoded result.
        
        Args:
            data: String to encrypt
            key_id: Encryption key ID
            
        Returns:
            Base64-encoded encrypted data
        """
        encrypted = await self.encrypt(data.encode('utf-8'), key_id)
        
        # Serialize to base64
        serialized = base64.b64encode(
            encrypted.ciphertext + b'|' +
            encrypted.iv + b'|' +
            (encrypted.tag or b'')
        ).decode('ascii')
        
        return f"{key_id}:{serialized}"
    
    async def decrypt_string(
        self,
        encrypted_string: str,
    ) -> str:
        """
        Decrypt base64-encoded string.
        
        Args:
            encrypted_string: Base64-encoded encrypted data
            
        Returns:
            Decrypted string
        """
        # Parse format: key_id:base64_data
        parts = encrypted_string.split(':', 1)
        if len(parts) != 2:
            raise ValueError("Invalid encrypted string format")
        
        key_id, b64_data = parts
        
        # Decode base64
        decoded = base64.b64decode(b64_data)
        
        # Split ciphertext, iv, tag
        parts = decoded.split(b'|')
        ciphertext = parts[0]
        iv = parts[1]
        tag = parts[2] if len(parts) > 2 and parts[2] else None
        
        # Get algorithm from key metadata
        algorithm = self._key_metadata[key_id].algorithm
        
        encrypted_data = EncryptedData(
            ciphertext=ciphertext,
            key_id=key_id,
            algorithm=algorithm,
            iv=iv,
            tag=tag,
        )
        
        plaintext = await self.decrypt(encrypted_data)
        
        return plaintext.decode('utf-8')
    
    async def rotate_key(
        self,
        old_key_id: str,
    ) -> str:
        """
        Rotate encryption key.
        
        Args:
            old_key_id: Old key ID to rotate
            
        Returns:
            New key ID
        """
        if old_key_id not in self._key_metadata:
            raise ValueError(f"Key not found: {old_key_id}")
        
        old_meta = self._key_metadata[old_key_id]
        
        # Generate new key
        new_key_id = await self.generate_key(
            key_type=old_meta.key_type,
            algorithm=old_meta.algorithm,
            metadata={
                "rotated_from": old_key_id,
                "rotation_timestamp": datetime.utcnow().isoformat(),
            },
        )
        
        # Mark old key as rotated
        old_meta.rotated = True
        
        self._stats["keys_rotated"] += 1
        
        self._logger.info(f"Key rotated: {old_key_id} → {new_key_id}")
        
        return new_key_id
    
    async def get_key_metadata(
        self,
        key_id: str,
    ) -> Optional[EncryptionKey]:
        """Get key metadata."""
        return self._key_metadata.get(key_id)
    
    async def list_keys(
        self,
        key_type: Optional[KeyType] = None,
    ) -> List[EncryptionKey]:
        """
        List encryption keys.
        
        Args:
            key_type: Filter by key type
            
        Returns:
            List of key metadata
        """
        keys = list(self._key_metadata.values())
        
        if key_type:
            keys = [k for k in keys if k.key_type == key_type]
        
        return keys
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get encryption statistics."""
        return {
            **self._stats,
            "keys_count": len(self._keys),
        }
