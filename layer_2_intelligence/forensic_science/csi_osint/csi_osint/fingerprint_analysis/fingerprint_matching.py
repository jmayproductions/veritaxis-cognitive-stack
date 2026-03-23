"""
Fingerprint Matching Module

Advanced fingerprint comparison and matching system for identification
and verification. Implements multiple matching algorithms and provides
comprehensive comparison analysis with confidence scoring.

Based on AFIS standards and biometric matching methodologies.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set, Tuple, Union
from enum import Enum, auto
from datetime import datetime
import json
import uuid
import math
import numpy as np
from collections import defaultdict

from .ridge_analysis import FingerprintCore, Minutiae, MinutiaeType, QualityLevel


class MatchType(Enum):
    """Types of fingerprint matches"""
    IDENTIFICATION = "identification"
    VERIFICATION = "verification"
    EXCLUSION = "exclusion"
    INCONCLUSIVE = "inconclusive"


class ConfidenceLevel(Enum):
    """Confidence levels for matches"""
    VERY_HIGH = "very_high"
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"
    VERY_LOW = "very_low"


class SearchStrategy(Enum):
    """Database search strategies"""
    EXHAUSTIVE = "exhaustive"
    HIERARCHICAL = "hierarchical"
    PATTERN_BASED = "pattern_based"
    MINUTIAE_BASED = "minutiae_based"
    HYBRID = "hybrid"


class DatabaseType(Enum):
    """Types of fingerprint databases"""
    CRIMINAL = "criminal"
    CIVIL = "civil"
    LATENT = "latent"
    ELIMINATION = "elimination"
    UNKNOWN = "unknown"


class VerificationStatus(Enum):
    """Verification status codes"""
    VERIFIED = "verified"
    REJECTED = "rejected"
    PENDING = "pending"
    INSUFFICIENT_DATA = "insufficient_data"


class MatchingAlgorithm(Enum):
    """Matching algorithms"""
    MINUTIAE_MATCHING = "minutiae_matching"
    PATTERN_MATCHING = "pattern_matching"
    RIDGE_MATCHING = "ridge_matching"
    HYBRID_MATCHING = "hybrid_matching"
    CORRELATION_MATCHING = "correlation_matching"


@dataclass
class MinutiaeComparison:
    """Minutiae-based comparison analysis"""
    comparison_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    fingerprint_a_id: str = ""
    fingerprint_b_id: str = ""
    matched_minutiae: List[Tuple[Minutiae, Minutiae]] = field(default_factory=list)
    unmatched_minutiae_a: List[Minutiae] = field(default_factory=list)
    unmatched_minutiae_b: List[Minutiae] = field(default_factory=list)
    match_score: float = 0.0
    spatial_tolerance: float = 10.0  # pixels
    angular_tolerance: float = 15.0  # degrees
    comparison_metrics: Dict[str, float] = field(default_factory=dict)
    
    def compare_minutiae_sets(self, minutiae_a: List[Minutiae], 
                             minutiae_b: List[Minutiae]) -> None:
        """Compare two sets of minutiae points"""
        self.matched_minutiae = []
        used_minutiae_b = set()
        
        for min_a in minutiae_a:
            best_match = None
            best_score = 0.0
            
            for i, min_b in enumerate(minutiae_b):
                if i in used_minutiae_b:
                    continue
                
                if min_a.type == min_b.type:
                    score = self.calculate_minutiae_similarity(min_a, min_b)
                    
                    if score > best_score and score > 0.7:  # Minimum similarity threshold
                        best_match = (min_b, i)
                        best_score = score
            
            if best_match:
                self.matched_minutiae.append((min_a, best_match[0]))
                used_minutiae_b.add(best_match[1])
            else:
                self.unmatched_minutiae_a.append(min_a)
        
        # Add unmatched minutiae from set B
        for i, min_b in enumerate(minutiae_b):
            if i not in used_minutiae_b:
                self.unmatched_minutiae_b.append(min_b)
        
        # Calculate overall match score
        self.match_score = self.calculate_match_score()
        self.comparison_metrics = self.calculate_comparison_metrics()
    
    def calculate_minutiae_similarity(self, min_a: Minutiae, min_b: Minutiae) -> float:
        """Calculate similarity between two minutiae points"""
        # Distance similarity
        distance = min_a.calculate_distance_to(min_b)
        distance_score = max(0, 1 - (distance / (2 * self.spatial_tolerance)))
        
        # Angular similarity
        angle_diff = min_a.calculate_angle_difference(min_b)
        angle_score = max(0, 1 - (angle_diff / (2 * self.angular_tolerance)))
        
        # Quality factor
        quality_score = (min_a.quality + min_b.quality) / 2
        
        # Combined similarity
        similarity = (distance_score * 0.4 + angle_score * 0.4 + quality_score * 0.2)
        
        return similarity
    
    def calculate_match_score(self) -> float:
        """Calculate overall match score"""
        if not self.matched_minutiae:
            return 0.0
        
        # Count matched minutiae
        matched_count = len(self.matched_minutiae)
        
        # Calculate average similarity of matched pairs
        avg_similarity = sum(
            self.calculate_minutiae_similarity(pair[0], pair[1]) 
            for pair in self.matched_minutiae
        ) / matched_count
        
        # Penalty for unmatched minutiae
        total_minutiae = len(self.matched_minutiae) + len(self.unmatched_minutiae_a) + len(self.unmatched_minutiae_b)
        match_ratio = matched_count / total_minutiae if total_minutiae > 0 else 0
        
        # Combined score
        score = avg_similarity * 0.7 + match_ratio * 0.3
        
        return min(score, 1.0)
    
    def calculate_comparison_metrics(self) -> Dict[str, float]:
        """Calculate detailed comparison metrics"""
        total_a = len(self.matched_minutiae) + len(self.unmatched_minutiae_a)
        total_b = len(self.matched_minutiae) + len(self.unmatched_minutiae_b)
        matched = len(self.matched_minutiae)
        
        metrics = {
            "matched_count": matched,
            "total_minutiae_a": total_a,
            "total_minutiae_b": total_b,
            "match_ratio_a": matched / total_a if total_a > 0 else 0,
            "match_ratio_b": matched / total_b if total_b > 0 else 0,
            "overall_match_ratio": matched / max(total_a, total_b) if max(total_a, total_b) > 0 else 0,
            "similarity_variance": self.calculate_similarity_variance(),
            "spatial_distribution": self.calculate_spatial_distribution()
        }
        
        return metrics
    
    def calculate_similarity_variance(self) -> float:
        """Calculate variance in minutiae similarity scores"""
        if len(self.matched_minutiae) < 2:
            return 0.0
        
        similarities = [
            self.calculate_minutiae_similarity(pair[0], pair[1])
            for pair in self.matched_minutiae
        ]
        
        mean_sim = sum(similarities) / len(similarities)
        variance = sum((s - mean_sim) ** 2 for s in similarities) / len(similarities)
        
        return variance
    
    def calculate_spatial_distribution(self) -> float:
        """Calculate spatial distribution score of matched minutiae"""
        if len(self.matched_minutiae) < 3:
            return 0.0
        
        # Calculate how well distributed the matched minutiae are
        matched_points = [(pair[0].x_coordinate, pair[0].y_coordinate) for pair in self.matched_minutiae]
        
        # Simple distribution measure - could be enhanced
        center_x = sum(p[0] for p in matched_points) / len(matched_points)
        center_y = sum(p[1] for p in matched_points) / len(matched_points)
        
        distances = [math.sqrt((p[0] - center_x)**2 + (p[1] - center_y)**2) for p in matched_points]
        avg_distance = sum(distances) / len(distances)
        
        # Normalize to 0-1 range (assuming image size of ~500x500)
        distribution_score = min(avg_distance / 250.0, 1.0)
        
        return distribution_score


@dataclass
class PatternMatcher:
    """Pattern-based fingerprint matching"""
    matcher_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pattern_weights: Dict[str, float] = field(default_factory=dict)
    comparison_results: List[Dict[str, Any]] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize pattern weights"""
        self.pattern_weights = {
            "pattern_type": 0.4,
            "singular_points": 0.3,
            "ridge_flow": 0.2,
            "ridge_count": 0.1
        }
    
    def compare_patterns(self, fingerprint_a: FingerprintCore, 
                        fingerprint_b: FingerprintCore) -> Dict[str, Any]:
        """Compare fingerprint patterns"""
        if not fingerprint_a.ridge_pattern or not fingerprint_b.ridge_pattern:
            return {
                "pattern_match_score": 0.0,
                "comparison_valid": False,
                "reason": "Missing ridge pattern data"
            }
        
        pattern_a = fingerprint_a.ridge_pattern
        pattern_b = fingerprint_b.ridge_pattern
        
        # Compare pattern components
        pattern_type_score = self.compare_pattern_types(pattern_a.pattern_type, pattern_b.pattern_type)
        singular_points_score = self.compare_singular_points(pattern_a.singular_points, pattern_b.singular_points)
        ridge_flow_score = self.compare_ridge_flow(pattern_a.ridge_flow, pattern_b.ridge_flow)
        ridge_count_score = self.compare_ridge_counts(pattern_a.ridge_count, pattern_b.ridge_count)
        
        # Calculate weighted score
        weighted_score = (
            pattern_type_score * self.pattern_weights["pattern_type"] +
            singular_points_score * self.pattern_weights["singular_points"] +
            ridge_flow_score * self.pattern_weights["ridge_flow"] +
            ridge_count_score * self.pattern_weights["ridge_count"]
        )
        
        result = {
            "pattern_match_score": weighted_score,
            "comparison_valid": True,
            "component_scores": {
                "pattern_type": pattern_type_score,
                "singular_points": singular_points_score,
                "ridge_flow": ridge_flow_score,
                "ridge_count": ridge_count_score
            },
            "pattern_compatibility": self.assess_pattern_compatibility(pattern_a, pattern_b)
        }
        
        self.comparison_results.append(result)
        return result
    
    def compare_pattern_types(self, type_a, type_b) -> float:
        """Compare pattern types"""
        if type_a == type_b:
            return 1.0
        
        # Some patterns are more similar than others
        compatible_patterns = {
            ("arch", "tented_arch"): 0.7,
            ("right_loop", "left_loop"): 0.3,
            ("whorl", "central_pocket_loop"): 0.6,
            ("whorl", "double_loop"): 0.5
        }
        
        pattern_pair = (type_a.value, type_b.value)
        reverse_pair = (type_b.value, type_a.value)
        
        return compatible_patterns.get(pattern_pair, compatible_patterns.get(reverse_pair, 0.0))
    
    def compare_singular_points(self, points_a: List[Dict[str, Any]], 
                               points_b: List[Dict[str, Any]]) -> float:
        """Compare singular points"""
        if not points_a and not points_b:
            return 1.0
        
        if not points_a or not points_b:
            return 0.0
        
        # Count cores and deltas
        cores_a = [p for p in points_a if p["type"] == "core"]
        deltas_a = [p for p in points_a if p["type"] == "delta"]
        cores_b = [p for p in points_b if p["type"] == "core"]
        deltas_b = [p for p in points_b if p["type"] == "delta"]
        
        core_match = 1.0 if len(cores_a) == len(cores_b) else 0.5
        delta_match = 1.0 if len(deltas_a) == len(deltas_b) else 0.5
        
        return (core_match + delta_match) / 2
    
    def compare_ridge_flow(self, flow_a, flow_b) -> float:
        """Compare ridge flow patterns"""
        if flow_a == flow_b:
            return 1.0
        
        # Some flows are compatible
        compatible_flows = {
            ("radial", "ulnar"): 0.3,
            ("upward", "downward"): 0.2,
            ("left", "right"): 0.2
        }
        
        flow_pair = (flow_a.value, flow_b.value)
        reverse_pair = (flow_b.value, flow_a.value)
        
        return compatible_flows.get(flow_pair, compatible_flows.get(reverse_pair, 0.0))
    
    def compare_ridge_counts(self, count_a: int, count_b: int) -> float:
        """Compare ridge counts"""
        if count_a == 0 or count_b == 0:
            return 0.5  # Neutral if no data
        
        difference = abs(count_a - count_b)
        max_count = max(count_a, count_b)
        
        # Ridge count can vary, so allow some tolerance
        if difference <= max_count * 0.1:  # 10% tolerance
            return 1.0
        elif difference <= max_count * 0.2:  # 20% tolerance
            return 0.8
        elif difference <= max_count * 0.3:  # 30% tolerance
            return 0.6
        else:
            return 0.2
    
    def assess_pattern_compatibility(self, pattern_a, pattern_b) -> str:
        """Assess overall pattern compatibility"""
        type_score = self.compare_pattern_types(pattern_a.pattern_type, pattern_b.pattern_type)
        
        if type_score >= 0.8:
            return "highly_compatible"
        elif type_score >= 0.5:
            return "moderately_compatible"
        elif type_score >= 0.2:
            return "possibly_compatible"
        else:
            return "incompatible"


@dataclass
class FingerprintMatcher:
    """Comprehensive fingerprint matching engine"""
    matcher_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    matching_algorithm: MatchingAlgorithm = MatchingAlgorithm.HYBRID_MATCHING
    minutiae_matcher: Optional[MinutiaeComparison] = None
    pattern_matcher: Optional[PatternMatcher] = None
    matching_parameters: Dict[str, Any] = field(default_factory=dict)
    match_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize matchers"""
        self.minutiae_matcher = MinutiaeComparison()
        self.pattern_matcher = PatternMatcher()
        
        # Default matching parameters
        self.matching_parameters = {
            "minutiae_weight": 0.7,
            "pattern_weight": 0.3,
            "minimum_minutiae": 8,
            "minimum_match_score": 0.6,
            "quality_threshold": 0.4
        }
    
    def compare_fingerprints(self, fingerprint_a: FingerprintCore, 
                           fingerprint_b: FingerprintCore) -> Dict[str, Any]:
        """Comprehensive fingerprint comparison"""
        comparison_start = datetime.now()
        
        # Validate inputs
        validation_result = self.validate_comparison_inputs(fingerprint_a, fingerprint_b)
        if not validation_result["valid"]:
            return {
                "match_type": MatchType.INSUFFICIENT,
                "confidence": ConfidenceLevel.VERY_LOW,
                "match_score": 0.0,
                "validation_error": validation_result["error"]
            }
        
        # Perform minutiae comparison
        minutiae_result = self.compare_minutiae(fingerprint_a, fingerprint_b)
        
        # Perform pattern comparison
        pattern_result = self.compare_patterns(fingerprint_a, fingerprint_b)
        
        # Calculate combined match score
        combined_score = self.calculate_combined_score(minutiae_result, pattern_result)
        
        # Determine match type and confidence
        match_type, confidence = self.determine_match_conclusion(combined_score, minutiae_result, pattern_result)
        
        # Compile comprehensive result
        comparison_result = {
            "comparison_id": str(uuid.uuid4()),
            "fingerprint_a_id": fingerprint_a.fingerprint_id,
            "fingerprint_b_id": fingerprint_b.fingerprint_id,
            "match_type": match_type,
            "confidence_level": confidence,
            "combined_match_score": combined_score,
            "minutiae_analysis": minutiae_result,
            "pattern_analysis": pattern_result,
            "quality_factors": self.assess_quality_factors(fingerprint_a, fingerprint_b),
            "matching_algorithm": self.matching_algorithm.value,
            "processing_time": (datetime.now() - comparison_start).total_seconds(),
            "timestamp": datetime.now().isoformat()
        }
        
        # Store in history
        self.match_history.append(comparison_result)
        
        return comparison_result
    
    def validate_comparison_inputs(self, fingerprint_a: FingerprintCore, 
                                 fingerprint_b: FingerprintCore) -> Dict[str, Any]:
        """Validate fingerprints for comparison"""
        errors = []
        
        # Check minimum quality
        if fingerprint_a.image_quality == QualityLevel.UNUSABLE:
            errors.append("Fingerprint A has unusable quality")
        
        if fingerprint_b.image_quality == QualityLevel.UNUSABLE:
            errors.append("Fingerprint B has unusable quality")
        
        # Check minimum minutiae count
        min_minutiae = self.matching_parameters["minimum_minutiae"]
        if len(fingerprint_a.minutiae_points) < min_minutiae:
            errors.append(f"Fingerprint A has insufficient minutiae ({len(fingerprint_a.minutiae_points)} < {min_minutiae})")
        
        if len(fingerprint_b.minutiae_points) < min_minutiae:
            errors.append(f"Fingerprint B has insufficient minutiae ({len(fingerprint_b.minutiae_points)} < {min_minutiae})")
        
        return {
            "valid": len(errors) == 0,
            "error": "; ".join(errors) if errors else None
        }
    
    def compare_minutiae(self, fingerprint_a: FingerprintCore, 
                        fingerprint_b: FingerprintCore) -> Dict[str, Any]:
        """Compare minutiae between fingerprints"""
        self.minutiae_matcher.compare_minutiae_sets(
            fingerprint_a.minutiae_points,
            fingerprint_b.minutiae_points
        )
        
        return {
            "minutiae_match_score": self.minutiae_matcher.match_score,
            "matched_minutiae_count": len(self.minutiae_matcher.matched_minutiae),
            "total_minutiae_a": len(fingerprint_a.minutiae_points),
            "total_minutiae_b": len(fingerprint_b.minutiae_points),
            "comparison_metrics": self.minutiae_matcher.comparison_metrics,
            "match_details": self.get_minutiae_match_details()
        }
    
    def compare_patterns(self, fingerprint_a: FingerprintCore, 
                        fingerprint_b: FingerprintCore) -> Dict[str, Any]:
        """Compare patterns between fingerprints"""
        return self.pattern_matcher.compare_patterns(fingerprint_a, fingerprint_b)
    
    def calculate_combined_score(self, minutiae_result: Dict[str, Any], 
                               pattern_result: Dict[str, Any]) -> float:
        """Calculate combined match score"""
        minutiae_score = minutiae_result["minutiae_match_score"]
        pattern_score = pattern_result["pattern_match_score"]
        
        # Weight the scores
        minutiae_weight = self.matching_parameters["minutiae_weight"]
        pattern_weight = self.matching_parameters["pattern_weight"]
        
        combined = minutiae_score * minutiae_weight + pattern_score * pattern_weight
        
        return min(combined, 1.0)
    
    def determine_match_conclusion(self, combined_score: float, 
                                 minutiae_result: Dict[str, Any],
                                 pattern_result: Dict[str, Any]) -> Tuple[MatchType, ConfidenceLevel]:
        """Determine match type and confidence level"""
        min_score = self.matching_parameters["minimum_match_score"]
        
        # Determine match type
        if combined_score >= 0.9:
            match_type = MatchType.IDENTIFICATION
        elif combined_score >= min_score:
            match_type = MatchType.VERIFICATION
        elif combined_score <= 0.2:
            match_type = MatchType.EXCLUSION
        else:
            match_type = MatchType.INCONCLUSIVE
        
        # Determine confidence level
        if combined_score >= 0.95:
            confidence = ConfidenceLevel.VERY_HIGH
        elif combined_score >= 0.85:
            confidence = ConfidenceLevel.HIGH
        elif combined_score >= 0.65:
            confidence = ConfidenceLevel.MODERATE
        elif combined_score >= 0.45:
            confidence = ConfidenceLevel.LOW
        else:
            confidence = ConfidenceLevel.VERY_LOW
        
        return match_type, confidence
    
    def assess_quality_factors(self, fingerprint_a: FingerprintCore, 
                             fingerprint_b: FingerprintCore) -> Dict[str, Any]:
        """Assess quality factors affecting comparison"""
        return {
            "quality_a": fingerprint_a.image_quality.value,
            "quality_b": fingerprint_b.image_quality.value,
            "quality_score_a": fingerprint_a.get_image_quality_score(),
            "quality_score_b": fingerprint_b.get_image_quality_score(),
            "quality_impact": self.calculate_quality_impact(fingerprint_a, fingerprint_b)
        }
    
    def calculate_quality_impact(self, fingerprint_a: FingerprintCore, 
                               fingerprint_b: FingerprintCore) -> float:
        """Calculate how quality affects comparison reliability"""
        score_a = fingerprint_a.get_image_quality_score()
        score_b = fingerprint_b.get_image_quality_score()
        
        # Lower quality reduces reliability
        avg_quality = (score_a + score_b) / 2
        
        return avg_quality
    
    def get_minutiae_match_details(self) -> List[Dict[str, Any]]:
        """Get detailed minutiae match information"""
        details = []
        
        for i, (min_a, min_b) in enumerate(self.minutiae_matcher.matched_minutiae):
            details.append({
                "match_id": i,
                "minutiae_a": {
                    "type": min_a.type.value,
                    "coordinates": (min_a.x_coordinate, min_a.y_coordinate),
                    "angle": min_a.angle,
                    "quality": min_a.quality
                },
                "minutiae_b": {
                    "type": min_b.type.value,
                    "coordinates": (min_b.x_coordinate, min_b.y_coordinate),
                    "angle": min_b.angle,
                    "quality": min_b.quality
                },
                "similarity_score": self.minutiae_matcher.calculate_minutiae_similarity(min_a, min_b),
                "distance": min_a.calculate_distance_to(min_b),
                "angle_difference": min_a.calculate_angle_difference(min_b)
            })
        
        return details


@dataclass
class BiometricDatabase:
    """Biometric fingerprint database"""
    database_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    database_name: str = ""
    database_type: DatabaseType = DatabaseType.UNKNOWN
    fingerprints: Dict[str, FingerprintCore] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    search_indices: Dict[str, Any] = field(default_factory=dict)
    access_log: List[Dict[str, Any]] = field(default_factory=list)
    
    def add_fingerprint(self, fingerprint: FingerprintCore, subject_metadata: Dict[str, Any] = None) -> None:
        """Add fingerprint to database"""
        self.fingerprints[fingerprint.fingerprint_id] = fingerprint
        
        if subject_metadata:
            self.metadata[fingerprint.fingerprint_id] = subject_metadata
        
        # Update search indices
        self.update_search_indices(fingerprint)
        
        # Log access
        self.access_log.append({
            "action": "add_fingerprint",
            "fingerprint_id": fingerprint.fingerprint_id,
            "timestamp": datetime.now().isoformat()
        })
    
    def search_fingerprint(self, query_fingerprint: FingerprintCore, 
                          strategy: SearchStrategy = SearchStrategy.HYBRID,
                          max_candidates: int = 10) -> List[Dict[str, Any]]:
        """Search database for matching fingerprints"""
        candidates = []
        matcher = FingerprintMatcher()
        
        # Log search
        self.access_log.append({
            "action": "search_fingerprint",
            "query_fingerprint_id": query_fingerprint.fingerprint_id,
            "strategy": strategy.value,
            "timestamp": datetime.now().isoformat()
        })
        
        if strategy == SearchStrategy.PATTERN_BASED:
            candidates = self.pattern_based_search(query_fingerprint, max_candidates)
        elif strategy == SearchStrategy.MINUTIAE_BASED:
            candidates = self.minutiae_based_search(query_fingerprint, max_candidates)
        elif strategy == SearchStrategy.HIERARCHICAL:
            candidates = self.hierarchical_search(query_fingerprint, max_candidates)
        else:  # HYBRID or EXHAUSTIVE
            candidates = self.hybrid_search(query_fingerprint, max_candidates)
        
        # Rank candidates by match score
        candidates.sort(key=lambda x: x["match_score"], reverse=True)
        
        return candidates[:max_candidates]
    
    def pattern_based_search(self, query_fingerprint: FingerprintCore, 
                           max_candidates: int) -> List[Dict[str, Any]]:
        """Pattern-based database search"""
        candidates = []
        pattern_matcher = PatternMatcher()
        
        for fp_id, fingerprint in self.fingerprints.items():
            if fingerprint.ridge_pattern and query_fingerprint.ridge_pattern:
                pattern_result = pattern_matcher.compare_patterns(query_fingerprint, fingerprint)
                
                if pattern_result["pattern_match_score"] > 0.5:
                    candidates.append({
                        "fingerprint_id": fp_id,
                        "fingerprint": fingerprint,
                        "match_score": pattern_result["pattern_match_score"],
                        "match_type": "pattern_based",
                        "metadata": self.metadata.get(fp_id, {})
                    })
        
        return candidates
    
    def minutiae_based_search(self, query_fingerprint: FingerprintCore, 
                            max_candidates: int) -> List[Dict[str, Any]]:
        """Minutiae-based database search"""
        candidates = []
        
        for fp_id, fingerprint in self.fingerprints.items():
            minutiae_matcher = MinutiaeComparison()
            minutiae_matcher.compare_minutiae_sets(
                query_fingerprint.minutiae_points,
                fingerprint.minutiae_points
            )
            
            if minutiae_matcher.match_score > 0.4:
                candidates.append({
                    "fingerprint_id": fp_id,
                    "fingerprint": fingerprint,
                    "match_score": minutiae_matcher.match_score,
                    "match_type": "minutiae_based",
                    "matched_minutiae": len(minutiae_matcher.matched_minutiae),
                    "metadata": self.metadata.get(fp_id, {})
                })
        
        return candidates
    
    def hierarchical_search(self, query_fingerprint: FingerprintCore, 
                          max_candidates: int) -> List[Dict[str, Any]]:
        """Hierarchical database search"""
        # First filter by pattern
        pattern_candidates = self.pattern_based_search(query_fingerprint, max_candidates * 3)
        
        # Then refine with minutiae
        refined_candidates = []
        matcher = FingerprintMatcher()
        
        for candidate in pattern_candidates[:max_candidates * 2]:
            result = matcher.compare_fingerprints(query_fingerprint, candidate["fingerprint"])
            
            refined_candidates.append({
                "fingerprint_id": candidate["fingerprint_id"],
                "fingerprint": candidate["fingerprint"],
                "match_score": result["combined_match_score"],
                "match_type": "hierarchical",
                "detailed_result": result,
                "metadata": candidate["metadata"]
            })
        
        return refined_candidates
    
    def hybrid_search(self, query_fingerprint: FingerprintCore, 
                     max_candidates: int) -> List[Dict[str, Any]]:
        """Hybrid database search"""
        candidates = []
        matcher = FingerprintMatcher()
        
        for fp_id, fingerprint in self.fingerprints.items():
            result = matcher.compare_fingerprints(query_fingerprint, fingerprint)
            
            if result["combined_match_score"] > 0.3:
                candidates.append({
                    "fingerprint_id": fp_id,
                    "fingerprint": fingerprint,
                    "match_score": result["combined_match_score"],
                    "match_type": "hybrid",
                    "detailed_result": result,
                    "metadata": self.metadata.get(fp_id, {})
                })
        
        return candidates
    
    def update_search_indices(self, fingerprint: FingerprintCore) -> None:
        """Update search indices for faster retrieval"""
        # Pattern-based index
        if fingerprint.ridge_pattern:
            pattern_type = fingerprint.ridge_pattern.pattern_type.value
            if pattern_type not in self.search_indices:
                self.search_indices[pattern_type] = []
            self.search_indices[pattern_type].append(fingerprint.fingerprint_id)
        
        # Quality-based index
        quality_level = fingerprint.image_quality.value
        quality_key = f"quality_{quality_level}"
        if quality_key not in self.search_indices:
            self.search_indices[quality_key] = []
        self.search_indices[quality_key].append(fingerprint.fingerprint_id)
    
    def get_database_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        total_prints = len(self.fingerprints)
        
        # Pattern distribution
        pattern_dist = defaultdict(int)
        quality_dist = defaultdict(int)
        
        for fingerprint in self.fingerprints.values():
            if fingerprint.ridge_pattern:
                pattern_dist[fingerprint.ridge_pattern.pattern_type.value] += 1
            quality_dist[fingerprint.image_quality.value] += 1
        
        return {
            "total_fingerprints": total_prints,
            "database_type": self.database_type.value,
            "pattern_distribution": dict(pattern_dist),
            "quality_distribution": dict(quality_dist),
            "total_searches": len([log for log in self.access_log if log["action"] == "search_fingerprint"]),
            "last_updated": max([log["timestamp"] for log in self.access_log]) if self.access_log else None
        }


@dataclass
class MatchingEngine:
    """High-level matching engine orchestrator"""
    engine_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    databases: Dict[str, BiometricDatabase] = field(default_factory=dict)
    default_matcher: FingerprintMatcher = field(default_factory=FingerprintMatcher)
    search_history: List[Dict[str, Any]] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    
    def register_database(self, database: BiometricDatabase) -> None:
        """Register a biometric database"""
        self.databases[database.database_id] = database
    
    def multi_database_search(self, query_fingerprint: FingerprintCore,
                            database_ids: List[str] = None,
                            max_candidates_per_db: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        """Search across multiple databases"""
        search_start = datetime.now()
        
        if database_ids is None:
            database_ids = list(self.databases.keys())
        
        results = {}
        
        for db_id in database_ids:
            if db_id in self.databases:
                db_results = self.databases[db_id].search_fingerprint(
                    query_fingerprint,
                    max_candidates=max_candidates_per_db
                )
                results[db_id] = db_results
        
        # Log search
        self.search_history.append({
            "query_fingerprint_id": query_fingerprint.fingerprint_id,
            "databases_searched": database_ids,
            "total_candidates": sum(len(candidates) for candidates in results.values()),
            "processing_time": (datetime.now() - search_start).total_seconds(),
            "timestamp": datetime.now().isoformat()
        })
        
        return results
    
    def get_best_matches(self, search_results: Dict[str, List[Dict[str, Any]]], 
                        top_n: int = 10) -> List[Dict[str, Any]]:
        """Get best matches across all databases"""
        all_candidates = []
        
        for db_id, candidates in search_results.items():
            for candidate in candidates:
                candidate["source_database"] = db_id
                all_candidates.append(candidate)
        
        # Sort by match score
        all_candidates.sort(key=lambda x: x["match_score"], reverse=True)
        
        return all_candidates[:top_n]


# Utility functions for fingerprint matching

def compare_fingerprints(fingerprint_a: FingerprintCore, fingerprint_b: FingerprintCore,
                        algorithm: MatchingAlgorithm = MatchingAlgorithm.HYBRID_MATCHING) -> Dict[str, Any]:
    """Compare two fingerprints"""
    matcher = FingerprintMatcher(matching_algorithm=algorithm)
    return matcher.compare_fingerprints(fingerprint_a, fingerprint_b)


def search_database(query_fingerprint: FingerprintCore, database: BiometricDatabase,
                   strategy: SearchStrategy = SearchStrategy.HYBRID,
                   max_candidates: int = 10) -> List[Dict[str, Any]]:
    """Search fingerprint database"""
    return database.search_fingerprint(query_fingerprint, strategy, max_candidates)


def verify_match(fingerprint_a: FingerprintCore, fingerprint_b: FingerprintCore,
               threshold: float = 0.8) -> Dict[str, Any]:
    """Verify if two fingerprints match"""
    comparison = compare_fingerprints(fingerprint_a, fingerprint_b)
    
    verified = comparison["combined_match_score"] >= threshold
    
    return {
        "verified": verified,
        "match_score": comparison["combined_match_score"],
        "confidence": comparison["confidence_level"].value,
        "threshold_used": threshold,
        "verification_details": comparison
    }