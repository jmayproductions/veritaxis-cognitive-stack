# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Execution Hashing
# ═══════════════════════════════════════════════════════════════════════════════
# Cryptographic verification of execution integrity.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class HashAlgorithm(Enum):
    """Supported hash algorithms."""
    SHA256 = auto()
    SHA384 = auto()
    SHA512 = auto()
    BLAKE2B = auto()
    BLAKE2S = auto()


@dataclass
class HashChainLink:
    """A link in the execution hash chain."""
    index: int
    event_hash: str
    previous_hash: str
    combined_hash: str
    timestamp: datetime


@dataclass
class ExecutionHash:
    """
    Execution hash for integrity verification.
    
    Uses a hash chain where each event's hash includes
    the previous hash, creating a tamper-evident log.
    
    Example:
        hasher = ExecutionHash()
        
        # Hash events as they occur
        hasher.add_event({"type": "input", "data": "hello"})
        hasher.add_event({"type": "output", "data": "world"})
        
        # Verify the chain
        assert hasher.verify()
        
        # Get final hash
        print(hasher.final_hash)
    """
    
    algorithm: HashAlgorithm = HashAlgorithm.SHA256
    chain: List[HashChainLink] = field(default_factory=list)
    _genesis_hash: str = field(default="0" * 64, init=False)
    
    def _get_hasher(self):
        """Get the appropriate hash function."""
        if self.algorithm == HashAlgorithm.SHA256:
            return hashlib.sha256
        elif self.algorithm == HashAlgorithm.SHA384:
            return hashlib.sha384
        elif self.algorithm == HashAlgorithm.SHA512:
            return hashlib.sha512
        elif self.algorithm == HashAlgorithm.BLAKE2B:
            return hashlib.blake2b
        elif self.algorithm == HashAlgorithm.BLAKE2S:
            return hashlib.blake2s
        else:
            return hashlib.sha256
    
    def _hash(self, data: str) -> str:
        """Compute hash of data."""
        hasher = self._get_hasher()
        return hasher(data.encode()).hexdigest()
    
    def add_event(self, event_data: Dict[str, Any]) -> HashChainLink:
        """
        Add an event to the hash chain.
        
        Args:
            event_data: Event data to hash
            
        Returns:
            The new chain link
        """
        # Serialize event data
        event_str = json.dumps(event_data, sort_keys=True, default=str)
        event_hash = self._hash(event_str)
        
        # Get previous hash
        previous_hash = (
            self.chain[-1].combined_hash if self.chain
            else self._genesis_hash
        )
        
        # Compute combined hash
        combined = self._hash(f"{previous_hash}{event_hash}")
        
        # Create link
        link = HashChainLink(
            index=len(self.chain),
            event_hash=event_hash,
            previous_hash=previous_hash,
            combined_hash=combined,
            timestamp=datetime.utcnow(),
        )
        
        self.chain.append(link)
        return link
    
    def verify(self) -> bool:
        """
        Verify the integrity of the hash chain.
        
        Returns:
            True if chain is valid
        """
        if not self.chain:
            return True
        
        # Check genesis
        if self.chain[0].previous_hash != self._genesis_hash:
            return False
        
        # Check each link
        for i, link in enumerate(self.chain):
            # Verify previous hash reference
            if i > 0:
                if link.previous_hash != self.chain[i - 1].combined_hash:
                    return False
            
            # Verify combined hash computation
            expected = self._hash(f"{link.previous_hash}{link.event_hash}")
            if link.combined_hash != expected:
                return False
        
        return True
    
    def verify_event(self, index: int, event_data: Dict[str, Any]) -> bool:
        """
        Verify a specific event in the chain.
        
        Args:
            index: Chain index
            event_data: Original event data
            
        Returns:
            True if event matches
        """
        if index < 0 or index >= len(self.chain):
            return False
        
        event_str = json.dumps(event_data, sort_keys=True, default=str)
        event_hash = self._hash(event_str)
        
        return self.chain[index].event_hash == event_hash
    
    @property
    def final_hash(self) -> str:
        """Get the final hash of the chain."""
        return self.chain[-1].combined_hash if self.chain else self._genesis_hash
    
    @property
    def length(self) -> int:
        """Get chain length."""
        return len(self.chain)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "algorithm": self.algorithm.name,
            "chain": [
                {
                    "index": link.index,
                    "event_hash": link.event_hash,
                    "previous_hash": link.previous_hash,
                    "combined_hash": link.combined_hash,
                    "timestamp": link.timestamp.isoformat(),
                }
                for link in self.chain
            ],
            "final_hash": self.final_hash,
        }
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'ExecutionHash':
        """Create from dictionary."""
        eh = cls(algorithm=HashAlgorithm[d["algorithm"]])
        eh.chain = [
            HashChainLink(
                index=link["index"],
                event_hash=link["event_hash"],
                previous_hash=link["previous_hash"],
                combined_hash=link["combined_hash"],
                timestamp=datetime.fromisoformat(link["timestamp"]),
            )
            for link in d.get("chain", [])
        ]
        return eh


# ═══════════════════════════════════════════════════════════════════════════════
# UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

def compute_content_hash(
    content: str,
    algorithm: HashAlgorithm = HashAlgorithm.SHA256,
) -> str:
    """Compute hash of content."""
    if algorithm == HashAlgorithm.SHA256:
        return hashlib.sha256(content.encode()).hexdigest()
    elif algorithm == HashAlgorithm.SHA384:
        return hashlib.sha384(content.encode()).hexdigest()
    elif algorithm == HashAlgorithm.SHA512:
        return hashlib.sha512(content.encode()).hexdigest()
    elif algorithm == HashAlgorithm.BLAKE2B:
        return hashlib.blake2b(content.encode()).hexdigest()
    elif algorithm == HashAlgorithm.BLAKE2S:
        return hashlib.blake2s(content.encode()).hexdigest()
    return hashlib.sha256(content.encode()).hexdigest()


def verify_content_hash(
    content: str,
    expected_hash: str,
    algorithm: HashAlgorithm = HashAlgorithm.SHA256,
) -> bool:
    """Verify content matches expected hash."""
    computed = compute_content_hash(content, algorithm)
    return computed == expected_hash
