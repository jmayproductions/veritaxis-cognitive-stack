"""
Core OSINT Management
=====================

Central intelligence lifecycle management.
"""

from typing import Dict, List, Optional, Any, Set
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import uuid


class IntelligenceType(Enum):
    """Types of intelligence"""
    HUMINT = "human_intelligence"  # Human sources
    SIGINT = "signals_intelligence"  # Intercepted signals
    GEOINT = "geospatial_intelligence"  # Geospatial data
    OSINT = "open_source_intelligence"  # Public sources
    SOCMINT = "social_media_intelligence"  # Social media
    FININT = "financial_intelligence"  # Financial data
    TECHINT = "technical_intelligence"  # Technical data
    CYBERINT = "cyber_intelligence"  # Cyber threat intel


class IntelligenceStatus(Enum):
    """Intelligence item lifecycle status"""
    COLLECTED = "collected"
    PENDING_VERIFICATION = "pending_verification"
    VERIFIED = "verified"
    REFUTED = "refuted"
    PARTIAL = "partial"
    UNCERTAIN = "uncertain"
    ARCHIVED = "archived"


class SourceReliability(Enum):
    """Source reliability ratings (NATO standard)"""
    A = "completely_reliable"
    B = "usually_reliable"
    C = "fairly_reliable"
    D = "not_usually_reliable"
    E = "unreliable"
    F = "reliability_cannot_be_judged"


class InformationCredibility(Enum):
    """Information credibility ratings (NATO standard)"""
    ONE = "confirmed"  # 1
    TWO = "probably_true"  # 2
    THREE = "possibly_true"  # 3
    FOUR = "doubtful"  # 4
    FIVE = "improbable"  # 5
    SIX = "cannot_be_judged"  # 6


class CollectionPriority(Enum):
    """Collection priority"""
    IMMEDIATE = "immediate"
    PRIORITY = "priority"
    ROUTINE = "routine"
    DEFERRED = "deferred"


@dataclass
class IntelligenceItem:
    """
    An intelligence item
    
    Represents a piece of collected intelligence
    """
    item_id: str
    intelligence_type: IntelligenceType
    status: IntelligenceStatus
    
    # Content
    content: Any
    summary: str = ""
    
    # Source information
    source_id: str = ""
    source_reliability: SourceReliability = SourceReliability.F
    information_credibility: InformationCredibility = InformationCredibility.SIX
    
    # Classification
    tags: List[str] = field(default_factory=list)
    entities: List[str] = field(default_factory=list)  # Extracted entities
    keywords: List[str] = field(default_factory=list)
    
    # Verification
    verification_status: str = "unverified"
    verification_methods: List[str] = field(default_factory=list)
    corroborating_sources: List[str] = field(default_factory=list)
    contradicting_sources: List[str] = field(default_factory=list)
    
    # Temporal
    collected_at: datetime = field(default_factory=datetime.now)
    information_date: Optional[datetime] = None  # When info was created/published
    expiry_date: Optional[datetime] = None
    
    # Relationships
    related_items: List[str] = field(default_factory=list)
    parent_item_id: Optional[str] = None
    
    # Metadata
    collection_method: str = ""
    geolocation: Optional[Dict[str, Any]] = None
    confidence_score: float = 0.5  # 0.0 to 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class OSINTModule:
    """
    OSINT Collection & Verification Module
    
    Manages the full OSINT lifecycle:
    - Data collection from multiple sources
    - Source reliability tracking
    - Cross-reference verification
    - Entity correlation
    - Intelligence enrichment
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Intelligence storage
        self.intelligence_items: Dict[str, IntelligenceItem] = {}
        
        # Sources tracking
        self.sources: Dict[str, Dict[str, Any]] = {}
        
        # Entity tracking
        self.entities: Dict[str, List[str]] = {}  # entity_id -> [item_ids]
        
        # Statistics
        self.stats = {
            'total_items': 0,
            'by_type': {},
            'by_status': {},
            'verified_count': 0,
            'refuted_count': 0,
            'by_reliability': {}
        }
    
    def add_intelligence(
        self,
        intelligence_type: IntelligenceType,
        content: Any,
        summary: str = "",
        source_id: str = "",
        source_reliability: SourceReliability = SourceReliability.F,
        information_credibility: InformationCredibility = InformationCredibility.SIX,
        tags: Optional[List[str]] = None,
        collection_method: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ) -> IntelligenceItem:
        """Add intelligence item"""
        item_id = f"INT-{uuid.uuid4().hex[:8]}"
        
        item = IntelligenceItem(
            item_id=item_id,
            intelligence_type=intelligence_type,
            status=IntelligenceStatus.COLLECTED,
            content=content,
            summary=summary,
            source_id=source_id,
            source_reliability=source_reliability,
            information_credibility=information_credibility,
            tags=tags or [],
            collection_method=collection_method,
            metadata=metadata or {}
        )
        
        self.intelligence_items[item_id] = item
        self._update_stats()
        
        return item
    
    def update_status(
        self,
        item_id: str,
        new_status: IntelligenceStatus,
        reason: str = ""
    ):
        """Update intelligence item status"""
        if item_id not in self.intelligence_items:
            raise ValueError(f"Item {item_id} not found")
        
        item = self.intelligence_items[item_id]
        old_status = item.status
        item.status = new_status
        
        if reason:
            if 'status_history' not in item.metadata:
                item.metadata['status_history'] = []
            item.metadata['status_history'].append({
                'from': old_status.value,
                'to': new_status.value,
                'reason': reason,
                'timestamp': datetime.now()
            })
        
        self._update_stats()
    
    def update_verification(
        self,
        item_id: str,
        verification_status: str,
        method: str,
        confidence_score: Optional[float] = None
    ):
        """Update verification status"""
        if item_id not in self.intelligence_items:
            raise ValueError(f"Item {item_id} not found")
        
        item = self.intelligence_items[item_id]
        item.verification_status = verification_status
        
        if method not in item.verification_methods:
            item.verification_methods.append(method)
        
        if confidence_score is not None:
            item.confidence_score = confidence_score
    
    def add_corroboration(
        self,
        item_id: str,
        corroborating_source_id: str
    ):
        """Add corroborating source"""
        if item_id not in self.intelligence_items:
            raise ValueError(f"Item {item_id} not found")
        
        item = self.intelligence_items[item_id]
        if corroborating_source_id not in item.corroborating_sources:
            item.corroborating_sources.append(corroborating_source_id)
    
    def add_contradiction(
        self,
        item_id: str,
        contradicting_source_id: str
    ):
        """Add contradicting source"""
        if item_id not in self.intelligence_items:
            raise ValueError(f"Item {item_id} not found")
        
        item = self.intelligence_items[item_id]
        if contradicting_source_id not in item.contradicting_sources:
            item.contradicting_sources.append(contradicting_source_id)
    
    def link_items(
        self,
        item_id_1: str,
        item_id_2: str
    ):
        """Link related intelligence items"""
        if item_id_1 not in self.intelligence_items or item_id_2 not in self.intelligence_items:
            raise ValueError("Both items must exist")
        
        item1 = self.intelligence_items[item_id_1]
        item2 = self.intelligence_items[item_id_2]
        
        if item_id_2 not in item1.related_items:
            item1.related_items.append(item_id_2)
        
        if item_id_1 not in item2.related_items:
            item2.related_items.append(item_id_1)
    
    def add_entity(
        self,
        item_id: str,
        entity_id: str
    ):
        """Associate entity with intelligence item"""
        if item_id not in self.intelligence_items:
            raise ValueError(f"Item {item_id} not found")
        
        item = self.intelligence_items[item_id]
        if entity_id not in item.entities:
            item.entities.append(entity_id)
        
        # Track entity-item relationship
        if entity_id not in self.entities:
            self.entities[entity_id] = []
        if item_id not in self.entities[entity_id]:
            self.entities[entity_id].append(item_id)
    
    def get_intelligence(self, item_id: str) -> Optional[IntelligenceItem]:
        """Get intelligence item"""
        return self.intelligence_items.get(item_id)
    
    def search_intelligence(
        self,
        intelligence_type: Optional[IntelligenceType] = None,
        status: Optional[IntelligenceStatus] = None,
        tags: Optional[List[str]] = None,
        source_id: Optional[str] = None,
        min_confidence: Optional[float] = None
    ) -> List[IntelligenceItem]:
        """Search intelligence items"""
        results = list(self.intelligence_items.values())
        
        if intelligence_type:
            results = [i for i in results if i.intelligence_type == intelligence_type]
        
        if status:
            results = [i for i in results if i.status == status]
        
        if tags:
            tag_set = set(tags)
            results = [i for i in results if tag_set.intersection(set(i.tags))]
        
        if source_id:
            results = [i for i in results if i.source_id == source_id]
        
        if min_confidence is not None:
            results = [i for i in results if i.confidence_score >= min_confidence]
        
        return results
    
    def get_items_by_entity(self, entity_id: str) -> List[IntelligenceItem]:
        """Get all intelligence items related to an entity"""
        item_ids = self.entities.get(entity_id, [])
        return [self.intelligence_items[iid] for iid in item_ids if iid in self.intelligence_items]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get intelligence statistics"""
        return self.stats.copy()
    
    def _update_stats(self):
        """Update internal statistics"""
        self.stats['total_items'] = len(self.intelligence_items)
        
        # By type
        by_type = {}
        for item in self.intelligence_items.values():
            itype = item.intelligence_type.value
            by_type[itype] = by_type.get(itype, 0) + 1
        self.stats['by_type'] = by_type
        
        # By status
        by_status = {}
        for item in self.intelligence_items.values():
            status = item.status.value
            by_status[status] = by_status.get(status, 0) + 1
        self.stats['by_status'] = by_status
        
        # By reliability
        by_reliability = {}
        for item in self.intelligence_items.values():
            reliability = item.source_reliability.value
            by_reliability[reliability] = by_reliability.get(reliability, 0) + 1
        self.stats['by_reliability'] = by_reliability
        
        # Verified/refuted
        self.stats['verified_count'] = by_status.get('verified', 0)
        self.stats['refuted_count'] = by_status.get('refuted', 0)
    
    def generate_intelligence_report(
        self,
        item_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive intelligence report"""
        item = self.get_intelligence(item_id)
        
        if not item:
            return {'error': 'Item not found'}
        
        return {
            'item_id': item.item_id,
            'type': item.intelligence_type.value,
            'status': item.status.value,
            'summary': item.summary,
            'source': {
                'source_id': item.source_id,
                'reliability': item.source_reliability.value,
                'credibility': item.information_credibility.value
            },
            'verification': {
                'status': item.verification_status,
                'methods': item.verification_methods,
                'confidence': item.confidence_score,
                'corroborating_sources': len(item.corroborating_sources),
                'contradicting_sources': len(item.contradicting_sources)
            },
            'classification': {
                'tags': item.tags,
                'entities': item.entities,
                'keywords': item.keywords
            },
            'temporal': {
                'collected_at': item.collected_at,
                'information_date': item.information_date
            },
            'relationships': {
                'related_items': len(item.related_items),
                'parent': item.parent_item_id
            }
        }
