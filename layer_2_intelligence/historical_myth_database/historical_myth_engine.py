"""
Historical Myth Database (HMD) v1.0
Layer 2 Intelligence — M-304

Cultural drift event database for detecting narrative manipulation patterns.
Tracks 292 historical events (500 BC - 2026) documenting how dominant cultural
narratives have shifted, simplified, or mythologized historical reality.

Spec source: cultural_drift.md (69,274 lines, 2.5 MB)
Documentation: CULTURAL_DRIFT_COMPLETE_DATASET.md

Dataset Purpose:
- Retrospective moral laundering detection
- Timeline compression/expansion analysis
- Selective memory & omission identification
- Aestheticization of violence/power tracking
- Identity rebranding across eras
- Power-aligned narrative persistence
- Symbolic co-optation

Usage:
    hmd = HistoricalMythDatabase()
    
    # Query by era
    events = hmd.query_by_era(Era.ANCIENT)
    
    # Query by pattern features
    high_myth = hmd.query_by_pattern(mythologization_intensity__gte=0.85)
    
    # Find similar pattern
    similar = hmd.find_similar_patterns(event_id="EVENT_001", threshold=0.90)
    
    # Detect bias in narrative
    bias = hmd.detect_narrative_bias(nation="USA", time_range=(1945, 1991))
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Tuple, Set
from enum import Enum
import json
import math
from datetime import datetime


# ===========================================================================
# ENUMS & CONSTANTS
# ===========================================================================

class Era(Enum):
    """Historical era classification."""
    ANCIENT = "Ancient World (500 BC - 500 AD)"
    MEDIEVAL = "Medieval Era (500 - 1500 AD)"
    EARLY_MODERN = "Early Modern (1500 - 1800)"
    INDUSTRIAL = "Industrial Age (1800 - 1945)"
    COLD_WAR = "Cold War Era (1945 - 1991)"
    MODERN = "Modern Era (1991 - 2026)"


class DomainTag(Enum):
    """Cultural domain categories."""
    EDUCATION = "education"
    MEDIA = "media"
    FILM = "film"
    MUSIC = "music"
    POLITICS = "politics"
    ACADEMIA = "academia"
    RELIGION = "religion"
    ADVERTISING = "advertising"
    INTERNET_CULTURE = "internet_culture"
    MILITARY = "military"
    ECONOMICS = "economics"


class TimelineManipulation(Enum):
    """Types of timeline distortion."""
    COMPRESSION = "compression"
    EXPANSION = "expansion"
    DECONTEXTUALIZATION = "decontextualization"
    ANACHRONISTIC_VALUE_PROJECTION = "anachronistic_value_projection"


class CulturalChannel(Enum):
    """Channels for cultural narrative distribution."""
    SCHOOL_CURRICULA = "school_curricula"
    FILM_TV = "film_tv"
    MUSIC = "music"
    MEMORIALS = "memorials"
    HOLIDAYS = "holidays"
    INTERNET_MEMES = "internet_memes"
    INSTITUTIONAL_MESSAGING = "institutional_messaging"
    NATIONAL_MYTHOLOGY = "national_mythology"
    CORPORATE_BRANDING = "corporate_branding"


# ===========================================================================
# DATA MODELS
# ===========================================================================

@dataclass
class TimeWindow:
    """Temporal context for cultural drift analysis."""
    origin_period: str              # When event actually occurred (e.g., "480 BC")
    reframing_period: str           # When reinterpretation emerged
    modern_reference_period: str    # Hindsight clarification era
    
    def get_drift_duration_years(self) -> Optional[int]:
        """Calculate years between origin and reframing."""
        # Simple implementation - can be enhanced with date parsing
        return None


@dataclass
class GeographicContext:
    """Geographic/cultural context of event."""
    country: str
    region: str
    cultural_context: str


@dataclass
class HindsightArtifact:
    """Academic/archival evidence clarifying historical record."""
    artifact: str                   # Description of evidence source
    what_it_clarifies: List[str]    # What this evidence reveals


@dataclass
class PatternFeatures:
    """
    Quantified ML training features (0.0-1.0 scale).
    Higher values indicate stronger manifestation of pattern.
    """
    mythologization_intensity: float        # Degree of myth-building (0=fact, 1=pure myth)
    symbolic_overcompression: float         # Timeline/complexity compression
    timeline_distortion: float              # Temporal manipulation severity
    power_alignment_bias: float             # Alignment with dominant power narratives
    countercontext_visibility: float        # Visibility of contradicting evidence (0=hidden, 1=prominent)
    
    def __post_init__(self):
        """Validate all features are 0.0-1.0."""
        for field_name in ['mythologization_intensity', 'symbolic_overcompression',
                          'timeline_distortion', 'power_alignment_bias',
                          'countercontext_visibility']:
            value = getattr(self, field_name)
            if not (0.0 <= value <= 1.0):
                raise ValueError(f"{field_name} must be 0.0-1.0, got {value}")
    
    def similarity(self, other: 'PatternFeatures') -> float:
        """
        Compute cosine similarity with another pattern (0-1).
        Returns 1.0 for identical patterns, 0.0 for orthogonal.
        """
        # Convert to vectors
        v1 = [
            self.mythologization_intensity, self.symbolic_overcompression,
            self.timeline_distortion, self.power_alignment_bias,
            self.countercontext_visibility
        ]
        v2 = [
            other.mythologization_intensity, other.symbolic_overcompression,
            other.timeline_distortion, other.power_alignment_bias,
            other.countercontext_visibility
        ]
        
        # Cosine similarity
        dot_product = sum(a * b for a, b in zip(v1, v2))
        mag1 = math.sqrt(sum(a ** 2 for a in v1))
        mag2 = math.sqrt(sum(b ** 2 for b in v2))
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        return dot_product / (mag1 * mag2)


@dataclass
class NormalizedRepresentation:
    """Structured analysis of cultural drift for an event."""
    time_window: TimeWindow
    geo: GeographicContext
    domain_tags: List[DomainTag]
    dominant_cultural_framing: List[str]            # Simplified/mythologized versions
    elements_emphasized: List[str]                  # What popular narrative highlights
    elements_downplayed_or_omitted: List[str]       # What gets erased/minimized
    timeline_manipulations: List[TimelineManipulation]
    hindsight_baseline_artifacts: List[HindsightArtifact]
    cultural_distribution_channels: List[CulturalChannel]
    pattern_features_for_training: PatternFeatures


@dataclass
class CulturalDriftEvent:
    """
    Single historical event with cultural narrative analysis.
    
    Follows strict hindsight-only language (no intent attribution).
    Documents observable patterns in cultural transmission.
    """
    id: str                                 # Unique event ID (e.g., "EVENT_001")
    type: str                               # Always "cultural_drift_event"
    title: str                              # Neutral descriptive title
    raw_excerpt: str                        # Dominant cultural memory (simplified version)
    normalized_representation: NormalizedRepresentation
    notes: str                              # ML training explanation
    era: Era                                # Auto-classified era
    
    def __post_init__(self):
        """Validate event structure."""
        if self.type != "cultural_drift_event":
            raise ValueError(f"Event type must be 'cultural_drift_event', got '{self.type}'")
    
    def matches_filter(self, **kwargs) -> bool:
        """
        Check if event matches filter criteria.
        
        Supports:
        - era: Era enum
        - domain_tags__contains: DomainTag enum
        - mythologization_intensity__gte: float
        - power_alignment_bias__gte: float
        - country: str
        - timeline_manipulations__contains: TimelineManipulation enum
        """
        # Era filter
        if 'era' in kwargs and self.era != kwargs['era']:
            return False
        
        # Domain tags filter
        if 'domain_tags__contains' in kwargs:
            tag = kwargs['domain_tags__contains']
            if tag not in self.normalized_representation.domain_tags:
                return False
        
        # Pattern feature filters (gte = greater than or equal)
        features = self.normalized_representation.pattern_features_for_training
        if 'mythologization_intensity__gte' in kwargs:
            if features.mythologization_intensity < kwargs['mythologization_intensity__gte']:
                return False
        if 'power_alignment_bias__gte' in kwargs:
            if features.power_alignment_bias < kwargs['power_alignment_bias__gte']:
                return False
        if 'timeline_distortion__gte' in kwargs:
            if features.timeline_distortion < kwargs['timeline_distortion__gte']:
                return False
        if 'symbolic_overcompression__gte'in kwargs:
            if features.symbolic_overcompression < kwargs['symbolic_overcompression__gte']:
                return False
        
        # Geographic filter
        if 'country' in kwargs:
            if self.normalized_representation.geo.country != kwargs['country']:
                return False
        
        # Timeline manipulation filter
        if 'timeline_manipulations__contains' in kwargs:
            manip = kwargs['timeline_manipulations__contains']
            if manip not in self.normalized_representation.timeline_manipulations:
                return False
        
        return True
    
    def to_dict(self) -> dict:
        """Convert to JSON-serializable dictionary."""
        return {
            'id': self.id,
            'type': self.type,
            'title': self.title,
            'raw_excerpt': self.raw_excerpt,
            'normalized_representation': {
                'time_window': asdict(self.normalized_representation.time_window),
                'geo': asdict(self.normalized_representation.geo),
                'domain_tags': [t.value for t in self.normalized_representation.domain_tags],
                'dominant_cultural_framing': self.normalized_representation.dominant_cultural_framing,
                'elements_emphasized': self.normalized_representation.elements_emphasized,
                'elements_downplayed_or_omitted': self.normalized_representation.elements_downplayed_or_omitted,
                'timeline_manipulations': [m.value for m in self.normalized_representation.timeline_manipulations],
                'hindsight_baseline_artifacts': [
                    asdict(a) for a in self.normalized_representation.hindsight_baseline_artifacts
                ],
                'cultural_distribution_channels': [
                    c.value for c in self.normalized_representation.cultural_distribution_channels
                ],
                'pattern_features_for_training': asdict(
                    self.normalized_representation.pattern_features_for_training
                )
            },
            'notes': self.notes,
            'era': self.era.value
        }


# ===========================================================================
# DATABASE ENGINE
# ===========================================================================

class HistoricalMythDatabase:
    """
    Historical Myth Database (HMD) v1.0
    
    In-memory database of 292 cultural drift events from 500 BC to 2026.
    Supports pattern matching, similarity search, and narrative bias detection.
    """
    
    def __init__(self):
        """Initialize empty database (call load_events to populate)."""
        self.events: List[CulturalDriftEvent] = []
        self._index_by_id: Dict[str, CulturalDriftEvent] = {}
        self._index_by_era: Dict[Era, List[CulturalDriftEvent]] = {
            era: [] for era in Era
        }
        self._index_by_domain: Dict[DomainTag, List[CulturalDriftEvent]] = {
            tag: [] for tag in DomainTag
        }
    
    def add_event(self, event: CulturalDriftEvent) -> None:
        """Add event to database and update indexes."""
        self.events.append(event)
        self._index_by_id[event.id] = event
        self._index_by_era[event.era].append(event)
        for tag in event.normalized_representation.domain_tags:
            self._index_by_domain[tag].append(event)
    
    def load_events(self, events: List[CulturalDriftEvent]) -> None:
        """Bulk load events into database."""
        for event in events:
            self.add_event(event)
    
    def load_from_jsonl(self, filepath: str) -> None:
        """Load events from JSONL file."""
        # TODO: Implement JSONL parser
        raise NotImplementedError("JSONL loading not yet implemented")
    
    def get_event(self, event_id: str) -> Optional[CulturalDriftEvent]:
        """Retrieve event by ID."""
        return self._index_by_id.get(event_id)
    
    def query_by_era(self, era: Era) -> List[CulturalDriftEvent]:
        """Get all events in specific era."""
        return self._index_by_era[era].copy()
    
    def query_by_domain(self, domain: DomainTag) -> List[CulturalDriftEvent]:
        """Get all events categorized under domain tag."""
        return self._index_by_domain[domain].copy()
    
    def query_by_pattern(self, **kwargs) -> List[CulturalDriftEvent]:
        """
        Query events by pattern features.
        
        Examples:
            hmd.query_by_pattern(mythologization_intensity__gte=0.85)
            hmd.query_by_pattern(era=Era.MODERN, power_alignment_bias__gte=0.90)
            hmd.query_by_pattern(country="USA", timeline_distortion__gte=0.80)
        """
        return [event for event in self.events if event.matches_filter(**kwargs)]
    
    def find_similar_patterns(
        self,
        event_id: str,
        threshold: float = 0.85,
        limit: int = 10
    ) -> List[Tuple[CulturalDriftEvent, float]]:
        """
        Find events with similar pattern features (cosine similarity).
        
        Returns:
            List of (event, similarity_score) tuples, sorted by similarity descending.
        """
        reference_event = self.get_event(event_id)
        if not reference_event:
            return []
        
        reference_features = reference_event.normalized_representation.pattern_features_for_training
        
        similar = []
        for event in self.events:
            if event.id == event_id:
                continue  # Skip self
            
            features = event.normalized_representation.pattern_features_for_training
            similarity = reference_features.similarity(features)
            
            if similarity >= threshold:
                similar.append((event, similarity))
        
        # Sort by similarity descending
        similar.sort(key=lambda x: x[1], reverse=True)
        
        return similar[:limit]
    
    def detect_narrative_bias(
        self,
        nation: Optional[str] = None,
        time_range: Optional[Tuple[int, int]] = None,
        min_power_alignment: float = 0.75
    ) -> Dict:
        """
        Detect systematic narrative bias patterns.
        
        Args:
            nation: Filter by country (e.g., "USA", "UK", "France")
            time_range: (start_year, end_year) tuple
            min_power_alignment: Minimum power_alignment_bias threshold
        
        Returns:
            {
                'total_events': int,
                'high_bias_events': int,
                'avg_mythologization': float,
                'avg_power_alignment': float,
                'common_manipulations': List[str],
                'pattern_signature': PatternFeatures (average)
            }
        """
        # Filter events
        filtered = self.events
        if nation:
            filtered = [e for e in filtered if e.normalized_representation.geo.country == nation]
        # TODO: Add time_range parsing from time_window strings
        
        # Find high bias events
        high_bias = [
            e for e in filtered
            if e.normalized_representation.pattern_features_for_training.power_alignment_bias >= min_power_alignment
        ]
        
        if not filtered:
            return {
                'total_events': 0,
                'high_bias_events': 0,
                'avg_mythologization': 0.0,
                'avg_power_alignment': 0.0,
                'common_manipulations': [],
                'pattern_signature': None
            }
        
        # Compute averages
        total = len(filtered)
        avg_myth = sum(
            e.normalized_representation.pattern_features_for_training.mythologization_intensity
            for e in filtered
        ) / total
        
        avg_power = sum(
            e.normalized_representation.pattern_features_for_training.power_alignment_bias
            for e in filtered
        ) / total
        
        # Common timeline manipulations
        manipulation_counts = {}
        for event in filtered:
            for manip in event.normalized_representation.timeline_manipulations:
                manipulation_counts[manip.value] = manipulation_counts.get(manip.value, 0) + 1
        
        common_manipulations = sorted(
            manipulation_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        # Average pattern signature
        avg_pattern = PatternFeatures(
            mythologization_intensity=sum(
                e.normalized_representation.pattern_features_for_training.mythologization_intensity
                for e in filtered
            ) / total,
            symbolic_overcompression=sum(
                e.normalized_representation.pattern_features_for_training.symbolic_overcompression
                for e in filtered
            ) / total,
            timeline_distortion=sum(
                e.normalized_representation.pattern_features_for_training.timeline_distortion
                for e in filtered
            ) / total,
            power_alignment_bias=avg_power,
            countercontext_visibility=sum(
                e.normalized_representation.pattern_features_for_training.countercontext_visibility
                for e in filtered
            ) / total
        )
        
        return {
            'total_events': total,
            'high_bias_events': len(high_bias),
            'avg_mythologization': avg_myth,
            'avg_power_alignment': avg_power,
            'common_manipulations': [m[0] for m in common_manipulations],
            'pattern_signature': avg_pattern
        }
    
    def get_statistics(self) -> Dict:
        """Get database statistics."""
        if not self.events:
            return {'total_events': 0}
        
        # Era breakdown
        era_counts = {era.value: len(events) for era, events in self._index_by_era.items()}
        
        # Domain breakdown
        domain_counts = {tag.value: len(events) for tag, events in self._index_by_domain.items()}
        
        # Average pattern features
        total = len(self.events)
        avg_features = PatternFeatures(
            mythologization_intensity=sum(
                e.normalized_representation.pattern_features_for_training.mythologization_intensity
                for e in self.events
            ) / total,
            symbolic_overcompression=sum(
                e.normalized_representation.pattern_features_for_training.symbolic_overcompression
                for e in self.events
            ) / total,
            timeline_distortion=sum(
                e.normalized_representation.pattern_features_for_training.timeline_distortion
                for e in self.events
            ) / total,
            power_alignment_bias=sum(
                e.normalized_representation.pattern_features_for_training.power_alignment_bias
                for e in self.events
            ) / total,
            countercontext_visibility=sum(
                e.normalized_representation.pattern_features_for_training.countercontext_visibility
                for e in self.events
            ) / total
        )
        
        return {
            'total_events': total,
            'era_breakdown': era_counts,
            'domain_breakdown': domain_counts,
            'avg_pattern_features': asdict(avg_features),
            'time_span': "500 BC - 2026 AD"
        }
    
    def export_to_jsonl(self, filepath: str) -> None:
        """Export database to JSONL format."""
        with open(filepath, 'w', encoding='utf-8') as f:
            for event in self.events:
                json.dump(event.to_dict(), f, ensure_ascii=False)
                f.write('\n')


# ===========================================================================
# FACTORY & UTILITIES
# ===========================================================================

def create_historical_myth_database() -> HistoricalMythDatabase:
    """Create empty HMD instance."""
    return HistoricalMythDatabase()


def create_example_event() -> CulturalDriftEvent:
    """
    Create example event for testing/demonstration.
    
    Example: Thermopylae (480 BC) as Timeless Heroic Minimalism
    """
    return CulturalDriftEvent(
        id="EVENT_THERMOPYLAE_480BC",
        type="cultural_drift_event",
        title="Thermopylae (480 BC) as Timeless Heroic Minimalism",
        raw_excerpt="300 Spartans died for freedom against Persian tyranny",
        normalized_representation=NormalizedRepresentation(
            time_window=TimeWindow(
                origin_period="480 BC",
                reframing_period="Classical antiquity writings",
                modern_reference_period="20th-21st century (film, military culture)"
            ),
            geo=GeographicContext(
                country="Greece",
                region="Thermopylae pass",
                cultural_context="Classical Greek vs. Persian conflict"
            ),
            domain_tags=[DomainTag.FILM, DomainTag.MILITARY, DomainTag.EDUCATION],
            dominant_cultural_framing=[
                "300 Spartans died for freedom",
                "Last stand heroism against overwhelming odds",
                "Discipline and sacrifice > numbers"
            ],
            elements_emphasized=[
                "Spartan warrior culture",
                "Heroic sacrifice",
                "Western civilization defending freedom"
            ],
            elements_downplayed_or_omitted=[
                "Greek coalition (7,000+ soldiers total)",
                "Strategic retreat context",
                "Helot slave labor system underpinning Spartan society",
                "Persian army size exaggerated (modern est: 70,000-300,000 not millions)"
            ],
            timeline_manipulations=[
                TimelineManipulation.COMPRESSION,
                TimelineManipulation.DECONTEXTUALIZATION
            ],
            hindsight_baseline_artifacts=[
                HindsightArtifact(
                    artifact="Herodotus Histories (440 BC) + modern archaeology",
                    what_it_clarifies=[
                        "Greek coalition presence documented",
                        "Spartan society structure (helot slavery 7:1 ratio)",
                        "Revised Persian army estimates"
                    ]
                )
            ],
            cultural_distribution_channels=[
                CulturalChannel.FILM_TV,
                CulturalChannel.SCHOOL_CURRICULA,
                CulturalChannel.INSTITUTIONAL_MESSAGING
            ],
            pattern_features_for_training=PatternFeatures(
                mythologization_intensity=0.92,
                symbolic_overcompression=0.95,
                timeline_distortion=0.88,
                power_alignment_bias=0.85,
                countercontext_visibility=0.15
            )
        ),
        notes="Classic example of: single battle elevated over entire war context, " +
              "helot slavery erased from Spartan narrative, aestheticization of militarism",
        era=Era.ANCIENT
    )

