"""
ONIS (OSINT Network Intelligence System) v1.0 — Data Models
=============================================================

Core primitives for evidence-based network intelligence extraction.

Pattern-first, proof-weighted analysis of high-profile elite networks.
Zero speculation, zero emotional framing, zero conspiracy assumptions.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMERATIONS
# ============================================================================

class EntityType(Enum):
    """Entity classification types."""
    PERSON = "person"
    ORGANIZATION = "organization"
    SHELL_COMPANY = "shell_company"
    LOCATION = "location"
    PROPERTY = "property"
    AIRCRAFT = "aircraft"
    FINANCIAL_INSTRUMENT = "financial_instrument"
    COMMUNICATION_MEDIUM = "communication_medium"


class EntityCategory(Enum):
    """Person category classifications (from dataset)."""
    PERPETRATOR = "perpetrator"
    ENABLER = "enabler"
    VICTIM = "victim"
    ASSOCIATE = "associate"
    BUSINESS = "business"
    CELEBRITY = "celebrity"
    ACADEMIC = "academic"
    POLITICIAN = "politician"
    LEGAL = "legal"
    SOCIALITE = "socialite"
    STAFF = "staff"
    ROYALTY = "royalty"
    FINANCIAL = "financial"
    INTELLIGENCE = "intelligence"
    MEDIA = "media"
    OTHER = "other"


class RelationshipType(Enum):
    """Relationship types between entities."""
    TRAVELED_WITH = "traveled_with"
    ASSOCIATED_WITH = "associated_with"
    COMMUNICATED_WITH = "communicated_with"
    OWNED_BY = "owned_by"
    EMPLOYED_BY = "employed_by"
    REPRESENTED_BY = "represented_by"
    PAID_BY = "paid_by"
    RECRUITED_BY = "recruited_by"
    RELATED_TO = "related_to"
    VICTIM_OF = "victim_of"
    CONTROLS = "controls"
    FUNDS = "funds"
    INFLUENCES = "influences"


class CommunicationType(Enum):
    """Communication medium types."""
    EMAIL = "email"
    PHONE = "phone"
    MEETING = "meeting"
    DOCUMENT = "document"
    TRAVEL = "travel"
    FINANCIAL_TRANSFER = "financial_transfer"


class PatternType(Enum):
    """Behavioral pattern classifications."""
    SCHEDULING = "scheduling"
    TRAVEL = "travel"
    SOCIAL_CLUSTERING = "social_clustering"
    COMMUNICATION_TIMING = "communication_timing"
    ACCESS_CONTROL = "access_control"
    GEOGRAPHICAL = "geographical"
    TEMPORAL = "temporal"


class SystemType(Enum):
    """Operational system classifications."""
    FINANCIAL_ROUTING = "financial_routing"
    SOCIAL_ACCESS_NETWORK = "social_access_network"
    GATEKEEPING_MECHANISM = "gatekeeping_mechanism"
    INSTITUTIONAL_SHIELDING = "institutional_shielding"
    LEGAL_PR_CONTAINMENT = "legal_pr_containment"
    COMMUNICATION_NETWORK = "communication_network"


class TacticType(Enum):
    """Repeatable tactic classifications."""
    REPUTATION_SHIELDING = "reputation_shielding"
    NARRATIVE_MANAGEMENT = "narrative_management"
    ACCESS_BROKERING = "access_brokering"
    INSTITUTIONAL_LEVERAGE = "institutional_leverage"
    FINANCIAL_OBFUSCATION = "financial_obfuscation"
    LEGAL_MANEUVERING = "legal_maneuvering"


class ConfidenceLevel(Enum):
    """Evidence confidence levels."""
    LOW = "low"           # Might be a pattern, insufficient evidence
    MEDIUM = "medium"     # Probably a pattern, contextual support
    HIGH = "high"         # Definitely a pattern, strong evidence


# ============================================================================
# CORE ENTITY MODELS
# ============================================================================

@dataclass
class Entity:
    """
    A network entity with metadata and aliases.
    
    Attributes:
        id: Unique identifier
        name: Primary name
        entity_type: EntityType classification
        category: Optional EntityCategory (persons only)
        aliases: Alternative names/identifiers
        document_count: Number of documents mentioning entity
        metadata: Flexible metadata dict (occupation, legal_status, etc.)
        source_datasets: Which datasets entity appears in
    """
    id: int
    name: str
    entity_type: EntityType
    category: Optional[EntityCategory] = None
    aliases: List[str] = field(default_factory=list)
    document_count: int = 0
    metadata: Dict = field(default_factory=dict)
    source_datasets: Set[str] = field(default_factory=set)
    
    def add_alias(self, alias: str) -> None:
        """Add an alias if not already present."""
        if alias not in self.aliases and alias != self.name:
            self.aliases.append(alias)
    
    def get_all_identifiers(self) -> List[str]:
        """Return name + all aliases."""
        return [self.name] + self.aliases


@dataclass
class Relationship:
    """
    A weighted relationship between two entities with temporal bounds.
    
    Attributes:
        source_id: Source entity ID
        target_id: Target entity ID
        rel_type: RelationshipType
        weight: Relationship strength/frequency (0-100 or count)
        date_first: First observed date
        date_last: Last observed date
        evidence: List of EFTA numbers supporting relationship
        metadata: Additional context (email_count, travel_count, etc.)
        confidence: Evidence confidence level
    """
    source_id: int
    target_id: int
    rel_type: RelationshipType
    weight: float = 1.0
    date_first: Optional[datetime] = None
    date_last: Optional[datetime] = None
    evidence: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
    
    def add_evidence(self, efta_number: str) -> None:
        """Add an EFTA document reference."""
        if efta_number not in self.evidence:
            self.evidence.append(efta_number)
    
    def get_evidence_count(self) -> int:
        """Return number of supporting documents."""
        return len(self.evidence)


@dataclass
class Communication:
    """
    A communication event with context.
    
    Attributes:
        comm_id: Unique identifier
        entity_ids: Entities involved
        comm_type: CommunicationType
        timestamp: When communication occurred
        content_summary: Brief description (NOT full content)
        context: Contextual metadata
        evidence: EFTA references
        confidence: Evidence quality
    """
    comm_id: str
    entity_ids: List[int]
    comm_type: CommunicationType
    timestamp: Optional[datetime] = None
    content_summary: str = ""
    context: Dict = field(default_factory=dict)
    evidence: List[str] = field(default_factory=list)
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM


# ============================================================================
# PATTERN & STRUCTURE MODELS
# ============================================================================

@dataclass
class BehavioralPattern:
    """
    An observed behavioral pattern with repeatability evidence.
    
    Attributes:
        pattern_id: Unique identifier
        pattern_type: PatternType classification
        name: Short descriptive name
        description: What the pattern is
        entities: Entities exhibiting pattern
        evidence: Supporting EFTA documents
        repeatability: How often pattern recurs (count or frequency)
        temporal_bounds: (start_date, end_date) if applicable
        confidence: Pattern strength
    """
    pattern_id: str
    pattern_type: PatternType
    name: str
    description: str
    entities: List[int] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    repeatability: int = 0
    temporal_bounds: Optional[tuple] = None
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
    
    def add_observation(self, efta_number: str) -> None:
        """Record an observation of this pattern."""
        if efta_number not in self.evidence:
            self.evidence.append(efta_number)
            self.repeatability += 1


@dataclass
class FinancialFlow:
    """
    A financial transaction or flow path.
    
    Attributes:
        flow_id: Unique identifier
        source_id: Sending entity
        target_id: Receiving entity
        amount: Transaction amount (if known)
        currency: Currency code
        date: Transaction date
        intermediaries: Entities in the flow path
        purpose: Stated purpose
        evidence: Supporting documents
        confidence: Evidence quality
    """
    flow_id: str
    source_id: int
    target_id: int
    amount: Optional[float] = None
    currency: str = "USD"
    date: Optional[datetime] = None
    intermediaries: List[int] = field(default_factory=list)
    purpose: str = ""
    evidence: List[str] = field(default_factory=list)
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM


@dataclass
class TacticMechanism:
    """
    A repeatable tactic or operational mechanism.
    
    Attributes:
        tactic_id: Unique identifier
        tactic_type: TacticType classification
        name: Tactic name
        description: What it is
        how_it_works: Mechanism description
        observed_locations: Where observed (EFTA numbers)
        entities: Entities employing tactic
        effectiveness_score: Estimated effectiveness (0-100)
        confidence: Evidence quality
    """
    tactic_id: str
    tactic_type: TacticType
    name: str
    description: str
    how_it_works: str
    observed_locations: List[str] = field(default_factory=list)
    entities: List[int] = field(default_factory=list)
    effectiveness_score: float = 0.0
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM


@dataclass
class SystemStructure:
    """
    An operational system structure.
    
    Attributes:
        system_id: Unique identifier
        system_type: SystemType classification
        name: System name
        description: What it is
        components: Component entities/mechanisms
        inputs: What enters the system
        outputs: What exits the system
        evidence: Supporting documents
        confidence: Structure verification level
    """
    system_id: str
    system_type: SystemType
    name: str
    description: str
    components: List = field(default_factory=list)
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM


@dataclass
class LanguagePattern:
    """
    A recurring language pattern or coded communication.
    
    Attributes:
        term: The term or phrase
        contextual_meaning: Inferred meaning (if supported by evidence)
        frequency: Occurrence count
        contexts: Where/how it appears
        ambiguity_level: How ambiguous the term is (0-100)
        confidence: Confidence in interpretation
    """
    term: str
    contextual_meaning: str = ""
    frequency: int = 0
    contexts: List[str] = field(default_factory=list)
    ambiguity_level: float = 50.0
    confidence: ConfidenceLevel = ConfidenceLevel.LOW


# ============================================================================
# ANALYSIS RESULT
# ============================================================================

@dataclass
class AnalysisResult:
    """
    Complete ONIS analysis result across all 7 phases.
    
    Attributes:
        entities: All extracted entities
        relationships: All relationships
        communications: All communications
        entity_network: Network cluster analysis
        systems: Identified operational systems
        language_patterns: Communication patterns
        behaviors: Behavioral patterns
        financial_flows: Financial transaction flows
        tactics: Tactical mechanisms
        synthesis: System synthesis summary
        confidence_gaps: Areas of uncertainty
        generated_at: Analysis timestamp
    """
    entities: List[Entity] = field(default_factory=list)
    relationships: List[Relationship] = field(default_factory=list)
    communications: List[Communication] = field(default_factory=list)
    entity_network: Dict = field(default_factory=dict)
    systems: List[SystemStructure] = field(default_factory=list)
    language_patterns: List[LanguagePattern] = field(default_factory=list)
    behaviors: List[BehavioralPattern] = field(default_factory=list)
    financial_flows: List[FinancialFlow] = field(default_factory=list)
    tactics: List[TacticMechanism] = field(default_factory=list)
    synthesis: Dict = field(default_factory=dict)
    confidence_gaps: List[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.now)
    
    def summary(self) -> str:
        """Generate a summary of analysis results."""
        return (
            f"ONIS Analysis Result ({self.generated_at.strftime('%Y-%m-%d %H:%M')})\n"
            f"  Entities: {len(self.entities)}\n"
            f"  Relationships: {len(self.relationships)}\n"
            f"  Communications: {len(self.communications)}\n"
            f"  Systems: {len(self.systems)}\n"
            f"  Language Patterns: {len(self.language_patterns)}\n"
            f"  Behavioral Patterns: {len(self.behaviors)}\n"
            f"  Financial Flows: {len(self.financial_flows)}\n"
            f"  Tactics: {len(self.tactics)}\n"
            f"  Confidence Gaps: {len(self.confidence_gaps)}"
        )
    
    def get_high_confidence_findings(self) -> Dict:
        """Filter for HIGH confidence findings only."""
        return {
            "relationships": [r for r in self.relationships if r.confidence == ConfidenceLevel.HIGH],
            "behaviors": [b for b in self.behaviors if b.confidence == ConfidenceLevel.HIGH],
            "financial_flows": [f for f in self.financial_flows if f.confidence == ConfidenceLevel.HIGH],
            "tactics": [t for t in self.tactics if t.confidence == ConfidenceLevel.HIGH],
            "systems": [s for s in self.systems if s.confidence == ConfidenceLevel.HIGH]
        }
