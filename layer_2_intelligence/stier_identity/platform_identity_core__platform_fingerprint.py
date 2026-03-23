"""
PlatformFingerprint Engine v1.0.0

Platform fingerprint generation and verification with
composite fingerprinting and integrity validation.
"""

import asyncio
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import uuid4

from .schemas import (
    PlatformFingerprint,
)


class PlatformFingerprintEngine:
    """
    Platform fingerprint management engine.
    
    Provides:
    - Composite fingerprint generation
    - Component fingerprinting
    - Fingerprint verification
    - Integrity validation
    - Signature binding
    """
    
    def __init__(self):
        # Storage
        self._fingerprints: Dict[str, PlatformFingerprint] = {}
        self._by_system: Dict[str, List[str]] = {}  # system_id -> [fingerprint_ids]
        self._by_kernel: Dict[str, List[str]] = {}  # kernel_id -> [fingerprint_ids]
        self._by_deployment: Dict[str, List[str]] = {}  # deployment_id -> [fingerprint_ids]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def generate_platform_fingerprint(
        self,
        system_id: str,
        kernel_id: str,
        deployment_id: str,
        system_fingerprint: str,
        kernel_fingerprint: str,
        deployment_fingerprint: str,
        platform: str,
        environment: str,
        signature: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PlatformFingerprint:
        """
        Generate composite platform fingerprint.
        
        Args:
            system_id: System ID
            kernel_id: Kernel ID
            deployment_id: Deployment ID
            system_fingerprint: System component fingerprint
            kernel_fingerprint: Kernel component fingerprint
            deployment_fingerprint: Deployment component fingerprint
            platform: Platform name
            environment: Environment
            signature: Optional cryptographic signature
            metadata: Additional metadata
        
        Returns:
            PlatformFingerprint
        """
        async with self._lock:
            # Generate composite fingerprint
            fingerprint = self._generate_composite_fingerprint(
                system_fingerprint=system_fingerprint,
                kernel_fingerprint=kernel_fingerprint,
                deployment_fingerprint=deployment_fingerprint,
            )
            
            # Generate components hash
            components_hash = self._hash_components(
                system_id=system_id,
                kernel_id=kernel_id,
                deployment_id=deployment_id,
            )
            
            # Generate fingerprint ID
            fingerprint_id = f"fp_{uuid4().hex[:16]}"
            
            # Create fingerprint record
            platform_fp = PlatformFingerprint(
                fingerprint_id=fingerprint_id,
                fingerprint=fingerprint,
                created_at=datetime.utcnow(),
                system_fingerprint=system_fingerprint,
                kernel_fingerprint=kernel_fingerprint,
                deployment_fingerprint=deployment_fingerprint,
                platform=platform,
                environment=environment,
                components_hash=components_hash,
                signature=signature,
                system_id=system_id,
                kernel_id=kernel_id,
                deployment_id=deployment_id,
                valid=True,
                verified_at=None,
                metadata=metadata or {},
            )
            
            # Store
            self._fingerprints[fingerprint_id] = platform_fp
            
            # Index by system
            if system_id not in self._by_system:
                self._by_system[system_id] = []
            self._by_system[system_id].append(fingerprint_id)
            
            # Index by kernel
            if kernel_id not in self._by_kernel:
                self._by_kernel[kernel_id] = []
            self._by_kernel[kernel_id].append(fingerprint_id)
            
            # Index by deployment
            if deployment_id not in self._by_deployment:
                self._by_deployment[deployment_id] = []
            self._by_deployment[deployment_id].append(fingerprint_id)
            
            return platform_fp
    
    async def get_platform_fingerprint(
        self,
        fingerprint_id: str,
    ) -> Optional[PlatformFingerprint]:
        """Get platform fingerprint by ID"""
        return self._fingerprints.get(fingerprint_id)
    
    async def get_fingerprints_by_system(
        self,
        system_id: str,
    ) -> List[PlatformFingerprint]:
        """Get all fingerprints for system"""
        fingerprint_ids = self._by_system.get(system_id, [])
        
        return [
            self._fingerprints[fid]
            for fid in fingerprint_ids
            if fid in self._fingerprints
        ]
    
    async def get_fingerprints_by_kernel(
        self,
        kernel_id: str,
    ) -> List[PlatformFingerprint]:
        """Get all fingerprints for kernel"""
        fingerprint_ids = self._by_kernel.get(kernel_id, [])
        
        return [
            self._fingerprints[fid]
            for fid in fingerprint_ids
            if fid in self._fingerprints
        ]
    
    async def get_fingerprints_by_deployment(
        self,
        deployment_id: str,
    ) -> List[PlatformFingerprint]:
        """Get all fingerprints for deployment"""
        fingerprint_ids = self._by_deployment.get(deployment_id, [])
        
        return [
            self._fingerprints[fid]
            for fid in fingerprint_ids
            if fid in self._fingerprints
        ]
    
    async def verify_platform_fingerprint(
        self,
        fingerprint_id: str,
        system_fingerprint: str,
        kernel_fingerprint: str,
        deployment_fingerprint: str,
    ) -> bool:
        """
        Verify platform fingerprint matches components.
        
        Args:
            fingerprint_id: Fingerprint ID
            system_fingerprint: System fingerprint to verify
            kernel_fingerprint: Kernel fingerprint to verify
            deployment_fingerprint: Deployment fingerprint to verify
        
        Returns:
            True if fingerprint is valid
        """
        platform_fp = self._fingerprints.get(fingerprint_id)
        if not platform_fp:
            return False
        
        # Verify component fingerprints
        if platform_fp.system_fingerprint != system_fingerprint:
            return False
        
        if platform_fp.kernel_fingerprint != kernel_fingerprint:
            return False
        
        if platform_fp.deployment_fingerprint != deployment_fingerprint:
            return False
        
        # Verify composite fingerprint
        expected_fingerprint = self._generate_composite_fingerprint(
            system_fingerprint=system_fingerprint,
            kernel_fingerprint=kernel_fingerprint,
            deployment_fingerprint=deployment_fingerprint,
        )
        
        if platform_fp.fingerprint != expected_fingerprint:
            return False
        
        # Mark as verified
        async with self._lock:
            platform_fp.verified_at = datetime.utcnow()
        
        return True
    
    async def verify_components_hash(
        self,
        fingerprint_id: str,
        system_id: str,
        kernel_id: str,
        deployment_id: str,
    ) -> bool:
        """
        Verify components hash matches identity bindings.
        
        Args:
            fingerprint_id: Fingerprint ID
            system_id: System ID to verify
            kernel_id: Kernel ID to verify
            deployment_id: Deployment ID to verify
        
        Returns:
            True if components hash is valid
        """
        platform_fp = self._fingerprints.get(fingerprint_id)
        if not platform_fp:
            return False
        
        # Verify component IDs
        if platform_fp.system_id != system_id:
            return False
        
        if platform_fp.kernel_id != kernel_id:
            return False
        
        if platform_fp.deployment_id != deployment_id:
            return False
        
        # Verify components hash
        expected_hash = self._hash_components(
            system_id=system_id,
            kernel_id=kernel_id,
            deployment_id=deployment_id,
        )
        
        return platform_fp.components_hash == expected_hash
    
    async def invalidate_fingerprint(
        self,
        fingerprint_id: str,
    ) -> bool:
        """
        Invalidate platform fingerprint.
        
        Args:
            fingerprint_id: Fingerprint ID
        
        Returns:
            True if invalidated
        """
        async with self._lock:
            platform_fp = self._fingerprints.get(fingerprint_id)
            if not platform_fp:
                return False
            
            platform_fp.valid = False
            return True
    
    async def get_valid_fingerprints(self) -> List[PlatformFingerprint]:
        """Get all valid fingerprints"""
        return [
            fp
            for fp in self._fingerprints.values()
            if fp.valid
        ]
    
    async def get_verified_fingerprints(self) -> List[PlatformFingerprint]:
        """Get all verified fingerprints"""
        return [
            fp
            for fp in self._fingerprints.values()
            if fp.verified_at is not None
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get fingerprint statistics"""
        total = len(self._fingerprints)
        
        valid_count = 0
        invalid_count = 0
        verified_count = 0
        signed_count = 0
        by_platform = {}
        by_environment = {}
        
        for fp in self._fingerprints.values():
            # Valid/Invalid
            if fp.valid:
                valid_count += 1
            else:
                invalid_count += 1
            
            # Verified
            if fp.verified_at:
                verified_count += 1
            
            # Signed
            if fp.signature:
                signed_count += 1
            
            # By platform
            platform_key = fp.platform
            by_platform[platform_key] = by_platform.get(platform_key, 0) + 1
            
            # By environment
            env_key = fp.environment
            by_environment[env_key] = by_environment.get(env_key, 0) + 1
        
        return {
            "total_fingerprints": total,
            "valid_fingerprints": valid_count,
            "invalid_fingerprints": invalid_count,
            "verified_fingerprints": verified_count,
            "signed_fingerprints": signed_count,
            "by_platform": by_platform,
            "by_environment": by_environment,
            "verification_rate": verified_count / total if total > 0 else 0,
        }
    
    def _generate_composite_fingerprint(
        self,
        system_fingerprint: str,
        kernel_fingerprint: str,
        deployment_fingerprint: str,
    ) -> str:
        """
        Generate composite platform fingerprint from components.
        
        Args:
            system_fingerprint: System fingerprint
            kernel_fingerprint: Kernel fingerprint
            deployment_fingerprint: Deployment fingerprint
        
        Returns:
            Composite fingerprint as hex string
        """
        # Combine component fingerprints
        composite = f"{system_fingerprint}:{kernel_fingerprint}:{deployment_fingerprint}"
        
        # Generate SHA-256 fingerprint
        fingerprint_bytes = hashlib.sha256(composite.encode()).digest()
        
        return fingerprint_bytes.hex()
    
    def _hash_components(
        self,
        system_id: str,
        kernel_id: str,
        deployment_id: str,
    ) -> str:
        """
        Hash component identity bindings.
        
        Args:
            system_id: System ID
            kernel_id: Kernel ID
            deployment_id: Deployment ID
        
        Returns:
            Components hash as hex string
        """
        # Combine component IDs
        components = f"{system_id}:{kernel_id}:{deployment_id}"
        
        # Generate SHA-256 hash
        hash_bytes = hashlib.sha256(components.encode()).digest()
        
        return hash_bytes.hex()


__all__ = ["PlatformFingerprintEngine"]
