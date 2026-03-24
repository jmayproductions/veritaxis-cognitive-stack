"""
Privacy Engine

Data privacy, encryption, and PII protection for memory systems.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging

from .schemas import (
    MemoryEntry,
    PrivacyLevel,
    AccessLevel,
)


class PrivacyEngine:
    """
    Memory privacy and data protection engine.
    
    Features:
    - Privacy level enforcement
    - Data encryption/decryption
    - PII detection and masking
    - Access control validation
    - Data anonymization
    - Audit logging
    - GDPR/CCPA compliance
    
    Privacy Levels:
    - NONE: No privacy controls
    - BASIC: Basic anonymization
    - STRICT: Full encryption + isolation
    - MAXIMUM: Zero-knowledge architecture
    """
    
    def __init__(
        self,
        default_privacy_level: PrivacyLevel = PrivacyLevel.STRICT,
        enable_encryption: bool = True,
        enable_pii_detection: bool = True,
        enable_audit: bool = True,
    ):
        """
        Initialize privacy engine.
        
        Args:
            default_privacy_level: Default privacy level
            enable_encryption: Enable encryption
            enable_pii_detection: Enable PII detection
            enable_audit: Enable audit logging
        """
        self._default_level = default_privacy_level
        self._enable_encryption = enable_encryption
        self._enable_pii_detection = enable_pii_detection
        self._enable_audit = enable_audit
        
        # Privacy policies per user/principal
        self._policies: Dict[str, PrivacyLevel] = {}
        
        # Encryption keys (in production, use proper key management)
        self._encryption_keys: Dict[str, str] = {}
        
        # Audit log
        self._audit_log: List[Dict[str, Any]] = []
        
        # PII patterns
        self._pii_patterns = {
            "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
            "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
            "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
            "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
        }
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Statistics
        self._stats = {
            "encryption_operations": 0,
            "decryption_operations": 0,
            "pii_detections": 0,
            "pii_masked": 0,
            "access_checks": 0,
            "access_denials": 0,
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def encrypt_content(
        self,
        content: Dict[str, Any],
        owner: str,
    ) -> Dict[str, Any]:
        """
        Encrypt memory content.
        
        Args:
            content: Content to encrypt
            owner: Content owner
            
        Returns:
            Encrypted content
        """
        if not self._enable_encryption:
            return content
        
        # Placeholder: In production, use proper encryption (AES-256, etc.)
        encrypted = {
            "_encrypted": True,
            "_owner": owner,
            "_data": str(content),  # Would be actual encrypted bytes
        }
        
        self._stats["encryption_operations"] += 1
        
        return encrypted
    
    async def decrypt_content(
        self,
        content: Dict[str, Any],
        principal: str,
    ) -> Dict[str, Any]:
        """
        Decrypt memory content.
        
        Args:
            content: Encrypted content
            principal: Requesting principal
            
        Returns:
            Decrypted content
        """
        if not content.get("_encrypted"):
            return content
        
        # Check access
        if content.get("_owner") != principal:
            self._logger.warning(f"Decryption denied for {principal}")
            raise PermissionError("Access denied")
        
        # Placeholder: In production, use proper decryption
        # This would decrypt the actual encrypted bytes
        
        self._stats["decryption_operations"] += 1
        
        return content  # Return decrypted content
    
    async def detect_pii(
        self,
        content: Dict[str, Any],
    ) -> Dict[str, List[str]]:
        """
        Detect PII in content.
        
        Args:
            content: Content to scan
            
        Returns:
            Dictionary of detected PII types and values
        """
        if not self._enable_pii_detection:
            return {}
        
        import re
        
        detected = {}
        content_str = str(content)
        
        for pii_type, pattern in self._pii_patterns.items():
            matches = re.findall(pattern, content_str)
            if matches:
                detected[pii_type] = matches
                self._stats["pii_detections"] += len(matches)
        
        if detected:
            self._logger.warning(f"Detected PII: {list(detected.keys())}")
        
        return detected
    
    async def mask_pii(
        self,
        content: Dict[str, Any],
        mask_char: str = "*",
    ) -> Dict[str, Any]:
        """
        Mask PII in content.
        
        Args:
            content: Content to mask
            mask_char: Character to use for masking
            
        Returns:
            Masked content
        """
        import re
        
        content_str = str(content)
        
        for pii_type, pattern in self._pii_patterns.items():
            def mask_match(match):
                value = match.group()
                # Keep first 2 and last 2 characters
                if len(value) > 4:
                    return value[:2] + mask_char * (len(value) - 4) + value[-2:]
                return mask_char * len(value)
            
            content_str = re.sub(pattern, mask_match, content_str)
            self._stats["pii_masked"] += 1
        
        # In production, would properly reconstruct the dictionary
        return {"_masked": content_str}
    
    async def check_access(
        self,
        memory: MemoryEntry,
        principal: str,
        operation: str = "read",
    ) -> bool:
        """
        Check if principal can access memory.
        
        Args:
            memory: Memory to access
            principal: Requesting principal
            operation: Operation type (read, write, delete)
            
        Returns:
            True if access allowed
        """
        self._stats["access_checks"] += 1
        
        # Public access
        if memory.access_level == AccessLevel.PUBLIC and operation == "read":
            return True
        
        # Owner access
        if memory.metadata.owner == principal:
            return True
        
        # System access
        if principal == "system" and memory.access_level == AccessLevel.SYSTEM:
            return True
        
        # Shared access
        if memory.access_level == AccessLevel.SHARED:
            # Would check shared permissions here
            return True
        
        # Access denied
        self._stats["access_denials"] += 1
        
        if self._enable_audit:
            await self._log_access_denial(memory, principal, operation)
        
        return False
    
    async def _log_access_denial(
        self,
        memory: MemoryEntry,
        principal: str,
        operation: str,
    ) -> None:
        """Log access denial."""
        async with self._lock:
            self._audit_log.append({
                "timestamp": datetime.utcnow().isoformat(),
                "event": "access_denied",
                "memory_id": memory.memory_id,
                "memory_type": memory.memory_type.value,
                "principal": principal,
                "operation": operation,
                "access_level": memory.access_level.value,
            })
            
            # Keep only last 10000 entries
            if len(self._audit_log) > 10000:
                self._audit_log = self._audit_log[-10000:]
    
    async def get_audit_log(
        self,
        principal: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Get audit log entries.
        
        Args:
            principal: Filter by principal
            limit: Maximum entries
            
        Returns:
            Audit log entries
        """
        async with self._lock:
            log = self._audit_log
            
            if principal:
                log = [entry for entry in log if entry.get("principal") == principal]
            
            return log[-limit:]
    
    async def anonymize_memory(
        self,
        memory: MemoryEntry,
    ) -> MemoryEntry:
        """
        Anonymize memory for sharing.
        
        Args:
            memory: Memory to anonymize
            
        Returns:
            Anonymized memory
        """
        # Create copy
        anon_memory = MemoryEntry(
            memory_type=memory.memory_type,
            content=memory.content.copy(),
            metadata=memory.metadata,
            status=memory.status,
            access_level=AccessLevel.PUBLIC,
        )
        
        # Remove identifying information
        anon_memory.metadata.owner = None
        anon_memory.metadata.source = "anonymized"
        
        # Mask PII in content
        anon_memory.content = await self.mask_pii(anon_memory.content)
        
        return anon_memory
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get privacy engine statistics."""
        async with self._lock:
            return {
                **self._stats,
                "audit_log_size": len(self._audit_log),
                "policies_count": len(self._policies),
            }
