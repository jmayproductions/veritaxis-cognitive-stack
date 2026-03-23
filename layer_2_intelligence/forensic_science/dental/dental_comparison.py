"""
Dental Comparison
=================

Automated dental record comparison and database searching.

Features:
- Fast similarity scoring
- Feature weighting (distinctive features prioritized)
- Batch database comparison
- Candidate ranking
- Pre-filtering optimization

Usage:
    from core.intelligence.forensics.dental import DentalComparisonEngine

    engine = DentalComparisonEngine()
    engine.add_records(antemortem_database)
    
    candidates = engine.find_matches(
        postmortem_record,
        top_n=10,
        min_similarity=0.3
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    from ...base_module import BaseModule
    from .dental_identification import (
        DentalRecord,
        ToothChart,
        DentalFeature,
        RestorationTy,
        ToothStatus,
        DentalAbnormality,
        ToothSurface,
    )
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    # Mock for standalone testing
    from dental_identification import (
        DentalRecord,
        ToothChart,
        DentalFeature,
        RestorationTy,
        ToothStatus,
        DentalAbnormality,
        ToothSurface,
    )


class FeatureWeight(Enum):
    """Weights for different dental features."""
    DISTINCTIVE = 5.0  # Unusual features (extra teeth, unique abnormalities)
    RESTORATION = 3.0  # Dental work
    ABNORMALITY = 2.5  # Pathology, malformations
    MISSING = 2.0  # Missing teeth (antemortem)
    PRESENT = 1.0  # Normal present teeth
    UNKNOWN = 0.5  # Uncertain status


class MatchQuality(Enum):
    """Quality of match for ranking."""
    EXCELLENT = "excellent"  # >80% similarity
    GOOD = "good"  # 60-80%
    FAIR = "fair"  # 40-60%
    POOR = "poor"  # 20-40%
    MINIMAL = "minimal"  # <20%


@dataclass
class ComparisonScore:
    """Similarity score breakdown."""
    total_score: float  # Weighted similarity (0-1)
    
    # Component scores
    tooth_presence_score: float
    restoration_score: float
    abnormality_score: float
    distinctive_score: float
    
    # Counts
    matching_features: int
    total_features: int
    
    # Penalties
    discordance_penalty: float
    
    def __lt__(self, other: ComparisonScore) -> bool:
        return self.total_score < other.total_score


@dataclass
class MatchCriteria:
    """Criteria for filtering/ranking matches."""
    min_similarity: float = 0.3
    max_discordances: int = 3
    min_matching_features: int = 4
    require_distinctive: bool = False


@dataclass
class RecordPair:
    """Pair of records being compared."""
    query_record: DentalRecord
    candidate_record: DentalRecord
    
    score: ComparisonScore
    match_quality: MatchQuality
    
    concordant_features: List[str]
    discordant_features: List[str]
    
    rank: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ComparisonResult:
    """Result of database search."""
    query_id: str
    total_candidates: int
    
    matches: List[RecordPair]
    
    search_criteria: MatchCriteria
    processing_time: float  # seconds
    
    timestamp: datetime = field(default_factory=datetime.utcnow)


class DentalComparisonEngine(BaseModule):
    """
    Automated dental record comparison engine.
    
    Performs fast similarity-based searching across large
    antemortem databases to identify potential matches for
    unknown postmortem records.
    
    Workflow:
    1. Pre-filter by basic criteria (tooth count, restorations)
    2. Calculate weighted similarity scores
    3. Rank candidates by similarity
    4. Return top N candidates for detailed examination
    
    The engine does NOT make final identifications - it identifies
    promising candidates for forensic odontologist review.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Database of antemortem records
        self.database: Dict[str, DentalRecord] = {}
        
        # Index for fast pre-filtering
        self._tooth_count_index: Dict[int, Set[str]] = {}
        self._restoration_index: Dict[str, Set[str]] = {}
        
        # Search history
        self.searches: List[ComparisonResult] = []
        
        # Statistics
        self.total_searches: int = 0
        self.total_comparisons: int = 0

    def add_record(self, record: DentalRecord) -> None:
        """Add antemortem record to database."""
        self.database[record.record_id] = record
        
        # Update indices
        tooth_count = self._count_present_teeth(record.dental_chart)
        if tooth_count not in self._tooth_count_index:
            self._tooth_count_index[tooth_count] = set()
        self._tooth_count_index[tooth_count].add(record.record_id)
        
        # Index by restorations
        for feature in record.dental_chart.features:
            if feature.restoration_type:
                rest_key = feature.restoration_type.value
                if rest_key not in self._restoration_index:
                    self._restoration_index[rest_key] = set()
                self._restoration_index[rest_key].add(record.record_id)

    def add_records(self, records: List[DentalRecord]) -> None:
        """Add multiple records to database."""
        for record in records:
            self.add_record(record)

    def find_matches(
        self,
        query_record: DentalRecord,
        top_n: int = 10,
        criteria: Optional[MatchCriteria] = None,
    ) -> ComparisonResult:
        """
        Find potential matches for query record in database.
        
        Args:
            query_record: Postmortem dental record to search for
            top_n: Number of top candidates to return
            criteria: Match filtering criteria
        """
        import time
        start_time = time.time()
        
        self.total_searches += 1
        criteria = criteria or MatchCriteria()
        
        # Pre-filter candidates
        candidates = self._prefilter_candidates(query_record, criteria)
        
        # Compare query to each candidate
        pairs = []
        for candidate_id in candidates:
            candidate = self.database[candidate_id]
            
            pair = self._compare_records(query_record, candidate, criteria)
            
            if pair and pair.score.total_score >= criteria.min_similarity:
                pairs.append(pair)
            
            self.total_comparisons += 1
        
        # Sort by score
        pairs.sort(key=lambda p: p.score, reverse=True)
        
        # Rank top matches
        for i, pair in enumerate(pairs[:top_n], 1):
            pair.rank = i
        
        processing_time = time.time() - start_time
        
        result = ComparisonResult(
            query_id=query_record.record_id,
            total_candidates=len(candidates),
            matches=pairs[:top_n],
            search_criteria=criteria,
            processing_time=processing_time,
        )
        
        self.searches.append(result)
        
        return result

    def _prefilter_candidates(
        self,
        query: DentalRecord,
        criteria: MatchCriteria,
    ) -> List[str]:
        """Pre-filter candidates for efficiency."""
        # Count present teeth in query
        query_teeth = self._count_present_teeth(query.dental_chart)
        
        # Allow ±5 teeth difference
        candidates = set()
        for tooth_count in range(max(0, query_teeth - 5), query_teeth + 6):
            if tooth_count in self._tooth_count_index:
                candidates.update(self._tooth_count_index[tooth_count])
        
        # If no candidates from tooth count, include all
        if not candidates:
            candidates = set(self.database.keys())
        
        return list(candidates)

    def _compare_records(
        self,
        query: DentalRecord,
        candidate: DentalRecord,
        criteria: MatchCriteria,
    ) -> Optional[RecordPair]:
        """Compare two dental records."""
        # Extract features
        query_features = self._extract_features(query.dental_chart)
        candidate_features = self._extract_features(candidate.dental_chart)
        
        # Find concordances and discordances
        concordant, discordant = self._find_concordances(
            query_features,
            candidate_features
        )
        
        # Check hard criteria
        if len(discordant) > criteria.max_discordances:
            return None
        
        if len(concordant) < criteria.min_matching_features:
            return None
        
        # Calculate score
        score = self._calculate_score(
            query_features,
            candidate_features,
            concordant,
            discordant,
        )
        
        # Determine match quality
        quality = self._classify_match_quality(score.total_score)
        
        return RecordPair(
            query_record=query,
            candidate_record=candidate,
            score=score,
            match_quality=quality,
            concordant_features=[f"{t}:{ft}" for t, ft in concordant],
            discordant_features=[f"{t}:{fq} vs {fc}" for t, fq, fc in discordant],
        )

    def _extract_features(
        self,
        chart: ToothChart,
    ) -> Dict[int, Set[str]]:
        """Extract searchable features from tooth chart."""
        features = {}
        
        for tooth_num in range(11, 49):
            if tooth_num % 10 == 0 or tooth_num % 10 > 8:
                continue
            
            tooth_features = set()
            
            # Tooth status
            status = chart.teeth_status.get(tooth_num, ToothStatus.PRESENT)
            tooth_features.add(f"status:{status.value}")
            
            # Find features for this tooth
            for feature in chart.features:
                if feature.tooth_number == tooth_num:
                    if feature.restoration_type:
                        tooth_features.add(f"rest:{feature.restoration_type.value}")
                        if feature.surfaces:
                            surf_str = "".join(s.value[0].upper() for s in feature.surfaces)
                            tooth_features.add(f"surf:{surf_str}")
                    
                    if feature.abnormality_type:
                        tooth_features.add(f"abnorm:{feature.abnormality_type.value}")
            
            features[tooth_num] = tooth_features
        
        return features

    def _find_concordances(
        self,
        query_features: Dict[int, Set[str]],
        candidate_features: Dict[int, Set[str]],
    ) -> Tuple[List[Tuple[int, str]], List[Tuple[int, str, str]]]:
        """Find matching and conflicting features."""
        concordant = []
        discordant = []
        
        all_teeth = set(query_features.keys()) | set(candidate_features.keys())
        
        for tooth in all_teeth:
            q_feats = query_features.get(tooth, set())
            c_feats = candidate_features.get(tooth, set())
            
            # Matching features
            matches = q_feats & c_feats
            for feat in matches:
                concordant.append((tooth, feat))
            
            # Conflicting features (both have info but different)
            q_only = q_feats - c_feats
            c_only = c_feats - q_feats
            
            # Check for conflicts in same category
            for q_feat in q_only:
                q_category = q_feat.split(":")[0]
                for c_feat in c_only:
                    c_category = c_feat.split(":")[0]
                    if q_category == c_category:
                        discordant.append((tooth, q_feat, c_feat))
        
        return concordant, discordant

    def _calculate_score(
        self,
        query_features: Dict[int, Set[str]],
        candidate_features: Dict[int, Set[str]],
        concordant: List[Tuple[int, str]],
        discordant: List[Tuple[int, str, str]],
    ) -> ComparisonScore:
        """Calculate weighted similarity score."""
        # Component scores
        tooth_score = 0.0
        rest_score = 0.0
        abnorm_score = 0.0
        distinct_score = 0.0
        
        total_weight = 0.0
        matching_weight = 0.0
        
        # Score concordant features
        for tooth, feature in concordant:
            weight = self._get_feature_weight(feature)
            matching_weight += weight
            total_weight += weight
            
            if "rest:" in feature:
                rest_score += weight
            elif "abnorm:" in feature:
                abnorm_score += weight
            elif "status:missing" in feature or "status:impacted" in feature:
                distinct_score += weight
            else:
                tooth_score += weight
        
        # Add unmatched features to total
        all_teeth = set(query_features.keys()) | set(candidate_features.keys())
        for tooth in all_teeth:
            q_feats = query_features.get(tooth, set())
            c_feats = candidate_features.get(tooth, set())
            
            all_feats = q_feats | c_feats
            for feat in all_feats:
                if (tooth, feat) not in concordant:
                    weight = self._get_feature_weight(feat)
                    total_weight += weight
        
        # Discordance penalty
        penalty = len(discordant) * 0.15
        
        # Calculate total score
        if total_weight > 0:
            similarity = matching_weight / total_weight
            total_score = max(0.0, min(1.0, similarity - penalty))
        else:
            total_score = 0.0
        
        return ComparisonScore(
            total_score=total_score,
            tooth_presence_score=tooth_score / max(1, total_weight),
            restoration_score=rest_score / max(1, total_weight),
            abnormality_score=abnorm_score / max(1, total_weight),
            distinctive_score=distinct_score / max(1, total_weight),
            matching_features=len(concordant),
            total_features=sum(len(f) for f in query_features.values()),
            discordance_penalty=penalty,
        )

    def _get_feature_weight(self, feature: str) -> float:
        """Get weight for feature type."""
        if "abnorm:" in feature:
            # Abnormalities are distinctive
            return FeatureWeight.ABNORMALITY.value
        elif "rest:" in feature:
            # Restorations are significant
            return FeatureWeight.RESTORATION.value
        elif "status:missing" in feature or "status:impacted" in feature:
            # Missing teeth are notable
            return FeatureWeight.MISSING.value
        elif "status:present" in feature:
            # Present teeth are baseline
            return FeatureWeight.PRESENT.value
        else:
            return FeatureWeight.UNKNOWN.value

    def _classify_match_quality(self, score: float) -> MatchQuality:
        """Classify match quality from score."""
        if score >= 0.8:
            return MatchQuality.EXCELLENT
        elif score >= 0.6:
            return MatchQuality.GOOD
        elif score >= 0.4:
            return MatchQuality.FAIR
        elif score >= 0.2:
            return MatchQuality.POOR
        else:
            return MatchQuality.MINIMAL

    def _count_present_teeth(self, chart: ToothChart) -> int:
        """Count present teeth in chart."""
        count = 0
        for tooth_num in range(11, 49):
            if tooth_num % 10 == 0 or tooth_num % 10 > 8:
                continue
            
            status = chart.teeth_status.get(tooth_num, ToothStatus.PRESENT)
            if status == ToothStatus.PRESENT:
                count += 1
        
        return count

    def get_statistics(self) -> Dict[str, Any]:
        """Get comparison engine statistics."""
        if not self.searches:
            avg_time = 0.0
            avg_candidates = 0
        else:
            avg_time = sum(s.processing_time for s in self.searches) / len(self.searches)
            avg_candidates = sum(len(s.matches) for s in self.searches) / len(self.searches)
        
        return {
            "database_size": len(self.database),
            "total_searches": self.total_searches,
            "total_comparisons": self.total_comparisons,
            "average_search_time": avg_time,
            "average_candidates_per_search": avg_candidates,
        }


# Example usage
if __name__ == "__main__":
    print("=== DENTAL COMPARISON ENGINE DEMO ===\n")
    
    # Create comparison engine
    engine = DentalComparisonEngine()
    
    # Create sample antemortem database
    print("Building antemortem database...")
    
    # Person 1: Jane Doe
    jane_chart = ToothChart()
    jane_chart.teeth_status[16] = ToothStatus.MISSING_ANTEMORTEM
    jane_chart.features = [
        DentalFeature(11, "composite", ToothSurface.MESIAL, None, RestorationTy.COMPOSITE),
        DentalFeature(36, "amalgam", ToothSurface.OCCLUSAL, None, RestorationTy.AMALGAM),
        DentalFeature(46, "gold crown", None, None, RestorationTy.CROWN),
    ]
    
    jane_record = DentalRecord(
        record_id="AM_001",
        name="Jane Doe",
        dental_chart=jane_chart,
    )
    
    # Person 2: John Smith
    john_chart = ToothChart()
    john_chart.teeth_status[18] = ToothStatus.IMPACTED
    john_chart.teeth_status[28] = ToothStatus.IMPACTED
    john_chart.features = [
        DentalFeature(12, "composite", ToothSurface.DISTAL, None, RestorationTy.COMPOSITE),
        DentalFeature(21, "veneer", None, None, RestorationTy.VENEER),
        DentalFeature(37, "root canal", None, None, RestorationTy.ROOT_CANAL),
    ]
    
    john_record = DentalRecord(
        record_id="AM_002",
        name="John Smith",
        dental_chart=john_chart,
    )
    
    # Person 3: Mary Johnson (similar to Jane)
    mary_chart = ToothChart()
    mary_chart.teeth_status[16] = ToothStatus.MISSING_ANTEMORTEM
    mary_chart.features = [
        DentalFeature(11, "composite", ToothSurface.MESIAL, None, RestorationTy.COMPOSITE),
        DentalFeature(36, "amalgam", ToothSurface.OCCLUSAL, None, RestorationTy.AMALGAM),
        DentalFeature(26, "implant", None, None, RestorationTy.IMPLANT),
    ]
    
    mary_record = DentalRecord(
        record_id="AM_003",
        name="Mary Johnson",
        dental_chart=mary_chart,
    )
    
    # Add to database
    engine.add_records([jane_record, john_record, mary_record])
    print(f"Database size: {len(engine.database)} records\n")
    
    # Create unknown postmortem record (similar to Jane)
    print("=== SEARCH QUERY ===")
    pm_chart = ToothChart()
    pm_chart.teeth_status[16] = ToothStatus.MISSING_POSTMORTEM  # Different cause (trauma vs extraction)
    pm_chart.features = [
        DentalFeature(11, "composite", ToothSurface.MESIAL, None, RestorationTy.COMPOSITE),
        DentalFeature(36, "amalgam", ToothSurface.OCCLUSAL, None, RestorationTy.AMALGAM),
        DentalFeature(46, "gold crown", None, None, RestorationTy.CROWN),
    ]
    
    pm_record = DentalRecord(
        record_id="PM_UNKNOWN",
        name="Unknown Victim",
        dental_chart=pm_chart,
    )
    
    print(f"Query: {pm_record.name}")
    print(f"Features: 3 restorations, 1 missing tooth\n")
    
    # Find matches
    print("Searching database...")
    result = engine.find_matches(
        pm_record,
        top_n=3,
        criteria=MatchCriteria(min_similarity=0.2)
    )
    
    print(f"\nProcessing time: {result.processing_time*1000:.1f}ms")
    print(f"Candidates evaluated: {result.total_candidates}")
    print(f"Matches found: {len(result.matches)}\n")
    
    # Display top matches
    print("=== TOP CANDIDATES ===")
    for pair in result.matches:
        print(f"\nRank #{pair.rank}: {pair.candidate_record.name}")
        print(f"  Similarity: {pair.score.total_score:.1%}")
        print(f"  Quality: {pair.match_quality.value.upper()}")
        print(f"  Matching features: {pair.score.matching_features}/{pair.score.total_features}")
        
        print(f"  Concordances:")
        for conc in pair.concordant_features[:5]:
            print(f"    ✓ {conc}")
        
        if pair.discordant_features:
            print(f"  Discordances:")
            for disc in pair.discordant_features[:3]:
                print(f"    ✗ {disc}")
        
        # Breakdown
        print(f"  Score breakdown:")
        print(f"    Restorations: {pair.score.restoration_score:.0%}")
        print(f"    Tooth presence: {pair.score.tooth_presence_score:.0%}")
        print(f"    Discordance penalty: -{pair.score.discordance_penalty:.0%}")
    
    # Statistics
    print("\n=== ENGINE STATISTICS ===")
    stats = engine.get_statistics()
    print(f"Database size: {stats['database_size']}")
    print(f"Total searches: {stats['total_searches']}")
    print(f"Total comparisons: {stats['total_comparisons']}")
    print(f"Avg search time: {stats['average_search_time']*1000:.1f}ms")
    print(f"Avg candidates per search: {stats['average_candidates_per_search']:.1f}")
