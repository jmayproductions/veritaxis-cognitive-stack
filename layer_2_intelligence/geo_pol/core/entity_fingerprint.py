"""
Entity Fingerprint System
=========================

Generates unique fingerprints for geopolitical entities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
import hashlib
import json

from ..models.entity import Entity, EntityType, GeopoliticalEntity


@dataclass
class EntityFingerprint:
    """
    Unique fingerprint for tracking and identifying entities.
    
    Combines multiple data points to create a unique identifier
    that can detect entity changes over time.
    """
    entity_name: str
    entity_type: EntityType
    fingerprint_hash: str
    created_at: datetime = field(default_factory=datetime.now)
    
    # Core identifiers
    iso_codes: Dict[str, str] = field(default_factory=dict)
    aliases: List[str] = field(default_factory=list)
    
    # Geographic
    coordinates: Optional[tuple[float, float]] = None
    capital: Optional[str] = None
    
    # Key metrics (for change detection)
    population: Optional[int] = None
    gdp: Optional[float] = None
    government_type: Optional[str] = None
    
    # Cryptographic signature
    signature_algorithm: str = "SHA-256"
    
    @classmethod
    def from_entity(cls, entity: GeopoliticalEntity) -> 'EntityFingerprint':
        """
        Create fingerprint from entity.
        
        Args:
            entity: GeopoliticalEntity to fingerprint
        
        Returns:
            EntityFingerprint instance
        """
        # Gather data for fingerprinting
        fingerprint_data = {
            "name": entity.name,
            "type": entity.entity_type.value,
            "iso_codes": entity.iso_codes,
            "coordinates": entity.coordinates,
            "capital": entity.capital,
            "population": entity.population,
            "gdp": entity.gdp,
            "government_type": entity.government_type
        }
        
        # Generate hash
        data_json = json.dumps(fingerprint_data, sort_keys=True)
        fingerprint_hash = hashlib.sha256(data_json.encode()).hexdigest()
        
        return cls(
            entity_name=entity.name,
            entity_type=entity.entity_type,
            fingerprint_hash=fingerprint_hash,
            iso_codes=entity.iso_codes,
            aliases=entity.aliases,
            coordinates=entity.coordinates,
            capital=entity.capital,
            population=entity.population,
            gdp=entity.gdp,
            government_type=entity.government_type
        )
    
    def matches(self, other: 'EntityFingerprint') -> bool:
        """Check if two fingerprints match"""
        return self.fingerprint_hash == other.fingerprint_hash
    
    def similarity_score(self, other: 'EntityFingerprint') -> float:
        """
        Calculate similarity score between fingerprints (0-1).
        
        Useful for detecting entities that have changed slightly.
        """
        score = 0.0
        max_score = 7.0  # Number of comparison points
        
        # Name comparison
        if self.entity_name.lower() == other.entity_name.lower():
            score += 1.0
        
        # Type comparison
        if self.entity_type == other.entity_type:
            score += 1.0
        
        # ISO codes
        if self.iso_codes and other.iso_codes:
            common_codes = set(self.iso_codes.values()) & set(other.iso_codes.values())
            if common_codes:
                score += 1.0
        
        # Coordinates (within 0.1 degree)
        if self.coordinates and other.coordinates:
            lat_diff = abs(self.coordinates[0] - other.coordinates[0])
            lon_diff = abs(self.coordinates[1] - other.coordinates[1])
            if lat_diff < 0.1 and lon_diff < 0.1:
                score += 1.0
        
        # Capital
        if self.capital and other.capital:
            if self.capital.lower() == other.capital.lower():
                score += 1.0
        
        # Population (within 10%)
        if self.population and other.population:
            diff_pct = abs(self.population - other.population) / max(self.population, other.population)
            if diff_pct < 0.1:
                score += 1.0
        
        # Government type
        if self.government_type and other.government_type:
            if self.government_type.lower() == other.government_type.lower():
                score += 1.0
        
        return score / max_score
    
    def to_dict(self) -> Dict:
        """Convert fingerprint to dictionary"""
        return {
            "entity_name": self.entity_name,
            "entity_type": self.entity_type.value,
            "fingerprint_hash": self.fingerprint_hash,
            "created_at": self.created_at.isoformat(),
            "iso_codes": self.iso_codes,
            "aliases": self.aliases,
            "coordinates": self.coordinates,
            "capital": self.capital,
            "population": self.population,
            "gdp": self.gdp,
            "government_type": self.government_type,
            "signature_algorithm": self.signature_algorithm
        }
    
    def __str__(self) -> str:
        return f"EntityFingerprint({self.entity_name}, {self.fingerprint_hash[:16]}...)"
    
    def __repr__(self) -> str:
        return self.__str__()


class FingerprintRegistry:
    """
    Registry for tracking entity fingerprints over time.
    """
    
    def __init__(self):
        """Initialize fingerprint registry"""
        self.fingerprints: Dict[str, List[EntityFingerprint]] = {}
    
    def register(self, fingerprint: EntityFingerprint):
        """Register a fingerprint"""
        key = f"{fingerprint.entity_name}_{fingerprint.entity_type.value}"
        
        if key not in self.fingerprints:
            self.fingerprints[key] = []
        
        self.fingerprints[key].append(fingerprint)
    
    def get_latest(self, entity_name: str, entity_type: EntityType) -> Optional[EntityFingerprint]:
        """Get latest fingerprint for entity"""
        key = f"{entity_name}_{entity_type.value}"
        
        if key in self.fingerprints and self.fingerprints[key]:
            return self.fingerprints[key][-1]
        
        return None
    
    def get_history(self, entity_name: str, entity_type: EntityType) -> List[EntityFingerprint]:
        """Get fingerprint history for entity"""
        key = f"{entity_name}_{entity_type.value}"
        return self.fingerprints.get(key, [])
    
    def detect_changes(self, entity_name: str, entity_type: EntityType) -> List[str]:
        """Detect changes in entity over time"""
        history = self.get_history(entity_name, entity_type)
        
        if len(history) < 2:
            return []
        
        changes = []
        latest = history[-1]
        previous = history[-2]
        
        # Compare fingerprints
        if latest.population != previous.population:
            changes.append(f"Population changed: {previous.population} → {latest.population}")
        
        if latest.gdp != previous.gdp:
            changes.append(f"GDP changed: {previous.gdp} → {latest.gdp}")
        
        if latest.government_type != previous.government_type:
            changes.append(f"Government type changed: {previous.government_type} → {latest.government_type}")
        
        if latest.capital != previous.capital:
            changes.append(f"Capital changed: {previous.capital} → {latest.capital}")
        
        return changes
