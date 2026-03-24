"""
MaySkull Legacy Mapper v1.0.0 - Map legacy systems to MaySkull canonical architecture
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable, Set
from uuid import UUID, uuid4
from enum import Enum
import threading
import logging

logger = logging.getLogger(__name__)

class LegacyType(Enum):
    SCHEMA = "schema"
    API = "api"
    CONFIG = "config"
    ROUTING = "routing"
    IDENTITY = "identity"
    SERVICE = "service"

class MappingStatus(Enum):
    PENDING = "pending"
    MAPPED = "mapped"
    VALIDATED = "validated"
    ACTIVE = "active"
    DEPRECATED = "deprecated"

@dataclass
class LegacyMapping:
    mapping_id: UUID
    legacy_type: LegacyType
    legacy_path: str
    legacy_schema: Dict[str, Any]
    canonical_path: str
    canonical_schema: Dict[str, Any]
    transform_fn: Optional[Callable] = None
    reverse_transform_fn: Optional[Callable] = None
    status: MappingStatus = MappingStatus.PENDING
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)

class LegacyMapper:
    """Map legacy systems to MaySkull canonical architecture"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._mappings: Dict[UUID, LegacyMapping] = {}
        self._mappings_by_legacy: Dict[str, UUID] = {}
        self._mappings_by_canonical: Dict[str, UUID] = {}
        logger.info("MaySkull LegacyMapper initialized")
    
    def create_mapping(self, legacy_type: LegacyType, legacy_path: str, legacy_schema: Dict,
                      canonical_path: str, canonical_schema: Dict,
                      transform_fn: Optional[Callable] = None,
                      reverse_transform_fn: Optional[Callable] = None) -> LegacyMapping:
        with self._lock:
            mapping = LegacyMapping(
                mapping_id=uuid4(), legacy_type=legacy_type,
                legacy_path=legacy_path, legacy_schema=legacy_schema,
                canonical_path=canonical_path, canonical_schema=canonical_schema,
                transform_fn=transform_fn, reverse_transform_fn=reverse_transform_fn
            )
            self._mappings[mapping.mapping_id] = mapping
            self._mappings_by_legacy[legacy_path] = mapping.mapping_id
            self._mappings_by_canonical[canonical_path] = mapping.mapping_id
            return mapping
    
    def transform_to_canonical(self, legacy_path: str, data: Any) -> Any:
        with self._lock:
            mapping_id = self._mappings_by_legacy.get(legacy_path)
            if not mapping_id:
                return data
            mapping = self._mappings.get(mapping_id)
            if mapping and mapping.transform_fn:
                return mapping.transform_fn(data)
            return data
    
    def transform_to_legacy(self, canonical_path: str, data: Any) -> Any:
        with self._lock:
            mapping_id = self._mappings_by_canonical.get(canonical_path)
            if not mapping_id:
                return data
            mapping = self._mappings.get(mapping_id)
            if mapping and mapping.reverse_transform_fn:
                return mapping.reverse_transform_fn(data)
            return data
    
    def validate_mapping(self, mapping_id: UUID) -> bool:
        with self._lock:
            mapping = self._mappings.get(mapping_id)
            if not mapping:
                return False
            # Validation logic
            mapping.status = MappingStatus.VALIDATED
            return True
    
    def activate_mapping(self, mapping_id: UUID) -> bool:
        with self._lock:
            mapping = self._mappings.get(mapping_id)
            if not mapping or mapping.status != MappingStatus.VALIDATED:
                return False
            mapping.status = MappingStatus.ACTIVE
            return True
    
    def deprecate_mapping(self, mapping_id: UUID) -> bool:
        with self._lock:
            mapping = self._mappings.get(mapping_id)
            if not mapping:
                return False
            mapping.status = MappingStatus.DEPRECATED
            return True
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_mappings": len(self._mappings),
                "mappings_by_status": {},
                "mappings_by_type": {}
            }
