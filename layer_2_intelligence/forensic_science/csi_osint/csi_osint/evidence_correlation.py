"""
Evidence Correlation Module

Cross-platform evidence correlation and pattern analysis for CSI OSINT operations.
Correlates evidence from multiple sources, identifies patterns, and analyzes relationships
between different types of evidence to build comprehensive case intelligence.

Based on forensic correlation methodologies and intelligence analysis techniques.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set, Tuple, Union
from enum import Enum, auto
from datetime import datetime, timedelta
import json
import uuid
import math
from collections import defaultdict


class CorrelationType(Enum):
    """Types of evidence correlation"""
    TEMPORAL = "temporal"
    GEOSPATIAL = "geospatial"
    SEMANTIC = "semantic"
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    NETWORK = "network"
    BIOMETRIC = "biometric"
    DIGITAL_SIGNATURE = "digital_signature"


class LinkStrength(Enum):
    """Strength of correlation links"""
    VERY_WEAK = "very_weak"
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"
    VERY_STRONG = "very_strong"
    DEFINITIVE = "definitive"


class PatternType(Enum):
    """Types of patterns that can be identified"""
    BEHAVIOR_PATTERN = "behavior_pattern"
    COMMUNICATION_PATTERN = "communication_pattern"
    MOVEMENT_PATTERN = "movement_pattern"
    TRANSACTION_PATTERN = "transaction_pattern"
    ACCESS_PATTERN = "access_pattern"
    NETWORK_PATTERN = "network_pattern"
    TEMPORAL_PATTERN = "temporal_pattern"
    FREQUENCY_PATTERN = "frequency_pattern"


class AnalysisScope(Enum):
    """Scope of correlation analysis"""
    SINGLE_CASE = "single_case"
    MULTI_CASE = "multi_case"
    CROSS_JURISDICTION = "cross_jurisdiction"
    HISTORICAL = "historical"
    PREDICTIVE = "predictive"


class ConfidenceScore(Enum):
    """Confidence levels for correlations"""
    VERY_LOW = 0.1
    LOW = 0.3
    MEDIUM = 0.5
    HIGH = 0.7
    VERY_HIGH = 0.9
    CERTAIN = 1.0


class SemanticSimilarity(Enum):
    """Semantic similarity measures"""
    EXACT_MATCH = "exact_match"
    HIGH_SIMILARITY = "high_similarity"
    MODERATE_SIMILARITY = "moderate_similarity"
    LOW_SIMILARITY = "low_similarity"
    NO_SIMILARITY = "no_similarity"


@dataclass
class EvidenceCorrelation:
    """Individual evidence correlation record"""
    correlation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    evidence_a_id: str = ""
    evidence_b_id: str = ""
    correlation_type: CorrelationType = CorrelationType.TEMPORAL
    link_strength: LinkStrength = LinkStrength.MODERATE
    confidence_score: float = 0.5
    correlation_metrics: Dict[str, Any] = field(default_factory=dict)
    supporting_data: Dict[str, Any] = field(default_factory=dict)
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    analyst_notes: str = ""
    verification_status: str = "unverified"
    
    def calculate_correlation_strength(self, metrics: Dict[str, float]) -> float:
        """Calculate overall correlation strength from individual metrics"""
        if not metrics:
            return 0.0
        
        # Weighted average of different correlation metrics
        weights = {
            "temporal_proximity": 0.2,
            "spatial_proximity": 0.2,
            "semantic_similarity": 0.3,
            "technical_similarity": 0.2,
            "behavioral_similarity": 0.1
        }
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for metric, value in metrics.items():
            if metric in weights:
                weighted_sum += value * weights[metric]
                total_weight += weights[metric]
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def update_link_strength(self) -> None:
        """Update link strength based on correlation metrics"""
        strength = self.calculate_correlation_strength(self.correlation_metrics)
        
        if strength >= 0.9:
            self.link_strength = LinkStrength.DEFINITIVE
        elif strength >= 0.7:
            self.link_strength = LinkStrength.VERY_STRONG
        elif strength >= 0.5:
            self.link_strength = LinkStrength.STRONG
        elif strength >= 0.3:
            self.link_strength = LinkStrength.MODERATE
        elif strength >= 0.1:
            self.link_strength = LinkStrength.WEAK
        else:
            self.link_strength = LinkStrength.VERY_WEAK


@dataclass
class PatternDetection:
    """Pattern detection and analysis"""
    pattern_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pattern_type: PatternType = PatternType.BEHAVIOR_PATTERN
    pattern_description: str = ""
    evidence_items: List[str] = field(default_factory=list)
    pattern_strength: float = 0.0
    confidence_level: float = 0.0
    pattern_metrics: Dict[str, Any] = field(default_factory=dict)
    temporal_span: Optional[Tuple[datetime, datetime]] = None
    frequency_analysis: Dict[str, Any] = field(default_factory=dict)
    anomaly_indicators: List[str] = field(default_factory=list)
    prediction_capability: bool = False
    
    def analyze_pattern_strength(self) -> float:
        """Analyze the strength of identified pattern"""
        factors = {
            "consistency": self.calculate_consistency(),
            "frequency": self.calculate_frequency_score(),
            "temporal_regularity": self.calculate_temporal_regularity(),
            "evidence_quality": self.assess_evidence_quality()
        }
        
        # Weight the factors
        weights = {"consistency": 0.3, "frequency": 0.2, "temporal_regularity": 0.3, "evidence_quality": 0.2}
        
        strength = sum(factors[key] * weights[key] for key in factors)
        self.pattern_strength = strength
        return strength
    
    def calculate_consistency(self) -> float:
        """Calculate pattern consistency across evidence"""
        # This would analyze how consistent the pattern is across all evidence items
        return 0.7  # Placeholder
    
    def calculate_frequency_score(self) -> float:
        """Calculate frequency-based pattern score"""
        # Analyze how often the pattern occurs
        return 0.6  # Placeholder
    
    def calculate_temporal_regularity(self) -> float:
        """Calculate temporal regularity of pattern"""
        # Analyze if pattern occurs at regular intervals
        return 0.8  # Placeholder
    
    def assess_evidence_quality(self) -> float:
        """Assess quality of supporting evidence"""
        # Quality score based on evidence reliability and completeness
        return 0.75  # Placeholder


@dataclass
class CrossPlatformLink:
    """Cross-platform evidence linkage"""
    link_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_platform: str = ""
    target_platform: str = ""
    linking_attributes: List[str] = field(default_factory=list)
    link_confidence: float = 0.0
    verification_methods: List[str] = field(default_factory=list)
    link_metadata: Dict[str, Any] = field(default_factory=dict)
    
    def verify_cross_platform_link(self) -> bool:
        """Verify the cross-platform link"""
        verification_score = 0.0
        
        # Check each verification method
        for method in self.verification_methods:
            if method == "hash_comparison":
                verification_score += self.verify_by_hash()
            elif method == "metadata_analysis":
                verification_score += self.verify_by_metadata()
            elif method == "temporal_correlation":
                verification_score += self.verify_by_time()
            elif method == "semantic_analysis":
                verification_score += self.verify_by_semantics()
        
        self.link_confidence = verification_score / len(self.verification_methods) if self.verification_methods else 0.0
        return self.link_confidence > 0.7
    
    def verify_by_hash(self) -> float:
        """Verify link using hash comparison"""
        # Compare file hashes, content hashes, etc.
        return 0.8  # Placeholder
    
    def verify_by_metadata(self) -> float:
        """Verify link using metadata analysis"""
        # Compare metadata attributes
        return 0.7  # Placeholder
    
    def verify_by_time(self) -> float:
        """Verify link using temporal correlation"""
        # Check timestamp proximity
        return 0.6  # Placeholder
    
    def verify_by_semantics(self) -> float:
        """Verify link using semantic analysis"""
        # Analyze semantic similarity
        return 0.75  # Placeholder


@dataclass
class EvidenceCorrelator:
    """Main evidence correlation engine"""
    correlator_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_id: str = ""
    evidence_registry: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    correlations: List[EvidenceCorrelation] = field(default_factory=list)
    detected_patterns: List[PatternDetection] = field(default_factory=list)
    cross_platform_links: List[CrossPlatformLink] = field(default_factory=list)
    correlation_matrix: Dict[str, Dict[str, float]] = field(default_factory=dict)
    analysis_scope: AnalysisScope = AnalysisScope.SINGLE_CASE
    
    def register_evidence(self, evidence_id: str, evidence_data: Dict[str, Any]) -> None:
        """Register evidence for correlation analysis"""
        self.evidence_registry[evidence_id] = {
            "data": evidence_data,
            "registration_time": datetime.now().isoformat(),
            "correlation_status": "pending"
        }
    
    def correlate_all_evidence(self) -> List[EvidenceCorrelation]:
        """Correlate all registered evidence"""
        evidence_ids = list(self.evidence_registry.keys())
        correlations = []
        
        # Pairwise correlation analysis
        for i in range(len(evidence_ids)):
            for j in range(i + 1, len(evidence_ids)):
                correlation = self.correlate_evidence_pair(evidence_ids[i], evidence_ids[j])
                if correlation and correlation.confidence_score > 0.3:  # Minimum threshold
                    correlations.append(correlation)
        
        self.correlations.extend(correlations)
        self.build_correlation_matrix()
        return correlations
    
    def correlate_evidence_pair(self, evidence_a_id: str, evidence_b_id: str) -> Optional[EvidenceCorrelation]:
        """Correlate two specific evidence items"""
        if evidence_a_id not in self.evidence_registry or evidence_b_id not in self.evidence_registry:
            return None
        
        evidence_a = self.evidence_registry[evidence_a_id]["data"]
        evidence_b = self.evidence_registry[evidence_b_id]["data"]
        
        # Perform different types of correlation analysis
        correlations = {
            "temporal": self.analyze_temporal_correlation(evidence_a, evidence_b),
            "spatial": self.analyze_spatial_correlation(evidence_a, evidence_b),
            "semantic": self.analyze_semantic_correlation(evidence_a, evidence_b),
            "technical": self.analyze_technical_correlation(evidence_a, evidence_b)
        }
        
        # Find the strongest correlation type
        best_correlation_type = max(correlations.items(), key=lambda x: x[1])[0]
        best_score = correlations[best_correlation_type]
        
        if best_score > 0.1:  # Minimum correlation threshold
            correlation = EvidenceCorrelation(
                evidence_a_id=evidence_a_id,
                evidence_b_id=evidence_b_id,
                correlation_type=CorrelationType(best_correlation_type),
                confidence_score=best_score,
                correlation_metrics=correlations
            )
            correlation.update_link_strength()
            return correlation
        
        return None
    
    def analyze_temporal_correlation(self, evidence_a: Dict[str, Any], evidence_b: Dict[str, Any]) -> float:
        """Analyze temporal correlation between evidence items"""
        timestamp_a = evidence_a.get("timestamp")
        timestamp_b = evidence_b.get("timestamp")
        
        if not timestamp_a or not timestamp_b:
            return 0.0
        
        try:
            time_a = datetime.fromisoformat(timestamp_a) if isinstance(timestamp_a, str) else timestamp_a
            time_b = datetime.fromisoformat(timestamp_b) if isinstance(timestamp_b, str) else timestamp_b
            
            time_diff = abs((time_a - time_b).total_seconds())
            
            # Correlation decreases with time difference
            if time_diff < 60:  # Within 1 minute
                return 0.95
            elif time_diff < 3600:  # Within 1 hour
                return 0.8
            elif time_diff < 86400:  # Within 1 day
                return 0.6
            elif time_diff < 604800:  # Within 1 week
                return 0.4
            else:
                return 0.1
        except:
            return 0.0
    
    def analyze_spatial_correlation(self, evidence_a: Dict[str, Any], evidence_b: Dict[str, Any]) -> float:
        """Analyze spatial correlation between evidence items"""
        location_a = evidence_a.get("location") or evidence_a.get("geolocation")
        location_b = evidence_b.get("location") or evidence_b.get("geolocation")
        
        if not location_a or not location_b:
            return 0.0
        
        # If locations are text descriptions, try semantic comparison
        if isinstance(location_a, str) and isinstance(location_b, str):
            if location_a.lower() == location_b.lower():
                return 0.9
            elif any(word in location_b.lower() for word in location_a.lower().split()):
                return 0.6
            else:
                return 0.1
        
        # If locations are coordinates, calculate distance
        if isinstance(location_a, dict) and isinstance(location_b, dict):
            lat_a, lon_a = location_a.get("latitude"), location_a.get("longitude")
            lat_b, lon_b = location_b.get("latitude"), location_b.get("longitude")
            
            if all([lat_a, lon_a, lat_b, lon_b]):
                distance = self.calculate_distance(lat_a, lon_a, lat_b, lon_b)
                
                if distance < 100:  # Within 100 meters
                    return 0.95
                elif distance < 1000:  # Within 1 km
                    return 0.8
                elif distance < 10000:  # Within 10 km
                    return 0.6
                elif distance < 100000:  # Within 100 km
                    return 0.3
                else:
                    return 0.1
        
        return 0.0
    
    def analyze_semantic_correlation(self, evidence_a: Dict[str, Any], evidence_b: Dict[str, Any]) -> float:
        """Analyze semantic correlation between evidence items"""
        text_a = self.extract_text_content(evidence_a)
        text_b = self.extract_text_content(evidence_b)
        
        if not text_a or not text_b:
            return 0.0
        
        # Simple semantic similarity (would use more sophisticated NLP in practice)
        words_a = set(text_a.lower().split())
        words_b = set(text_b.lower().split())
        
        intersection = len(words_a.intersection(words_b))
        union = len(words_a.union(words_b))
        
        jaccard_similarity = intersection / union if union > 0 else 0.0
        
        return jaccard_similarity
    
    def analyze_technical_correlation(self, evidence_a: Dict[str, Any], evidence_b: Dict[str, Any]) -> float:
        """Analyze technical correlation between evidence items"""
        correlation_score = 0.0
        
        # Check file hashes
        hash_a = evidence_a.get("hash") or evidence_a.get("file_hash")
        hash_b = evidence_b.get("hash") or evidence_b.get("file_hash")
        
        if hash_a and hash_b:
            if hash_a == hash_b:
                correlation_score += 0.4
        
        # Check IP addresses
        ip_a = evidence_a.get("ip_address") or evidence_a.get("source_ip")
        ip_b = evidence_b.get("ip_address") or evidence_b.get("source_ip")
        
        if ip_a and ip_b:
            if ip_a == ip_b:
                correlation_score += 0.3
            elif self.same_subnet(ip_a, ip_b):
                correlation_score += 0.2
        
        # Check device identifiers
        device_a = evidence_a.get("device_id") or evidence_a.get("imei") or evidence_a.get("mac_address")
        device_b = evidence_b.get("device_id") or evidence_b.get("imei") or evidence_b.get("mac_address")
        
        if device_a and device_b and device_a == device_b:
            correlation_score += 0.3
        
        return min(correlation_score, 1.0)
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two coordinates in meters"""
        R = 6371000  # Earth's radius in meters
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat/2) * math.sin(delta_lat/2) +
             math.cos(lat1_rad) * math.cos(lat2_rad) *
             math.sin(delta_lon/2) * math.sin(delta_lon/2))
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    def extract_text_content(self, evidence: Dict[str, Any]) -> str:
        """Extract text content from evidence for semantic analysis"""
        text_fields = ["description", "content", "text", "message", "notes", "comments"]
        
        for field in text_fields:
            if field in evidence and evidence[field]:
                return str(evidence[field])
        
        return ""
    
    def same_subnet(self, ip1: str, ip2: str, subnet_mask: str = "255.255.255.0") -> bool:
        """Check if two IP addresses are in the same subnet"""
        # Simplified subnet check (would use proper IP library in practice)
        if "/" in ip1:  # CIDR notation
            ip1 = ip1.split("/")[0]
        if "/" in ip2:
            ip2 = ip2.split("/")[0]
        
        parts1 = ip1.split(".")[:3]  # First 3 octets for /24 subnet
        parts2 = ip2.split(".")[:3]
        
        return parts1 == parts2
    
    def build_correlation_matrix(self) -> None:
        """Build correlation matrix for all evidence pairs"""
        evidence_ids = list(self.evidence_registry.keys())
        
        # Initialize matrix
        for evidence_id in evidence_ids:
            self.correlation_matrix[evidence_id] = {}
            for other_id in evidence_ids:
                self.correlation_matrix[evidence_id][other_id] = 0.0
        
        # Fill matrix with correlation scores
        for correlation in self.correlations:
            score = correlation.confidence_score
            self.correlation_matrix[correlation.evidence_a_id][correlation.evidence_b_id] = score
            self.correlation_matrix[correlation.evidence_b_id][correlation.evidence_a_id] = score
    
    def identify_evidence_clusters(self) -> List[List[str]]:
        """Identify clusters of highly correlated evidence"""
        clusters = []
        processed_evidence = set()
        
        for evidence_id in self.evidence_registry.keys():
            if evidence_id in processed_evidence:
                continue
            
            cluster = self.build_cluster(evidence_id, processed_evidence)
            if len(cluster) > 1:
                clusters.append(cluster)
            processed_evidence.update(cluster)
        
        return clusters
    
    def build_cluster(self, start_evidence: str, processed: Set[str], threshold: float = 0.7) -> List[str]:
        """Build a cluster of evidence starting from a seed evidence"""
        cluster = [start_evidence]
        queue = [start_evidence]
        
        while queue:
            current = queue.pop(0)
            
            if current in self.correlation_matrix:
                for evidence_id, score in self.correlation_matrix[current].items():
                    if (evidence_id not in cluster and 
                        evidence_id not in processed and 
                        score >= threshold):
                        cluster.append(evidence_id)
                        queue.append(evidence_id)
        
        return cluster


@dataclass
class CrossPlatformAnalyzer:
    """Cross-platform evidence analysis system"""
    analyzer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    supported_platforms: List[str] = field(default_factory=list)
    platform_connectors: Dict[str, Any] = field(default_factory=dict)
    cross_links: List[CrossPlatformLink] = field(default_factory=list)
    
    def analyze_cross_platform_evidence(self, evidence_sources: Dict[str, List[Dict[str, Any]]]) -> List[CrossPlatformLink]:
        """Analyze evidence across multiple platforms"""
        links = []
        
        platforms = list(evidence_sources.keys())
        
        # Compare evidence between each pair of platforms
        for i in range(len(platforms)):
            for j in range(i + 1, len(platforms)):
                platform_a = platforms[i]
                platform_b = platforms[j]
                
                platform_links = self.find_cross_platform_links(
                    platform_a, evidence_sources[platform_a],
                    platform_b, evidence_sources[platform_b]
                )
                links.extend(platform_links)
        
        self.cross_links.extend(links)
        return links
    
    def find_cross_platform_links(self, platform_a: str, evidence_a: List[Dict[str, Any]],
                                 platform_b: str, evidence_b: List[Dict[str, Any]]) -> List[CrossPlatformLink]:
        """Find links between evidence from two platforms"""
        links = []
        
        for item_a in evidence_a:
            for item_b in evidence_b:
                link = self.evaluate_potential_link(platform_a, item_a, platform_b, item_b)
                if link and link.link_confidence > 0.5:
                    links.append(link)
        
        return links
    
    def evaluate_potential_link(self, platform_a: str, item_a: Dict[str, Any],
                               platform_b: str, item_b: Dict[str, Any]) -> Optional[CrossPlatformLink]:
        """Evaluate potential link between two evidence items"""
        linking_attributes = []
        confidence_factors = []
        
        # Check various linking attributes
        if self.check_user_identity_link(item_a, item_b):
            linking_attributes.append("user_identity")
            confidence_factors.append(0.8)
        
        if self.check_device_link(item_a, item_b):
            linking_attributes.append("device_identifier")
            confidence_factors.append(0.9)
        
        if self.check_content_similarity(item_a, item_b):
            linking_attributes.append("content_similarity")
            confidence_factors.append(0.7)
        
        if self.check_temporal_proximity(item_a, item_b):
            linking_attributes.append("temporal_proximity")
            confidence_factors.append(0.6)
        
        if linking_attributes:
            link = CrossPlatformLink(
                source_platform=platform_a,
                target_platform=platform_b,
                linking_attributes=linking_attributes,
                link_confidence=sum(confidence_factors) / len(confidence_factors)
            )
            return link
        
        return None
    
    def check_user_identity_link(self, item_a: Dict[str, Any], item_b: Dict[str, Any]) -> bool:
        """Check if items are linked by user identity"""
        identity_fields = ["username", "email", "phone", "user_id", "account_id"]
        
        for field in identity_fields:
            value_a = item_a.get(field)
            value_b = item_b.get(field)
            
            if value_a and value_b and value_a == value_b:
                return True
        
        return False
    
    def check_device_link(self, item_a: Dict[str, Any], item_b: Dict[str, Any]) -> bool:
        """Check if items are linked by device identifiers"""
        device_fields = ["device_id", "imei", "mac_address", "ip_address", "browser_fingerprint"]
        
        for field in device_fields:
            value_a = item_a.get(field)
            value_b = item_b.get(field)
            
            if value_a and value_b and value_a == value_b:
                return True
        
        return False
    
    def check_content_similarity(self, item_a: Dict[str, Any], item_b: Dict[str, Any]) -> bool:
        """Check if items have similar content"""
        # This would use more sophisticated content similarity algorithms
        content_a = item_a.get("content", "")
        content_b = item_b.get("content", "")
        
        if content_a and content_b:
            # Simple similarity check (would use NLP similarity in practice)
            words_a = set(content_a.lower().split())
            words_b = set(content_b.lower().split())
            
            if len(words_a) > 0 and len(words_b) > 0:
                similarity = len(words_a.intersection(words_b)) / len(words_a.union(words_b))
                return similarity > 0.6
        
        return False
    
    def check_temporal_proximity(self, item_a: Dict[str, Any], item_b: Dict[str, Any]) -> bool:
        """Check if items are temporally proximate"""
        timestamp_a = item_a.get("timestamp")
        timestamp_b = item_b.get("timestamp")
        
        if timestamp_a and timestamp_b:
            try:
                time_a = datetime.fromisoformat(timestamp_a) if isinstance(timestamp_a, str) else timestamp_a
                time_b = datetime.fromisoformat(timestamp_b) if isinstance(timestamp_b, str) else timestamp_b
                
                time_diff = abs((time_a - time_b).total_seconds())
                return time_diff < 3600  # Within 1 hour
            except:
                pass
        
        return False


@dataclass
class PatternRecognition:
    """Pattern recognition and analysis system"""
    recognizer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pattern_templates: List[Dict[str, Any]] = field(default_factory=list)
    learned_patterns: List[PatternDetection] = field(default_factory=list)
    recognition_algorithms: List[str] = field(default_factory=list)
    
    def detect_patterns(self, evidence_data: List[Dict[str, Any]]) -> List[PatternDetection]:
        """Detect patterns in evidence data"""
        detected_patterns = []
        
        # Detect different types of patterns
        detected_patterns.extend(self.detect_temporal_patterns(evidence_data))
        detected_patterns.extend(self.detect_behavioral_patterns(evidence_data))
        detected_patterns.extend(self.detect_communication_patterns(evidence_data))
        detected_patterns.extend(self.detect_movement_patterns(evidence_data))
        
        # Filter and rank patterns by strength
        significant_patterns = [p for p in detected_patterns if p.pattern_strength > 0.5]
        significant_patterns.sort(key=lambda x: x.pattern_strength, reverse=True)
        
        self.learned_patterns.extend(significant_patterns)
        return significant_patterns
    
    def detect_temporal_patterns(self, evidence_data: List[Dict[str, Any]]) -> List[PatternDetection]:
        """Detect temporal patterns in evidence"""
        patterns = []
        
        # Group evidence by time intervals and look for recurring patterns
        temporal_groups = self.group_by_time_intervals(evidence_data)
        
        for interval, items in temporal_groups.items():
            if len(items) >= 3:  # Minimum for pattern detection
                pattern = PatternDetection(
                    pattern_type=PatternType.TEMPORAL_PATTERN,
                    pattern_description=f"Recurring activity in {interval} time period",
                    evidence_items=[item.get("id", "") for item in items],
                    pattern_strength=self.calculate_temporal_pattern_strength(items)
                )
                patterns.append(pattern)
        
        return patterns
    
    def detect_behavioral_patterns(self, evidence_data: List[Dict[str, Any]]) -> List[PatternDetection]:
        """Detect behavioral patterns in evidence"""
        patterns = []
        
        # Analyze user behavior patterns
        behavior_sequences = self.extract_behavior_sequences(evidence_data)
        
        for sequence in behavior_sequences:
            if self.is_significant_pattern(sequence):
                pattern = PatternDetection(
                    pattern_type=PatternType.BEHAVIOR_PATTERN,
                    pattern_description=f"Behavioral sequence: {' -> '.join(sequence['actions'])}",
                    pattern_strength=sequence['strength']
                )
                patterns.append(pattern)
        
        return patterns
    
    def detect_communication_patterns(self, evidence_data: List[Dict[str, Any]]) -> List[PatternDetection]:
        """Detect communication patterns in evidence"""
        patterns = []
        
        # Analyze communication frequency, timing, and participants
        comm_data = [item for item in evidence_data if item.get("type") == "communication"]
        
        if len(comm_data) >= 5:  # Minimum for pattern analysis
            pattern = PatternDetection(
                pattern_type=PatternType.COMMUNICATION_PATTERN,
                pattern_description="Communication frequency pattern detected",
                evidence_items=[item.get("id", "") for item in comm_data],
                pattern_strength=self.calculate_communication_pattern_strength(comm_data)
            )
            patterns.append(pattern)
        
        return patterns
    
    def detect_movement_patterns(self, evidence_data: List[Dict[str, Any]]) -> List[PatternDetection]:
        """Detect movement patterns in evidence"""
        patterns = []
        
        # Analyze location data for movement patterns
        location_data = [item for item in evidence_data if item.get("location")]
        
        if len(location_data) >= 3:
            movement_pattern = self.analyze_movement_sequence(location_data)
            if movement_pattern["is_pattern"]:
                pattern = PatternDetection(
                    pattern_type=PatternType.MOVEMENT_PATTERN,
                    pattern_description=movement_pattern["description"],
                    evidence_items=[item.get("id", "") for item in location_data],
                    pattern_strength=movement_pattern["strength"]
                )
                patterns.append(pattern)
        
        return patterns
    
    def group_by_time_intervals(self, evidence_data: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group evidence by time intervals"""
        intervals = defaultdict(list)
        
        for item in evidence_data:
            timestamp = item.get("timestamp")
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp) if isinstance(timestamp, str) else timestamp
                    
                    # Group by hour of day
                    hour_key = f"hour_{dt.hour:02d}"
                    intervals[hour_key].append(item)
                    
                    # Group by day of week
                    day_key = f"day_{dt.strftime('%A')}"
                    intervals[day_key].append(item)
                    
                except:
                    continue
        
        return dict(intervals)
    
    def calculate_temporal_pattern_strength(self, items: List[Dict[str, Any]]) -> float:
        """Calculate strength of temporal pattern"""
        # Analyze regularity, frequency, and consistency
        if len(items) < 3:
            return 0.0
        
        # Simple calculation based on frequency (would be more sophisticated in practice)
        frequency_score = min(len(items) / 10.0, 1.0)  # Normalize to 0-1
        
        return frequency_score
    
    def extract_behavior_sequences(self, evidence_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract behavioral sequences from evidence"""
        sequences = []
        
        # This would analyze sequences of user actions
        # Placeholder implementation
        
        return sequences
    
    def is_significant_pattern(self, sequence: Dict[str, Any]) -> bool:
        """Check if a behavioral sequence represents a significant pattern"""
        return sequence.get("strength", 0) > 0.6
    
    def calculate_communication_pattern_strength(self, comm_data: List[Dict[str, Any]]) -> float:
        """Calculate strength of communication pattern"""
        # Analyze frequency, timing regularity, participant consistency
        if len(comm_data) < 3:
            return 0.0
        
        frequency_score = min(len(comm_data) / 20.0, 1.0)
        
        return frequency_score
    
    def analyze_movement_sequence(self, location_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze sequence of locations for movement patterns"""
        result = {
            "is_pattern": False,
            "description": "",
            "strength": 0.0
        }
        
        if len(location_data) >= 3:
            # Check for repetitive movement patterns
            unique_locations = len(set(str(item.get("location")) for item in location_data))
            total_locations = len(location_data)
            
            repetition_ratio = (total_locations - unique_locations) / total_locations
            
            if repetition_ratio > 0.3:  # 30% repetition
                result["is_pattern"] = True
                result["description"] = f"Repetitive movement pattern with {repetition_ratio:.1%} repetition"
                result["strength"] = repetition_ratio
        
        return result


# Utility functions for evidence correlation

def correlate_evidence_sources(evidence_sources: List[Dict[str, Any]], 
                             correlation_types: List[CorrelationType] = None) -> List[EvidenceCorrelation]:
    """Correlate evidence from multiple sources"""
    correlator = EvidenceCorrelator()
    
    # Register all evidence
    for i, evidence in enumerate(evidence_sources):
        evidence_id = evidence.get("id", f"evidence_{i}")
        correlator.register_evidence(evidence_id, evidence)
    
    # Perform correlation analysis
    correlations = correlator.correlate_all_evidence()
    
    return correlations


def identify_patterns(evidence_data: List[Dict[str, Any]], 
                     pattern_types: List[PatternType] = None) -> List[PatternDetection]:
    """Identify patterns in evidence data"""
    recognizer = PatternRecognition()
    
    patterns = recognizer.detect_patterns(evidence_data)
    
    # Filter by requested pattern types if specified
    if pattern_types:
        patterns = [p for p in patterns if p.pattern_type in pattern_types]
    
    return patterns


def analyze_relationships(evidence_registry: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze relationships between evidence items"""
    correlator = EvidenceCorrelator()
    
    # Register evidence
    for evidence_id, evidence_data in evidence_registry.items():
        correlator.register_evidence(evidence_id, evidence_data)
    
    # Perform analysis
    correlations = correlator.correlate_all_evidence()
    clusters = correlator.identify_evidence_clusters()
    
    relationship_analysis = {
        "total_correlations": len(correlations),
        "strong_correlations": len([c for c in correlations if c.link_strength in [LinkStrength.STRONG, LinkStrength.VERY_STRONG, LinkStrength.DEFINITIVE]]),
        "evidence_clusters": clusters,
        "correlation_matrix": correlator.correlation_matrix,
        "network_density": len(correlations) / (len(evidence_registry) * (len(evidence_registry) - 1) / 2) if len(evidence_registry) > 1 else 0
    }
    
    return relationship_analysis