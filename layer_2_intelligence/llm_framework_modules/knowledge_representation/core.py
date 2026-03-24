"""
Core Knowledge Representation
==============================

Base structures for knowledge representation.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class KnowledgeType(Enum):
    """Types of knowledge"""
    FACTUAL = "factual"  # Facts
    PROCEDURAL = "procedural"  # How-to
    CONCEPTUAL = "conceptual"  # Concepts/relationships
    METACOGNITIVE = "metacognitive"  # Knowledge about knowledge
    EPISODIC = "episodic"  # Events/experiences
    SEMANTIC = "semantic"  # Meanings/definitions
    DECLARATIVE = "declarative"  # Statements


class KnowledgeSource(Enum):
    """Sources of knowledge"""
    DIRECT = "direct"  # Direct input
    INFERRED = "inferred"  # Inferred from other knowledge
    LEARNED = "learned"  # Machine learning
    DERIVED = "derived"  # Derived through reasoning
    EXTERNAL = "external"  # External source
    EXPERT = "expert"  # Expert knowledge
    EMPIRICAL = "empirical"  # From observation


@dataclass
class KnowledgeEntry:
    """Single knowledge entry"""
    entry_id: str
    
    # Content
    subject: str
    predicate: str
    object: Any
    
    # Metadata
    knowledge_type: KnowledgeType = KnowledgeType.FACTUAL
    source: KnowledgeSource = KnowledgeSource.DIRECT
    
    # Confidence and validation
    confidence: float = 1.0  # 0-1
    verified: bool = False
    
    # Provenance
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    
    # Context
    context: Dict[str, Any] = field(default_factory=dict)
    tags: Set[str] = field(default_factory=set)
    
    # Relations
    supports: List[str] = field(default_factory=list)  # Entry IDs this supports
    supported_by: List[str] = field(default_factory=list)  # Supporting entries
    conflicts_with: List[str] = field(default_factory=list)  # Conflicting entries
    
    def to_triple(self) -> tuple:
        """Convert to (subject, predicate, object) triple"""
        return (self.subject, self.predicate, self.object)
    
    def to_text(self) -> str:
        """Convert to natural language"""
        return f"{self.subject} {self.predicate} {self.object}"


@dataclass
class KnowledgeQuery:
    """Query for knowledge"""
    query_id: str
    
    # Query components (optional - can match any)
    subject: Optional[str] = None
    predicate: Optional[str] = None
    object: Optional[Any] = None
    
    # Filters
    knowledge_type: Optional[KnowledgeType] = None
    source: Optional[KnowledgeSource] = None
    min_confidence: float = 0.0
    verified_only: bool = False
    
    # Context matching
    context_filter: Optional[Dict[str, Any]] = None
    tags_filter: Optional[Set[str]] = None
    
    def matches(self, entry: KnowledgeEntry) -> bool:
        """Check if entry matches query"""
        # Check subject
        if self.subject is not None and entry.subject != self.subject:
            return False
        
        # Check predicate
        if self.predicate is not None and entry.predicate != self.predicate:
            return False
        
        # Check object
        if self.object is not None and entry.object != self.object:
            return False
        
        # Check type
        if self.knowledge_type is not None and entry.knowledge_type != self.knowledge_type:
            return False
        
        # Check source
        if self.source is not None and entry.source != self.source:
            return False
        
        # Check confidence
        if entry.confidence < self.min_confidence:
            return False
        
        # Check verified
        if self.verified_only and not entry.verified:
            return False
        
        # Check context
        if self.context_filter:
            for key, value in self.context_filter.items():
                if entry.context.get(key) != value:
                    return False
        
        # Check tags
        if self.tags_filter:
            if not self.tags_filter.issubset(entry.tags):
                return False
        
        return True


class KnowledgeBase:
    """
    Knowledge base
    
    Stores and manages knowledge entries
    """
    
    def __init__(self, name: str = "default"):
        self.name = name
        
        # Storage
        self.entries: Dict[str, KnowledgeEntry] = {}
        
        # Indexes for fast lookup
        self.subject_index: Dict[str, Set[str]] = {}  # subject -> entry_ids
        self.predicate_index: Dict[str, Set[str]] = {}  # predicate -> entry_ids
        self.type_index: Dict[KnowledgeType, Set[str]] = {}  # type -> entry_ids
        
        # Statistics
        self.stats = {
            'total_entries': 0,
            'by_type': {},
            'by_source': {},
            'avg_confidence': 0.0
        }
    
    def add(self, entry: KnowledgeEntry) -> str:
        """Add knowledge entry"""
        entry_id = entry.entry_id
        
        # Store entry
        self.entries[entry_id] = entry
        
        # Update indexes
        if entry.subject not in self.subject_index:
            self.subject_index[entry.subject] = set()
        self.subject_index[entry.subject].add(entry_id)
        
        if entry.predicate not in self.predicate_index:
            self.predicate_index[entry.predicate] = set()
        self.predicate_index[entry.predicate].add(entry_id)
        
        if entry.knowledge_type not in self.type_index:
            self.type_index[entry.knowledge_type] = set()
        self.type_index[entry.knowledge_type].add(entry_id)
        
        # Update statistics
        self._update_stats(entry)
        
        return entry_id
    
    def get(self, entry_id: str) -> Optional[KnowledgeEntry]:
        """Get entry by ID"""
        return self.entries.get(entry_id)
    
    def query(self, query: KnowledgeQuery) -> List[KnowledgeEntry]:
        """Query knowledge base"""
        results = []
        
        # Use indexes if possible
        candidate_ids = None
        
        if query.subject is not None:
            candidate_ids = self.subject_index.get(query.subject, set())
        elif query.predicate is not None:
            candidate_ids = self.predicate_index.get(query.predicate, set())
        elif query.knowledge_type is not None:
            candidate_ids = self.type_index.get(query.knowledge_type, set())
        else:
            # Full scan
            candidate_ids = set(self.entries.keys())
        
        # Filter candidates
        for entry_id in candidate_ids:
            entry = self.entries[entry_id]
            if query.matches(entry):
                results.append(entry)
        
        # Sort by confidence
        results.sort(key=lambda e: e.confidence, reverse=True)
        
        return results
    
    def remove(self, entry_id: str) -> bool:
        """Remove entry"""
        if entry_id not in self.entries:
            return False
        
        entry = self.entries[entry_id]
        
        # Remove from indexes
        self.subject_index[entry.subject].discard(entry_id)
        self.predicate_index[entry.predicate].discard(entry_id)
        self.type_index[entry.knowledge_type].discard(entry_id)
        
        # Remove entry
        del self.entries[entry_id]
        
        # Update statistics
        self.stats['total_entries'] = len(self.entries)
        
        return True
    
    def update(self, entry_id: str, updates: Dict[str, Any]) -> bool:
        """Update entry"""
        if entry_id not in self.entries:
            return False
        
        entry = self.entries[entry_id]
        
        # Update fields
        for key, value in updates.items():
            if hasattr(entry, key):
                setattr(entry, key, value)
        
        entry.updated_at = datetime.now()
        
        return True
    
    def _update_stats(self, entry: KnowledgeEntry):
        """Update statistics"""
        self.stats['total_entries'] = len(self.entries)
        
        # By type
        type_key = entry.knowledge_type.value
        self.stats['by_type'][type_key] = (
            self.stats['by_type'].get(type_key, 0) + 1
        )
        
        # By source
        source_key = entry.source.value
        self.stats['by_source'][source_key] = (
            self.stats['by_source'].get(source_key, 0) + 1
        )
        
        # Average confidence
        n = self.stats['total_entries']
        prev_avg = self.stats['avg_confidence']
        self.stats['avg_confidence'] = (
            (prev_avg * (n - 1) + entry.confidence) / n
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        return self.stats.copy()


class KnowledgeRepresentationModule:
    """
    Main knowledge representation module
    
    Manages knowledge bases and provides reasoning
    """
    
    def __init__(self):
        # Knowledge bases
        self.knowledge_bases: Dict[str, KnowledgeBase] = {}
        self.default_kb = KnowledgeBase("default")
        self.knowledge_bases["default"] = self.default_kb
        
        # Statistics
        self.stats = {
            'total_knowledge_bases': 1,
            'total_entries': 0,
            'total_queries': 0
        }
    
    def create_knowledge_base(self, name: str) -> KnowledgeBase:
        """Create new knowledge base"""
        kb = KnowledgeBase(name)
        self.knowledge_bases[name] = kb
        
        self.stats['total_knowledge_bases'] = len(self.knowledge_bases)
        
        return kb
    
    def get_knowledge_base(self, name: str = "default") -> Optional[KnowledgeBase]:
        """Get knowledge base by name"""
        return self.knowledge_bases.get(name)
    
    def add_knowledge(
        self,
        subject: str,
        predicate: str,
        object: Any,
        kb_name: str = "default",
        **kwargs
    ) -> str:
        """Add knowledge to knowledge base"""
        kb = self.knowledge_bases.get(kb_name, self.default_kb)
        
        entry = KnowledgeEntry(
            entry_id=f"entry_{uuid.uuid4().hex[:8]}",
            subject=subject,
            predicate=predicate,
            object=object,
            **kwargs
        )
        
        entry_id = kb.add(entry)
        
        self.stats['total_entries'] += 1
        
        return entry_id
    
    def query_knowledge(
        self,
        query: KnowledgeQuery,
        kb_name: str = "default"
    ) -> List[KnowledgeEntry]:
        """Query knowledge base"""
        kb = self.knowledge_bases.get(kb_name, self.default_kb)
        
        results = kb.query(query)
        
        self.stats['total_queries'] += 1
        
        return results
    
    def infer_knowledge(
        self,
        entries: List[KnowledgeEntry]
    ) -> List[KnowledgeEntry]:
        """Infer new knowledge from existing entries"""
        inferred = []
        
        # Simple inference: if A->B and B->C, then A->C
        for entry1 in entries:
            for entry2 in entries:
                if (entry1.object == entry2.subject and 
                    entry1.predicate == entry2.predicate):
                    
                    # Infer transitive relation
                    new_entry = KnowledgeEntry(
                        entry_id=f"inferred_{uuid.uuid4().hex[:8]}",
                        subject=entry1.subject,
                        predicate=entry1.predicate,
                        object=entry2.object,
                        source=KnowledgeSource.INFERRED,
                        confidence=min(entry1.confidence, entry2.confidence),
                        supported_by=[entry1.entry_id, entry2.entry_id]
                    )
                    
                    inferred.append(new_entry)
        
        return inferred
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        return self.stats.copy()
