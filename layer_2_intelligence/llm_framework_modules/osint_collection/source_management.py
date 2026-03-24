"""
Source Management
=================

Source tracking and reliability management.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from collections import defaultdict


class SourceType(Enum):
    """Source types"""
    NEWS_MEDIA = "news_media"
    SOCIAL_MEDIA = "social_media"
    GOVERNMENT = "government"
    ACADEMIC = "academic"
    COMMERCIAL = "commercial"
    BLOG = "blog"
    FORUM = "forum"
    DATABASE = "database"
    API = "api"
    HUMAN = "human"
    UNKNOWN = "unknown"


@dataclass
class Source:
    """Intelligence source"""
    source_id: str
    source_type: SourceType
    name: str
    
    # Contact/location
    url: Optional[str] = None
    location: Optional[str] = None
    
    # Reliability
    reliability_rating: str = "F"  # NATO rating (A-F)
    credibility_score: float = 0.5  # 0.0 to 1.0
    
    # Track record
    total_items: int = 0
    verified_items: int = 0
    refuted_items: int = 0
    
    # Metadata
    first_seen: datetime = field(default_factory=datetime.now)
    last_active: datetime = field(default_factory=datetime.now)
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SourceMetrics:
    """Metrics for source evaluation"""
    source_id: str
    
    # Accuracy
    accuracy_rate: float = 0.0  # verified / (verified + refuted)
    
    # Timeliness
    avg_reporting_delay_hours: float = 0.0
    
    # Completeness
    completeness_score: float = 0.0  # How complete is information
    
    # Consistency
    consistency_score: float = 0.0  # Internal consistency
    
    # Coverage
    topics_covered: List[str] = field(default_factory=list)
    geographic_coverage: List[str] = field(default_factory=list)
    
    # Activity
    items_per_day: float = 0.0
    last_updated: datetime = field(default_factory=datetime.now)


class ReliabilityTracker:
    """
    Tracks and updates source reliability
    """
    
    def __init__(self):
        self.reliability_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    
    def record_outcome(
        self,
        source_id: str,
        outcome: str,  # 'verified', 'refuted', 'uncertain'
        item_id: str
    ):
        """Record verification outcome for source"""
        record = {
            'outcome': outcome,
            'item_id': item_id,
            'timestamp': datetime.now()
        }
        
        self.reliability_history[source_id].append(record)
    
    def calculate_reliability_rating(
        self,
        source_id: str
    ) -> str:
        """
        Calculate NATO reliability rating (A-F)
        
        A = Completely reliable
        B = Usually reliable
        C = Fairly reliable
        D = Not usually reliable
        E = Unreliable
        F = Reliability cannot be judged
        """
        if source_id not in self.reliability_history:
            return "F"
        
        history = self.reliability_history[source_id]
        
        if len(history) < 3:
            return "F"  # Insufficient data
        
        # Calculate accuracy
        verified = sum(1 for r in history if r['outcome'] == 'verified')
        refuted = sum(1 for r in history if r['outcome'] == 'refuted')
        total = verified + refuted
        
        if total == 0:
            return "F"
        
        accuracy = verified / total
        
        # Map to NATO rating
        if accuracy >= 0.95:
            return "A"
        elif accuracy >= 0.85:
            return "B"
        elif accuracy >= 0.70:
            return "C"
        elif accuracy >= 0.50:
            return "D"
        else:
            return "E"
    
    def get_credibility_score(
        self,
        source_id: str
    ) -> float:
        """
        Calculate credibility score (0.0 to 1.0)
        
        Considers:
        - Accuracy rate
        - Consistency
        - Volume of data
        """
        if source_id not in self.reliability_history:
            return 0.5  # Default neutral
        
        history = self.reliability_history[source_id]
        
        # Accuracy component
        verified = sum(1 for r in history if r['outcome'] == 'verified')
        refuted = sum(1 for r in history if r['outcome'] == 'refuted')
        total = verified + refuted
        
        if total == 0:
            accuracy = 0.5
        else:
            accuracy = verified / total
        
        # Volume bonus (more data = more confidence, up to a point)
        volume_factor = min(1.0, len(history) / 50)
        
        # Combine
        score = (accuracy * 0.8) + (volume_factor * 0.2)
        
        return score
    
    def get_trend(
        self,
        source_id: str,
        window_size: int = 10
    ) -> str:
        """
        Get reliability trend
        
        Returns 'improving', 'declining', or 'stable'
        """
        if source_id not in self.reliability_history:
            return 'stable'
        
        history = self.reliability_history[source_id]
        
        if len(history) < window_size * 2:
            return 'stable'
        
        # Compare recent window to older window
        recent = history[-window_size:]
        older = history[-window_size*2:-window_size]
        
        recent_accuracy = sum(1 for r in recent if r['outcome'] == 'verified') / len(recent)
        older_accuracy = sum(1 for r in older if r['outcome'] == 'verified') / len(older)
        
        if recent_accuracy > older_accuracy + 0.1:
            return 'improving'
        elif recent_accuracy < older_accuracy - 0.1:
            return 'declining'
        else:
            return 'stable'


class SourceRanker:
    """
    Ranks sources by quality and reliability
    """
    
    def __init__(self):
        self.ranking_criteria = {
            'accuracy': 0.4,
            'timeliness': 0.2,
            'completeness': 0.2,
            'consistency': 0.1,
            'volume': 0.1
        }
    
    def rank_sources(
        self,
        sources: List[Source],
        metrics: Dict[str, SourceMetrics]
    ) -> List[Tuple[str, float]]:
        """
        Rank sources by quality
        
        Returns list of (source_id, score) tuples sorted by score
        """
        scored_sources = []
        
        for source in sources:
            source_metrics = metrics.get(source.source_id)
            
            if not source_metrics:
                score = 0.0
            else:
                score = self._calculate_score(source, source_metrics)
            
            scored_sources.append((source.source_id, score))
        
        # Sort by score (descending)
        scored_sources.sort(key=lambda x: x[1], reverse=True)
        
        return scored_sources
    
    def _calculate_score(
        self,
        source: Source,
        metrics: SourceMetrics
    ) -> float:
        """Calculate weighted quality score"""
        score = 0.0
        
        # Accuracy
        score += metrics.accuracy_rate * self.ranking_criteria['accuracy']
        
        # Timeliness (lower delay = better)
        timeliness = max(0, 1.0 - (metrics.avg_reporting_delay_hours / 24))
        score += timeliness * self.ranking_criteria['timeliness']
        
        # Completeness
        score += metrics.completeness_score * self.ranking_criteria['completeness']
        
        # Consistency
        score += metrics.consistency_score * self.ranking_criteria['consistency']
        
        # Volume (normalized)
        volume_score = min(1.0, metrics.items_per_day / 10)
        score += volume_score * self.ranking_criteria['volume']
        
        return score


class SourceManager:
    """
    Source Management Engine
    
    Manages intelligence sources and their reliability
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Sources
        self.sources: Dict[str, Source] = {}
        
        # Metrics
        self.metrics: Dict[str, SourceMetrics] = {}
        
        # Components
        self.reliability_tracker = ReliabilityTracker()
        self.source_ranker = SourceRanker()
    
    def add_source(
        self,
        source_id: str,
        source_type: SourceType,
        name: str,
        url: Optional[str] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Source:
        """Add or update source"""
        if source_id in self.sources:
            # Update existing
            source = self.sources[source_id]
            source.last_active = datetime.now()
        else:
            # Create new
            source = Source(
                source_id=source_id,
                source_type=source_type,
                name=name,
                url=url,
                tags=tags or [],
                metadata=metadata or {}
            )
            self.sources[source_id] = source
            
            # Initialize metrics
            self.metrics[source_id] = SourceMetrics(source_id=source_id)
        
        return source
    
    def record_intelligence_item(
        self,
        source_id: str,
        outcome: str  # 'verified', 'refuted', 'pending'
    ):
        """Record intelligence item from source"""
        if source_id not in self.sources:
            raise ValueError(f"Source {source_id} not found")
        
        source = self.sources[source_id]
        source.total_items += 1
        
        if outcome == 'verified':
            source.verified_items += 1
        elif outcome == 'refuted':
            source.refuted_items += 1
        
        source.last_active = datetime.now()
        
        # Update reliability
        self.reliability_tracker.record_outcome(
            source_id,
            outcome,
            f"item-{source.total_items}"
        )
        
        # Update ratings
        source.reliability_rating = self.reliability_tracker.calculate_reliability_rating(source_id)
        source.credibility_score = self.reliability_tracker.get_credibility_score(source_id)
        
        # Update metrics
        self._update_metrics(source_id)
    
    def get_source(self, source_id: str) -> Optional[Source]:
        """Get source by ID"""
        return self.sources.get(source_id)
    
    def get_top_sources(
        self,
        limit: int = 10,
        source_type: Optional[SourceType] = None
    ) -> List[Source]:
        """Get top-ranked sources"""
        sources = list(self.sources.values())
        
        # Filter by type if specified
        if source_type:
            sources = [s for s in sources if s.source_type == source_type]
        
        # Rank sources
        ranked = self.source_ranker.rank_sources(sources, self.metrics)
        
        # Get top N
        top_ids = [source_id for source_id, score in ranked[:limit]]
        
        return [self.sources[sid] for sid in top_ids if sid in self.sources]
    
    def get_source_metrics(self, source_id: str) -> Optional[SourceMetrics]:
        """Get metrics for source"""
        return self.metrics.get(source_id)
    
    def get_reliability_trend(self, source_id: str) -> str:
        """Get reliability trend for source"""
        return self.reliability_tracker.get_trend(source_id)
    
    def _update_metrics(self, source_id: str):
        """Update metrics for source"""
        if source_id not in self.sources or source_id not in self.metrics:
            return
        
        source = self.sources[source_id]
        metrics = self.metrics[source_id]
        
        # Accuracy rate
        total = source.verified_items + source.refuted_items
        if total > 0:
            metrics.accuracy_rate = source.verified_items / total
        
        # Update timestamp
        metrics.last_updated = datetime.now()
    
    def generate_source_report(
        self,
        source_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive source report"""
        source = self.get_source(source_id)
        
        if not source:
            return {'error': 'Source not found'}
        
        metrics = self.get_source_metrics(source_id)
        trend = self.get_reliability_trend(source_id)
        
        return {
            'source_id': source.source_id,
            'name': source.name,
            'type': source.source_type.value,
            'url': source.url,
            'reliability': {
                'rating': source.reliability_rating,
                'credibility_score': source.credibility_score,
                'trend': trend
            },
            'track_record': {
                'total_items': source.total_items,
                'verified': source.verified_items,
                'refuted': source.refuted_items,
                'accuracy_rate': metrics.accuracy_rate if metrics else 0.0
            },
            'activity': {
                'first_seen': source.first_seen,
                'last_active': source.last_active
            },
            'tags': source.tags
        }
