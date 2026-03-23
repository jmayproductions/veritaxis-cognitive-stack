"""
Agent Identity System

Cryptographic identity and authentication for agents.
"""

import asyncio
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import AgentIdentity, AgentCredentials


class AgentIdentitySystem:
    """
    Cryptographic identity and authentication system for agents.
    
    Features:
    - Unique agent ID generation
    - Cryptographic key pair generation
    - Identity verification
    - Authentication
    - Lineage tracking
    - Identity delegation
    - Identity revocation
    
    Security:
    - SHA-256 based IDs
    - Ed25519 key pairs (simulated)
    - Signature verification
    - Nonce-based replay protection
    - Time-based validity
    
    Usage:
        identity_system = AgentIdentitySystem()
        
        # Create agent identity
        identity = await identity_system.create_identity(
            agent_type="specialist",
            creator_id="orchestrator_001",
        )
        
        # Authenticate agent
        valid = await identity_system.authenticate(
            agent_id=identity.agent_id,
            credentials=credentials,
        )
    """
    
    def __init__(self):
        """Initialize identity system."""
        # Identity storage
        self._identities: Dict[str, AgentIdentity] = {}
        
        # Key storage (in production, use secure key management)
        self._private_keys: Dict[str, str] = {}
        
        # Nonce tracking (replay protection)
        self._used_nonces: Dict[str, set] = defaultdict(set)
        
        # Revocation list
        self._revoked_ids: set = set()
        
        # Statistics
        self._stats = {
            "total_identities": 0,
            "active_identities": 0,
            "revoked_identities": 0,
            "authentication_attempts": 0,
            "authentication_successes": 0,
            "authentication_failures": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def create_identity(
        self,
        agent_type: str,
        creator_id: Optional[str] = None,
        parent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AgentIdentity:
        """
        Create new agent identity.
        
        Args:
            agent_type: Type of agent
            creator_id: ID of creating agent
            parent_id: ID of parent agent
            metadata: Additional metadata
            
        Returns:
            Agent identity with cryptographic proof
        """
        # Generate unique agent ID
        agent_id = self._generate_agent_id(agent_type)
        
        # Generate key pair
        public_key, private_key = self._generate_key_pair(agent_id)
        
        # Build lineage
        lineage = []
        if parent_id and parent_id in self._identities:
            parent = self._identities[parent_id]
            lineage = parent.lineage + [parent_id]
        
        # Create identity
        identity = AgentIdentity(
            agent_id=agent_id,
            public_key=public_key,
            agent_type=agent_type,
            creation_time=datetime.utcnow(),
            creator_id=creator_id,
            parent_id=parent_id,
            lineage=lineage,
            metadata=metadata or {},
        )
        
        # Store identity and keys
        async with self._lock:
            self._identities[agent_id] = identity
            self._private_keys[agent_id] = private_key
            self._stats["total_identities"] += 1
            self._stats["active_identities"] += 1
        
        self._logger.info(f"Created identity: {agent_id} (type={agent_type})")
        
        return identity
    
    async def authenticate(
        self,
        agent_id: str,
        credentials: AgentCredentials,
    ) -> Dict[str, Any]:
        """
        Authenticate agent using credentials.
        
        Args:
            agent_id: Agent identifier
            credentials: Authentication credentials
            
        Returns:
            Authentication result
        """
        async with self._lock:
            self._stats["authentication_attempts"] += 1
        
        # Check if identity exists
        if agent_id not in self._identities:
            async with self._lock:
                self._stats["authentication_failures"] += 1
            return {
                "authenticated": False,
                "reason": "Identity not found",
            }
        
        # Check if revoked
        if agent_id in self._revoked_ids:
            async with self._lock:
                self._stats["authentication_failures"] += 1
            return {
                "authenticated": False,
                "reason": "Identity revoked",
            }
        
        identity = self._identities[agent_id]
        
        # Verify agent_id matches
        if credentials.agent_id != agent_id:
            async with self._lock:
                self._stats["authentication_failures"] += 1
            return {
                "authenticated": False,
                "reason": "Agent ID mismatch",
            }
        
        # Verify public key matches
        if credentials.public_key != identity.public_key:
            async with self._lock:
                self._stats["authentication_failures"] += 1
            return {
                "authenticated": False,
                "reason": "Public key mismatch",
            }
        
        # Check timestamp (must be within 5 minutes)
        age = datetime.utcnow() - credentials.timestamp
        if age > timedelta(minutes=5):
            async with self._lock:
                self._stats["authentication_failures"] += 1
            return {
                "authenticated": False,
                "reason": "Credentials expired",
            }
        
        # Check nonce (replay protection)
        if credentials.nonce in self._used_nonces[agent_id]:
            async with self._lock:
                self._stats["authentication_failures"] += 1
            return {
                "authenticated": False,
                "reason": "Nonce already used (replay attack)",
            }
        
        # Verify signature
        if not self._verify_signature(credentials):
            async with self._lock:
                self._stats["authentication_failures"] += 1
            return {
                "authenticated": False,
                "reason": "Invalid signature",
            }
        
        # Authentication successful
        async with self._lock:
            self._used_nonces[agent_id].add(credentials.nonce)
            self._stats["authentication_successes"] += 1
        
        self._logger.info(f"Authenticated agent: {agent_id}")
        
        return {
            "authenticated": True,
            "agent_id": agent_id,
            "agent_type": identity.agent_type,
            "lineage": identity.lineage,
        }
    
    async def verify_identity(
        self,
        agent_id: str,
    ) -> Dict[str, Any]:
        """
        Verify agent identity status.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Identity verification result
        """
        if agent_id not in self._identities:
            return {
                "valid": False,
                "reason": "Identity not found",
            }
        
        if agent_id in self._revoked_ids:
            return {
                "valid": False,
                "reason": "Identity revoked",
            }
        
        identity = self._identities[agent_id]
        
        return {
            "valid": True,
            "agent_id": agent_id,
            "agent_type": identity.agent_type,
            "creation_time": identity.creation_time.isoformat(),
            "creator_id": identity.creator_id,
            "lineage_depth": len(identity.lineage),
        }
    
    async def revoke_identity(
        self,
        agent_id: str,
        reason: str,
    ) -> Dict[str, Any]:
        """
        Revoke agent identity.
        
        Args:
            agent_id: Agent identifier
            reason: Revocation reason
            
        Returns:
            Revocation result
        """
        if agent_id not in self._identities:
            return {
                "success": False,
                "reason": "Identity not found",
            }
        
        async with self._lock:
            self._revoked_ids.add(agent_id)
            self._stats["revoked_identities"] += 1
            self._stats["active_identities"] -= 1
        
        self._logger.warning(f"Revoked identity: {agent_id} (reason={reason})")
        
        return {
            "success": True,
            "agent_id": agent_id,
            "revoked_at": datetime.utcnow().isoformat(),
            "reason": reason,
        }
    
    async def get_identity(
        self,
        agent_id: str,
    ) -> Optional[AgentIdentity]:
        """Get agent identity."""
        return self._identities.get(agent_id)
    
    async def get_lineage(
        self,
        agent_id: str,
    ) -> List[AgentIdentity]:
        """
        Get full agent lineage.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            List of ancestor identities
        """
        if agent_id not in self._identities:
            return []
        
        identity = self._identities[agent_id]
        lineage_identities = []
        
        for ancestor_id in identity.lineage:
            if ancestor_id in self._identities:
                lineage_identities.append(self._identities[ancestor_id])
        
        return lineage_identities
    
    async def get_descendants(
        self,
        agent_id: str,
    ) -> List[str]:
        """
        Get all descendants of agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            List of descendant agent IDs
        """
        descendants = []
        
        for identity in self._identities.values():
            if agent_id in identity.lineage or identity.parent_id == agent_id:
                descendants.append(identity.agent_id)
        
        return descendants
    
    async def create_credentials(
        self,
        agent_id: str,
    ) -> Optional[AgentCredentials]:
        """
        Create authentication credentials for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Authentication credentials
        """
        if agent_id not in self._identities:
            return None
        
        if agent_id not in self._private_keys:
            return None
        
        identity = self._identities[agent_id]
        private_key = self._private_keys[agent_id]
        
        # Generate nonce
        nonce = secrets.token_hex(32)
        
        # Create timestamp
        timestamp = datetime.utcnow()
        
        # Create signature
        signature = self._sign_message(agent_id, timestamp, nonce, private_key)
        
        credentials = AgentCredentials(
            agent_id=agent_id,
            public_key=identity.public_key,
            signature=signature,
            timestamp=timestamp,
            nonce=nonce,
        )
        
        return credentials
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get identity system statistics."""
        async with self._lock:
            success_rate = (
                self._stats["authentication_successes"] / self._stats["authentication_attempts"]
                if self._stats["authentication_attempts"] > 0
                else 0.0
            )
            
            return {
                **self._stats,
                "authentication_success_rate": success_rate,
            }
    
    def _generate_agent_id(self, agent_type: str) -> str:
        """Generate unique agent ID."""
        timestamp = datetime.utcnow().isoformat()
        random_bytes = secrets.token_bytes(16)
        
        hash_input = f"{agent_type}:{timestamp}:{random_bytes.hex()}"
        hash_digest = hashlib.sha256(hash_input.encode()).hexdigest()
        
        return f"agent_{agent_type}_{hash_digest[:16]}"
    
    def _generate_key_pair(self, agent_id: str) -> tuple:
        """
        Generate cryptographic key pair.
        
        In production, use proper Ed25519 or RSA.
        This is a simplified simulation.
        """
        # Simulate key generation
        seed = hashlib.sha256(f"{agent_id}:{secrets.token_hex(32)}".encode()).hexdigest()
        
        public_key = f"pub_{seed[:32]}"
        private_key = f"priv_{seed[32:]}"
        
        return public_key, private_key
    
    def _sign_message(
        self,
        agent_id: str,
        timestamp: datetime,
        nonce: str,
        private_key: str,
    ) -> str:
        """
        Sign message with private key.
        
        In production, use proper cryptographic signing.
        """
        message = f"{agent_id}:{timestamp.isoformat()}:{nonce}"
        signature_input = f"{message}:{private_key}"
        
        signature = hashlib.sha256(signature_input.encode()).hexdigest()
        
        return f"sig_{signature}"
    
    def _verify_signature(self, credentials: AgentCredentials) -> bool:
        """
        Verify signature.
        
        In production, use proper signature verification.
        """
        # Get private key (in production, derive from public key)
        if credentials.agent_id not in self._private_keys:
            return False
        
        private_key = self._private_keys[credentials.agent_id]
        
        # Recreate signature
        expected_signature = self._sign_message(
            credentials.agent_id,
            credentials.timestamp,
            credentials.nonce,
            private_key,
        )
        
        return credentials.signature == expected_signature
