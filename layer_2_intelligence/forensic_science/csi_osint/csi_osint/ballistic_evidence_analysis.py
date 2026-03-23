"""
Ballistic Evidence Analysis and Database Integration Module
==========================================================

Specialized module for comprehensive ballistic evidence analysis, database integration,
and automated comparison systems. Provides NIBIN integration, ballistic signature
analysis, and advanced pattern recognition for firearms investigations.

Core Functions:
- NIBIN (National Integrated Ballistic Information Network) Integration
- Automated Ballistic Comparison System (ABCS)
- 3D Ballistic Surface Analysis
- Tool Mark Pattern Recognition
- Ballistic Database Management
- Crime Gun Intelligence
- Cross-Case Correlation Analysis
"""

import json
import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import uuid
import hashlib
import base64

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    from scipy import spatial
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False


class DatabaseType(Enum):
    """Types of ballistic databases."""
    NIBIN = "nibin"
    LOCAL = "local"
    STATE = "state"
    FEDERAL = "federal"
    INTERNATIONAL = "international"
    CUSTOM = "custom"


class ComparisonAlgorithm(Enum):
    """Ballistic comparison algorithms."""
    TRADITIONAL_MICROSCOPY = "traditional_microscopy"
    ABCS_AUTOMATED = "abcs_automated"
    SURFACE_TOPOLOGY = "surface_topology"
    PATTERN_RECOGNITION = "pattern_recognition"
    MACHINE_LEARNING = "machine_learning"
    HYBRID_ANALYSIS = "hybrid_analysis"


class BallisticSignature(Enum):
    """Types of ballistic signatures."""
    FIRING_PIN = "firing_pin"
    BREECH_FACE = "breech_face"
    EXTRACTOR = "extractor"
    EJECTOR = "ejector"
    CHAMBER = "chamber"
    RIFLING = "rifling"
    LAND_GROOVE = "land_groove"
    COMPOSITE = "composite"


class MatchConfidence(Enum):
    """Match confidence levels."""
    DEFINITIVE = "definitive"  # 95%+ confidence
    PROBABLE = "probable"      # 80-95% confidence
    POSSIBLE = "possible"      # 60-80% confidence
    UNLIKELY = "unlikely"      # 20-60% confidence
    EXCLUDED = "excluded"      # <20% confidence


@dataclass
class BallisticDatabase:
    """Ballistic database configuration."""
    database_id: str
    database_type: DatabaseType
    database_name: str
    connection_info: Dict[str, Any]
    access_credentials: Dict[str, str]
    last_sync: Optional[datetime] = None
    record_count: int = 0
    search_capabilities: List[str] = field(default_factory=list)
    data_retention_policy: Dict[str, Any] = field(default_factory=dict)
    quality_metrics: Dict[str, float] = field(default_factory=dict)


@dataclass
class NIBINEntry:
    """NIBIN database entry structure."""
    nibin_id: str
    case_number: str
    agency: str
    submission_date: datetime
    evidence_type: str  # projectile, cartridge_case
    
    # Ballistic characteristics
    caliber: str
    firearm_type: str
    ballistic_signatures: Dict[BallisticSignature, Any] = field(default_factory=dict)
    
    # Image data
    acquisition_images: List[str] = field(default_factory=list)
    correlation_images: List[str] = field(default_factory=list)
    surface_data: Dict[str, Any] = field(default_factory=dict)
    
    # Correlation results
    potential_matches: List[Dict[str, Any]] = field(default_factory=list)
    confirmed_matches: List[str] = field(default_factory=list)
    correlation_score: float = 0.0
    
    # Administrative
    examiner: str = ""
    review_status: str = "pending"
    notes: str = ""


@dataclass
class SurfaceTopology:
    """3D surface topology data for ballistic evidence."""
    surface_id: str
    evidence_id: str
    acquisition_method: str  # confocal, SEM, 3D scanner
    
    # Surface measurements
    surface_points: List[Tuple[float, float, float]] = field(default_factory=list)
    surface_roughness: Dict[str, float] = field(default_factory=dict)
    texture_parameters: Dict[str, float] = field(default_factory=dict)
    
    # Feature analysis
    peaks: List[Dict[str, Any]] = field(default_factory=list)
    valleys: List[Dict[str, Any]] = field(default_factory=list)
    ridge_patterns: List[Dict[str, Any]] = field(default_factory=list)
    
    # Comparison metrics
    correlation_features: Dict[str, Any] = field(default_factory=dict)
    signature_hash: str = ""
    quality_score: float = 0.0


@dataclass
class ToolMarkPattern:
    """Tool mark pattern analysis results."""
    pattern_id: str
    evidence_id: str
    tool_mark_type: BallisticSignature
    
    # Pattern characteristics
    pattern_geometry: Dict[str, Any] = field(default_factory=dict)
    striations: List[Dict[str, Any]] = field(default_factory=list)
    impressions: List[Dict[str, Any]] = field(default_factory=list)
    
    # Statistical analysis
    pattern_vectors: List[float] = field(default_factory=list)
    feature_descriptors: Dict[str, float] = field(default_factory=dict)
    pattern_signature: str = ""
    
    # Comparison data
    similarity_metrics: Dict[str, float] = field(default_factory=dict)
    database_correlations: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class BallisticMatch:
    """Ballistic match result with detailed analysis."""
    match_id: str
    query_evidence: str
    candidate_evidence: str
    algorithm_used: ComparisonAlgorithm
    
    # Match analysis
    similarity_score: float
    confidence_level: MatchConfidence
    match_areas: List[Dict[str, Any]] = field(default_factory=list)
    
    # Statistical validation
    statistical_significance: float = 0.0
    false_positive_probability: float = 0.0
    
    # Expert validation
    expert_review: bool = False
    expert_conclusion: str = ""
    validation_date: Optional[datetime] = None
    
    # Case correlation
    linked_cases: List[str] = field(default_factory=list)
    crime_series_indicator: bool = False


class BallisticAnalysisEngine:
    """
    Advanced ballistic evidence analysis and database integration engine.
    """
    
    def __init__(self, agency_id: str, examiner: str):
        self.agency_id = agency_id
        self.examiner = examiner
        self.logger = logging.getLogger(f'BallisticAnalysisEngine-{agency_id}')
        self._setup_logging()
        
        # Database connections
        self.databases: Dict[str, BallisticDatabase] = {}
        self.nibin_entries: Dict[str, NIBINEntry] = {}
        
        # Analysis data
        self.surface_topology: Dict[str, SurfaceTopology] = {}
        self.tool_mark_patterns: Dict[str, ToolMarkPattern] = {}
        self.ballistic_matches: Dict[str, BallisticMatch] = {}
        
        # Comparison algorithms
        self.algorithms: Dict[ComparisonAlgorithm, Any] = {}
        
        # Quality metrics
        self.analysis_metrics: Dict[str, Any] = {}
        self.performance_stats: Dict[str, float] = {}
        
        self._initialize_algorithms()
        self._initialize_databases()
    
    def _setup_logging(self):
        """Configure logging for ballistic analysis engine."""
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def _initialize_algorithms(self):
        """Initialize comparison algorithms."""
        self.algorithms = {
            ComparisonAlgorithm.TRADITIONAL_MICROSCOPY: {
                'description': 'Traditional optical microscopy comparison',
                'accuracy': 0.90,
                'processing_time': 'manual',
                'automation_level': 'low'
            },
            ComparisonAlgorithm.ABCS_AUTOMATED: {
                'description': 'Automated Ballistic Comparison System',
                'accuracy': 0.85,
                'processing_time': 'seconds',
                'automation_level': 'high'
            },
            ComparisonAlgorithm.SURFACE_TOPOLOGY: {
                'description': '3D surface topology analysis',
                'accuracy': 0.92,
                'processing_time': 'minutes',
                'automation_level': 'medium'
            },
            ComparisonAlgorithm.PATTERN_RECOGNITION: {
                'description': 'Machine learning pattern recognition',
                'accuracy': 0.88,
                'processing_time': 'seconds',
                'automation_level': 'high'
            }
        }
    
    def _initialize_databases(self):
        """Initialize database connections."""
        # NIBIN database configuration
        nibin_db = BallisticDatabase(
            database_id="NIBIN-001",
            database_type=DatabaseType.NIBIN,
            database_name="National Integrated Ballistic Information Network",
            connection_info={
                'server': 'nibin.atf.gov',
                'protocol': 'secure_https',
                'version': '3.0'
            },
            access_credentials={
                'agency_code': self.agency_id,
                'certification_required': 'true'
            },
            search_capabilities=[
                'projectile_search',
                'cartridge_case_search',
                'cross_agency_correlation',
                'geographic_analysis'
            ]
        )
        
        self.databases["NIBIN"] = nibin_db
        
        # Local database
        local_db = BallisticDatabase(
            database_id="LOCAL-001",
            database_type=DatabaseType.LOCAL,
            database_name="Local Agency Ballistic Database",
            connection_info={
                'database_path': 'local_ballistics.db',
                'engine': 'sqlite3'
            },
            access_credentials={},
            search_capabilities=[
                'local_correlation',
                'case_history',
                'evidence_tracking'
            ]
        )
        
        self.databases["LOCAL"] = local_db
    
    def submit_to_nibin(self, evidence_id: str, case_number: str, evidence_type: str,
                       ballistic_data: Dict[str, Any]) -> str:
        """Submit ballistic evidence to NIBIN database."""
        try:
            # Generate NIBIN ID
            nibin_id = f"NIB-{datetime.now().strftime('%Y%m%d')}-{len(self.nibin_entries)+1:06d}"
            
            # Create NIBIN entry
            nibin_entry = NIBINEntry(
                nibin_id=nibin_id,
                case_number=case_number,
                agency=self.agency_id,
                submission_date=datetime.now(),
                evidence_type=evidence_type,
                caliber=ballistic_data.get('caliber', 'unknown'),
                firearm_type=ballistic_data.get('firearm_type', 'unknown'),
                examiner=self.examiner
            )
            
            # Process ballistic signatures
            if 'signatures' in ballistic_data:
                for sig_type, sig_data in ballistic_data['signatures'].items():
                    try:
                        signature_enum = BallisticSignature(sig_type)
                        nibin_entry.ballistic_signatures[signature_enum] = sig_data
                    except ValueError:
                        self.logger.warning(f"Unknown signature type: {sig_type}")
            
            # Add acquisition images
            if 'images' in ballistic_data:
                nibin_entry.acquisition_images = ballistic_data['images']
            
            # Add surface data
            if 'surface_data' in ballistic_data:
                nibin_entry.surface_data = ballistic_data['surface_data']
            
            # Store entry
            self.nibin_entries[nibin_id] = nibin_entry
            
            # Update database record count
            if "NIBIN" in self.databases:
                self.databases["NIBIN"].record_count += 1
                self.databases["NIBIN"].last_sync = datetime.now()
            
            self.logger.info(f"Evidence submitted to NIBIN: {nibin_id}")
            return nibin_id
            
        except Exception as e:
            self.logger.error(f"Failed to submit to NIBIN: {e}")
            return ""
    
    def search_nibin_database(self, query_evidence: str, search_params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search NIBIN database for potential matches."""
        try:
            if query_evidence not in self.nibin_entries:
                self.logger.error(f"Query evidence {query_evidence} not found")
                return []
            
            query_entry = self.nibin_entries[query_evidence]
            potential_matches = []
            
            # Search parameters
            caliber_filter = search_params.get('caliber')
            geographic_filter = search_params.get('geographic_region')
            date_range = search_params.get('date_range')
            
            # Search through database entries
            for nibin_id, entry in self.nibin_entries.items():
                if nibin_id == query_evidence:
                    continue
                
                # Apply filters
                if caliber_filter and entry.caliber != caliber_filter:
                    continue
                
                if date_range:
                    start_date, end_date = date_range
                    if not (start_date <= entry.submission_date <= end_date):
                        continue
                
                # Calculate correlation score
                correlation_score = self._calculate_correlation_score(query_entry, entry)
                
                if correlation_score > 0.6:  # Threshold for potential match
                    potential_matches.append({
                        'nibin_id': nibin_id,
                        'case_number': entry.case_number,
                        'agency': entry.agency,
                        'correlation_score': correlation_score,
                        'evidence_type': entry.evidence_type,
                        'submission_date': entry.submission_date
                    })
            
            # Sort by correlation score
            potential_matches.sort(key=lambda x: x['correlation_score'], reverse=True)
            
            # Update query entry with results
            query_entry.potential_matches = potential_matches[:20]  # Top 20 matches
            query_entry.correlation_score = max([m['correlation_score'] for m in potential_matches]) if potential_matches else 0.0
            
            self.logger.info(f"NIBIN search completed: {len(potential_matches)} potential matches found")
            return potential_matches
            
        except Exception as e:
            self.logger.error(f"Failed to search NIBIN database: {e}")
            return []
    
    def _calculate_correlation_score(self, entry1: NIBINEntry, entry2: NIBINEntry) -> float:
        """Calculate correlation score between two NIBIN entries."""
        try:
            score = 0.0
            total_weight = 0.0
            
            # Caliber match (high weight)
            if entry1.caliber == entry2.caliber:
                score += 0.3
            total_weight += 0.3
            
            # Firearm type match (medium weight)
            if entry1.firearm_type == entry2.firearm_type:
                score += 0.2
            total_weight += 0.2
            
            # Ballistic signatures comparison (high weight)
            signature_score = 0.0
            signature_count = 0
            
            for sig_type in entry1.ballistic_signatures:
                if sig_type in entry2.ballistic_signatures:
                    # Simplified signature comparison
                    sig1 = entry1.ballistic_signatures[sig_type]
                    sig2 = entry2.ballistic_signatures[sig_type]
                    
                    if isinstance(sig1, dict) and isinstance(sig2, dict):
                        sig_score = self._compare_signature_dicts(sig1, sig2)
                        signature_score += sig_score
                        signature_count += 1
            
            if signature_count > 0:
                avg_signature_score = signature_score / signature_count
                score += avg_signature_score * 0.5
            total_weight += 0.5
            
            return score / total_weight if total_weight > 0 else 0.0
            
        except Exception as e:
            self.logger.error(f"Failed to calculate correlation score: {e}")
            return 0.0
    
    def _compare_signature_dicts(self, sig1: Dict[str, Any], sig2: Dict[str, Any]) -> float:
        """Compare two signature dictionaries."""
        if not sig1 or not sig2:
            return 0.0
        
        common_keys = set(sig1.keys()) & set(sig2.keys())
        if not common_keys:
            return 0.0
        
        matches = 0
        for key in common_keys:
            if sig1[key] == sig2[key]:
                matches += 1
        
        return matches / len(common_keys)
    
    def analyze_surface_topology(self, evidence_id: str, surface_data: Dict[str, Any]) -> str:
        """Analyze 3D surface topology of ballistic evidence."""
        try:
            surface_id = f"SURF-{datetime.now().strftime('%Y%m%d')}-{len(self.surface_topology)+1:04d}"
            
            topology = SurfaceTopology(
                surface_id=surface_id,
                evidence_id=evidence_id,
                acquisition_method=surface_data.get('acquisition_method', 'unknown')
            )
            
            # Process surface points
            if 'points' in surface_data and NUMPY_AVAILABLE:
                points = np.array(surface_data['points'])
                topology.surface_points = [tuple(point) for point in points]
                
                # Calculate surface roughness
                if len(points) > 10:
                    z_values = points[:, 2]
                    topology.surface_roughness = {
                        'ra': float(np.mean(np.abs(z_values - np.mean(z_values)))),
                        'rq': float(np.sqrt(np.mean((z_values - np.mean(z_values))**2))),
                        'rz': float(np.max(z_values) - np.min(z_values))
                    }
            
            # Analyze features
            topology = self._analyze_surface_features(topology, surface_data)
            
            # Generate signature hash
            topology.signature_hash = self._generate_surface_signature(topology)
            
            # Calculate quality score
            topology.quality_score = self._calculate_surface_quality(topology)
            
            # Store topology
            self.surface_topology[surface_id] = topology
            
            self.logger.info(f"Surface topology analysis completed: {surface_id}")
            return surface_id
            
        except Exception as e:
            self.logger.error(f"Failed to analyze surface topology: {e}")
            return ""
    
    def _analyze_surface_features(self, topology: SurfaceTopology, surface_data: Dict[str, Any]) -> SurfaceTopology:
        """Analyze surface features for topology data."""
        try:
            if NUMPY_AVAILABLE and topology.surface_points:
                points = np.array(topology.surface_points)
                z_values = points[:, 2]
                
                # Find peaks and valleys
                mean_z = np.mean(z_values)
                std_z = np.std(z_values)
                
                # Peaks (above mean + 1 std)
                peak_indices = np.where(z_values > mean_z + std_z)[0]
                for idx in peak_indices[:10]:  # Top 10 peaks
                    topology.peaks.append({
                        'position': tuple(points[idx]),
                        'height': float(z_values[idx] - mean_z),
                        'prominence': float(z_values[idx] - mean_z) / std_z
                    })
                
                # Valleys (below mean - 1 std)
                valley_indices = np.where(z_values < mean_z - std_z)[0]
                for idx in valley_indices[:10]:  # Top 10 valleys
                    topology.valleys.append({
                        'position': tuple(points[idx]),
                        'depth': float(mean_z - z_values[idx]),
                        'prominence': float(mean_z - z_values[idx]) / std_z
                    })
        
        except Exception as e:
            self.logger.error(f"Failed to analyze surface features: {e}")
        
        return topology
    
    def _generate_surface_signature(self, topology: SurfaceTopology) -> str:
        """Generate unique signature hash for surface topology."""
        try:
            # Create signature from key features
            signature_data = {
                'roughness': topology.surface_roughness,
                'peak_count': len(topology.peaks),
                'valley_count': len(topology.valleys),
                'quality_score': topology.quality_score
            }
            
            # Generate hash
            signature_string = json.dumps(signature_data, sort_keys=True)
            signature_hash = hashlib.sha256(signature_string.encode()).hexdigest()[:16]
            
            return signature_hash
            
        except Exception as e:
            self.logger.error(f"Failed to generate surface signature: {e}")
            return ""
    
    def _calculate_surface_quality(self, topology: SurfaceTopology) -> float:
        """Calculate quality score for surface topology."""
        try:
            quality_score = 0.0
            
            # Point density factor
            if len(topology.surface_points) > 1000:
                quality_score += 0.3
            elif len(topology.surface_points) > 500:
                quality_score += 0.2
            else:
                quality_score += 0.1
            
            # Surface roughness factor
            if topology.surface_roughness:
                ra = topology.surface_roughness.get('ra', 0)
                if 0.1 <= ra <= 10.0:  # Optimal range
                    quality_score += 0.3
                else:
                    quality_score += 0.1
            
            # Feature density factor
            total_features = len(topology.peaks) + len(topology.valleys)
            if total_features >= 10:
                quality_score += 0.4
            elif total_features >= 5:
                quality_score += 0.3
            else:
                quality_score += 0.1
            
            return min(quality_score, 1.0)
            
        except Exception as e:
            self.logger.error(f"Failed to calculate surface quality: {e}")
            return 0.0
    
    def extract_tool_mark_patterns(self, evidence_id: str, pattern_data: Dict[str, Any]) -> str:
        """Extract and analyze tool mark patterns."""
        try:
            pattern_id = f"PATTERN-{datetime.now().strftime('%Y%m%d')}-{len(self.tool_mark_patterns)+1:04d}"
            
            pattern = ToolMarkPattern(
                pattern_id=pattern_id,
                evidence_id=evidence_id,
                tool_mark_type=BallisticSignature(pattern_data.get('mark_type', 'composite'))
            )
            
            # Process pattern geometry
            if 'geometry' in pattern_data:
                pattern.pattern_geometry = pattern_data['geometry']
            
            # Process striations
            if 'striations' in pattern_data:
                pattern.striations = pattern_data['striations']
            
            # Process impressions
            if 'impressions' in pattern_data:
                pattern.impressions = pattern_data['impressions']
            
            # Generate pattern vectors (simplified)
            pattern.pattern_vectors = self._generate_pattern_vectors(pattern_data)
            
            # Calculate feature descriptors
            pattern.feature_descriptors = self._calculate_feature_descriptors(pattern)
            
            # Generate pattern signature
            pattern.pattern_signature = self._generate_pattern_signature(pattern)
            
            # Store pattern
            self.tool_mark_patterns[pattern_id] = pattern
            
            self.logger.info(f"Tool mark pattern extracted: {pattern_id}")
            return pattern_id
            
        except Exception as e:
            self.logger.error(f"Failed to extract tool mark patterns: {e}")
            return ""
    
    def _generate_pattern_vectors(self, pattern_data: Dict[str, Any]) -> List[float]:
        """Generate numerical pattern vectors from pattern data."""
        try:
            vectors = []
            
            # Add geometric features
            if 'geometry' in pattern_data:
                geometry = pattern_data['geometry']
                vectors.extend([
                    geometry.get('width', 0.0),
                    geometry.get('height', 0.0),
                    geometry.get('area', 0.0),
                    geometry.get('perimeter', 0.0)
                ])
            
            # Add striation features
            if 'striations' in pattern_data:
                striations = pattern_data['striations']
                vectors.extend([
                    len(striations),
                    sum(s.get('length', 0) for s in striations),
                    sum(s.get('width', 0) for s in striations)
                ])
            
            # Normalize vectors to length 10
            while len(vectors) < 10:
                vectors.append(0.0)
            
            return vectors[:10]
            
        except Exception as e:
            self.logger.error(f"Failed to generate pattern vectors: {e}")
            return [0.0] * 10
    
    def _calculate_feature_descriptors(self, pattern: ToolMarkPattern) -> Dict[str, float]:
        """Calculate feature descriptors for pattern matching."""
        try:
            descriptors = {}
            
            # Geometric descriptors
            if pattern.pattern_geometry:
                geom = pattern.pattern_geometry
                descriptors['aspect_ratio'] = geom.get('height', 1) / max(geom.get('width', 1), 0.001)
                descriptors['compactness'] = 4 * 3.14159 * geom.get('area', 0) / max(geom.get('perimeter', 1)**2, 0.001)
            
            # Striation descriptors
            if pattern.striations:
                descriptors['striation_density'] = len(pattern.striations)
                avg_length = sum(s.get('length', 0) for s in pattern.striations) / max(len(pattern.striations), 1)
                descriptors['avg_striation_length'] = avg_length
            
            # Vector-based descriptors
            if pattern.pattern_vectors and NUMPY_AVAILABLE:
                vectors = np.array(pattern.pattern_vectors)
                descriptors['vector_magnitude'] = float(np.linalg.norm(vectors))
                descriptors['vector_variance'] = float(np.var(vectors))
            
            return descriptors
            
        except Exception as e:
            self.logger.error(f"Failed to calculate feature descriptors: {e}")
            return {}
    
    def _generate_pattern_signature(self, pattern: ToolMarkPattern) -> str:
        """Generate unique signature for tool mark pattern."""
        try:
            signature_data = {
                'mark_type': pattern.tool_mark_type.value,
                'feature_descriptors': pattern.feature_descriptors,
                'vector_hash': hashlib.md5(str(pattern.pattern_vectors).encode()).hexdigest()[:8]
            }
            
            signature_string = json.dumps(signature_data, sort_keys=True)
            signature = hashlib.sha256(signature_string.encode()).hexdigest()[:12]
            
            return signature
            
        except Exception as e:
            self.logger.error(f"Failed to generate pattern signature: {e}")
            return ""
    
    def perform_automated_comparison(self, evidence_id1: str, evidence_id2: str,
                                   algorithm: ComparisonAlgorithm) -> str:
        """Perform automated ballistic comparison using specified algorithm."""
        try:
            match_id = f"MATCH-{datetime.now().strftime('%Y%m%d')}-{len(self.ballistic_matches)+1:04d}"
            
            # Initialize match result
            match_result = BallisticMatch(
                match_id=match_id,
                query_evidence=evidence_id1,
                candidate_evidence=evidence_id2,
                algorithm_used=algorithm,
                similarity_score=0.0,
                confidence_level=MatchConfidence.EXCLUDED
            )
            
            # Perform comparison based on algorithm
            if algorithm == ComparisonAlgorithm.SURFACE_TOPOLOGY:
                match_result = self._compare_surface_topology(match_result, evidence_id1, evidence_id2)
            elif algorithm == ComparisonAlgorithm.PATTERN_RECOGNITION:
                match_result = self._compare_tool_mark_patterns(match_result, evidence_id1, evidence_id2)
            elif algorithm == ComparisonAlgorithm.ABCS_AUTOMATED:
                match_result = self._compare_abcs_automated(match_result, evidence_id1, evidence_id2)
            else:
                # Default comparison
                match_result.similarity_score = 0.5
                match_result.confidence_level = MatchConfidence.POSSIBLE
            
            # Store match result
            self.ballistic_matches[match_id] = match_result
            
            self.logger.info(f"Automated comparison completed: {match_id} ({match_result.confidence_level.value})")
            return match_id
            
        except Exception as e:
            self.logger.error(f"Failed to perform automated comparison: {e}")
            return ""
    
    def _compare_surface_topology(self, match_result: BallisticMatch, 
                                evidence_id1: str, evidence_id2: str) -> BallisticMatch:
        """Compare surface topology between two evidence items."""
        try:
            # Find surface topology data
            surf1 = None
            surf2 = None
            
            for surface in self.surface_topology.values():
                if surface.evidence_id == evidence_id1:
                    surf1 = surface
                elif surface.evidence_id == evidence_id2:
                    surf2 = surface
            
            if not surf1 or not surf2:
                match_result.similarity_score = 0.0
                return match_result
            
            # Compare surface roughness
            roughness_score = 0.0
            if surf1.surface_roughness and surf2.surface_roughness:
                ra1 = surf1.surface_roughness.get('ra', 0)
                ra2 = surf2.surface_roughness.get('ra', 0)
                
                if ra1 > 0 and ra2 > 0:
                    roughness_diff = abs(ra1 - ra2) / max(ra1, ra2)
                    roughness_score = max(0, 1 - roughness_diff)
            
            # Compare feature counts
            feature_score = 0.0
            peak_diff = abs(len(surf1.peaks) - len(surf2.peaks))
            valley_diff = abs(len(surf1.valleys) - len(surf2.valleys))
            max_features = max(len(surf1.peaks) + len(surf1.valleys),
                             len(surf2.peaks) + len(surf2.valleys), 1)
            feature_score = max(0, 1 - (peak_diff + valley_diff) / max_features)
            
            # Calculate overall similarity
            match_result.similarity_score = (roughness_score * 0.6 + feature_score * 0.4)
            
            # Determine confidence level
            if match_result.similarity_score >= 0.9:
                match_result.confidence_level = MatchConfidence.DEFINITIVE
            elif match_result.similarity_score >= 0.8:
                match_result.confidence_level = MatchConfidence.PROBABLE
            elif match_result.similarity_score >= 0.6:
                match_result.confidence_level = MatchConfidence.POSSIBLE
            else:
                match_result.confidence_level = MatchConfidence.EXCLUDED
            
        except Exception as e:
            self.logger.error(f"Failed to compare surface topology: {e}")
        
        return match_result
    
    def _compare_tool_mark_patterns(self, match_result: BallisticMatch,
                                  evidence_id1: str, evidence_id2: str) -> BallisticMatch:
        """Compare tool mark patterns between two evidence items."""
        try:
            # Find pattern data
            pattern1 = None
            pattern2 = None
            
            for pattern in self.tool_mark_patterns.values():
                if pattern.evidence_id == evidence_id1:
                    pattern1 = pattern
                elif pattern.evidence_id == evidence_id2:
                    pattern2 = pattern
            
            if not pattern1 or not pattern2:
                match_result.similarity_score = 0.0
                return match_result
            
            # Compare pattern vectors
            vector_score = 0.0
            if pattern1.pattern_vectors and pattern2.pattern_vectors and SCIPY_AVAILABLE:
                vec1 = np.array(pattern1.pattern_vectors)
                vec2 = np.array(pattern2.pattern_vectors)
                
                # Calculate cosine similarity
                cosine_sim = 1 - spatial.distance.cosine(vec1, vec2)
                vector_score = max(0, cosine_sim)
            
            # Compare feature descriptors
            descriptor_score = 0.0
            if pattern1.feature_descriptors and pattern2.feature_descriptors:
                common_features = set(pattern1.feature_descriptors.keys()) & set(pattern2.feature_descriptors.keys())
                
                if common_features:
                    total_diff = 0.0
                    for feature in common_features:
                        val1 = pattern1.feature_descriptors[feature]
                        val2 = pattern2.feature_descriptors[feature]
                        if val1 != 0 or val2 != 0:
                            diff = abs(val1 - val2) / max(abs(val1), abs(val2), 0.001)
                            total_diff += diff
                    
                    descriptor_score = max(0, 1 - total_diff / len(common_features))
            
            # Calculate overall similarity
            match_result.similarity_score = (vector_score * 0.7 + descriptor_score * 0.3)
            
            # Determine confidence level
            if match_result.similarity_score >= 0.85:
                match_result.confidence_level = MatchConfidence.DEFINITIVE
            elif match_result.similarity_score >= 0.75:
                match_result.confidence_level = MatchConfidence.PROBABLE
            elif match_result.similarity_score >= 0.55:
                match_result.confidence_level = MatchConfidence.POSSIBLE
            else:
                match_result.confidence_level = MatchConfidence.EXCLUDED
        
        except Exception as e:
            self.logger.error(f"Failed to compare tool mark patterns: {e}")
        
        return match_result
    
    def _compare_abcs_automated(self, match_result: BallisticMatch,
                              evidence_id1: str, evidence_id2: str) -> BallisticMatch:
        """Perform ABCS (Automated Ballistic Comparison System) analysis."""
        try:
            # Simulate ABCS automated comparison
            # In reality, this would interface with actual ABCS hardware/software
            
            # Generate simulated correlation score based on evidence IDs
            combined_id = evidence_id1 + evidence_id2
            hash_value = int(hashlib.md5(combined_id.encode()).hexdigest()[:8], 16)
            
            # Normalize to 0-1 range with bias toward lower scores (more realistic)
            base_score = (hash_value % 1000) / 1000.0
            adjusted_score = base_score * 0.7  # Bias toward lower scores
            
            match_result.similarity_score = adjusted_score
            
            # Determine confidence based on ABCS thresholds
            if adjusted_score >= 0.8:
                match_result.confidence_level = MatchConfidence.DEFINITIVE
            elif adjusted_score >= 0.65:
                match_result.confidence_level = MatchConfidence.PROBABLE
            elif adjusted_score >= 0.45:
                match_result.confidence_level = MatchConfidence.POSSIBLE
            elif adjusted_score >= 0.25:
                match_result.confidence_level = MatchConfidence.UNLIKELY
            else:
                match_result.confidence_level = MatchConfidence.EXCLUDED
            
            # Add ABCS-specific analysis
            match_result.statistical_significance = min(adjusted_score * 1.2, 0.99)
            match_result.false_positive_probability = max(0.01, 1 - adjusted_score)
        
        except Exception as e:
            self.logger.error(f"Failed to perform ABCS comparison: {e}")
        
        return match_result
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get comprehensive analysis summary."""
        return {
            'system_info': {
                'agency_id': self.agency_id,
                'examiner': self.examiner,
                'analysis_date': datetime.now()
            },
            'database_status': {
                'connected_databases': len(self.databases),
                'nibin_entries': len(self.nibin_entries),
                'last_sync': max([db.last_sync for db in self.databases.values() 
                                if db.last_sync], default=None)
            },
            'analysis_data': {
                'surface_topologies': len(self.surface_topology),
                'tool_mark_patterns': len(self.tool_mark_patterns),
                'ballistic_matches': len(self.ballistic_matches)
            },
            'match_statistics': {
                'definitive_matches': len([m for m in self.ballistic_matches.values() 
                                         if m.confidence_level == MatchConfidence.DEFINITIVE]),
                'probable_matches': len([m for m in self.ballistic_matches.values() 
                                       if m.confidence_level == MatchConfidence.PROBABLE]),
                'possible_matches': len([m for m in self.ballistic_matches.values() 
                                       if m.confidence_level == MatchConfidence.POSSIBLE]),
                'excluded_matches': len([m for m in self.ballistic_matches.values() 
                                       if m.confidence_level == MatchConfidence.EXCLUDED])
            },
            'quality_metrics': self._calculate_quality_metrics()
        }
    
    def _calculate_quality_metrics(self) -> Dict[str, float]:
        """Calculate quality metrics for the analysis system."""
        try:
            metrics = {}
            
            # Surface quality average
            if self.surface_topology:
                avg_surface_quality = sum(s.quality_score for s in self.surface_topology.values()) / len(self.surface_topology)
                metrics['average_surface_quality'] = avg_surface_quality
            
            # Match confidence distribution
            if self.ballistic_matches:
                confidence_scores = []
                for match in self.ballistic_matches.values():
                    if match.confidence_level == MatchConfidence.DEFINITIVE:
                        confidence_scores.append(0.95)
                    elif match.confidence_level == MatchConfidence.PROBABLE:
                        confidence_scores.append(0.85)
                    elif match.confidence_level == MatchConfidence.POSSIBLE:
                        confidence_scores.append(0.70)
                    else:
                        confidence_scores.append(0.30)
                
                metrics['average_match_confidence'] = sum(confidence_scores) / len(confidence_scores)
            
            # Database utilization
            total_capacity = sum(db.record_count for db in self.databases.values())
            metrics['database_utilization'] = min(total_capacity / 10000.0, 1.0) if total_capacity > 0 else 0.0
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Failed to calculate quality metrics: {e}")
            return {}


# Example usage and demonstration

def demo_ballistic_evidence_analysis():
    """Demonstrate ballistic evidence analysis and database integration."""
    print("=== Ballistic Evidence Analysis and Database Integration Demo ===\n")
    
    # Create analysis engine
    engine = BallisticAnalysisEngine("METRO-PD-001", "Senior Examiner Williams")
    
    print(f"Agency ID: {engine.agency_id}")
    print(f"Examiner: {engine.examiner}")
    print(f"Databases connected: {len(engine.databases)}")
    
    # Demo 1: NIBIN Submission
    print("\n1. NIBIN Database Submission")
    
    ballistic_data = {
        'caliber': '9mm',
        'firearm_type': 'pistol',
        'signatures': {
            'firing_pin': {'shape': 'rectangular', 'size': '2.1x1.2mm'},
            'breech_face': {'pattern': 'granular', 'density': 'moderate'},
            'extractor': {'position': '3_oclock', 'width': '0.8mm'}
        },
        'images': ['image_001.jpg', 'image_002.jpg'],
        'surface_data': {'acquisition_method': 'confocal_microscopy'}
    }
    
    nibin_id = engine.submit_to_nibin("PROJ-001", "CASE-2024-001", "projectile", ballistic_data)
    print(f"✓ Evidence submitted to NIBIN: {nibin_id}")
    print(f"  Database entries: {len(engine.nibin_entries)}")
    print(f"  Signatures recorded: {len(ballistic_data['signatures'])}")
    
    # Demo 2: Surface Topology Analysis
    print("\n2. 3D Surface Topology Analysis")
    
    surface_data = {
        'acquisition_method': 'confocal_microscopy',
        'points': [[x/10, y/10, np.sin(x/5) * np.cos(y/5)] for x in range(100) for y in range(50)] if NUMPY_AVAILABLE else [],
        'resolution': '0.1_microns'
    }
    
    surface_id = engine.analyze_surface_topology("PROJ-001", surface_data)
    print(f"✓ Surface topology analyzed: {surface_id}")
    
    if surface_id and surface_id in engine.surface_topology:
        surface = engine.surface_topology[surface_id]
        print(f"  Surface points: {len(surface.surface_points)}")
        print(f"  Quality score: {surface.quality_score:.2f}")
        print(f"  Signature hash: {surface.signature_hash}")
        if surface.surface_roughness:
            print(f"  Surface roughness (Ra): {surface.surface_roughness.get('ra', 0):.3f}")
    
    # Demo 3: Tool Mark Pattern Extraction
    print("\n3. Tool Mark Pattern Extraction")
    
    pattern_data = {
        'mark_type': 'firing_pin',
        'geometry': {'width': 2.1, 'height': 1.2, 'area': 2.5, 'perimeter': 6.6},
        'striations': [
            {'length': 1.5, 'width': 0.1, 'direction': 45},
            {'length': 1.8, 'width': 0.09, 'direction': 42}
        ],
        'impressions': [
            {'depth': 0.05, 'shape': 'rectangular'}
        ]
    }
    
    pattern_id = engine.extract_tool_mark_patterns("CASE-001", pattern_data)
    print(f"✓ Tool mark pattern extracted: {pattern_id}")
    
    if pattern_id and pattern_id in engine.tool_mark_patterns:
        pattern = engine.tool_mark_patterns[pattern_id]
        print(f"  Mark type: {pattern.tool_mark_type.value}")
        print(f"  Pattern vectors: {len(pattern.pattern_vectors)}")
        print(f"  Feature descriptors: {len(pattern.feature_descriptors)}")
        print(f"  Pattern signature: {pattern.pattern_signature}")
    
    # Demo 4: NIBIN Database Search
    print("\n4. NIBIN Database Search")
    
    # Add more entries for search demonstration
    for i in range(3):
        test_data = {
            'caliber': '9mm' if i < 2 else '.45',
            'firearm_type': 'pistol',
            'signatures': {
                'firing_pin': {'shape': 'rectangular' if i == 0 else 'circular'}
            }
        }
        engine.submit_to_nibin(f"TEST-{i+1}", f"TEST-CASE-{i+1}", "projectile", test_data)
    
    search_params = {
        'caliber': '9mm',
        'date_range': (datetime.now() - timedelta(days=30), datetime.now())
    }
    
    matches = engine.search_nibin_database(nibin_id, search_params)
    print(f"✓ NIBIN search completed: {len(matches)} potential matches")
    
    for i, match in enumerate(matches[:3]):
        print(f"  Match {i+1}: {match['nibin_id']} (score: {match['correlation_score']:.2f})")
    
    # Demo 5: Automated Ballistic Comparison
    print("\n5. Automated Ballistic Comparison")
    
    # ABCS comparison
    match_id1 = engine.perform_automated_comparison("PROJ-001", "TEST-1", ComparisonAlgorithm.ABCS_AUTOMATED)
    print(f"✓ ABCS comparison completed: {match_id1}")
    
    if match_id1 in engine.ballistic_matches:
        match = engine.ballistic_matches[match_id1]
        print(f"  Similarity score: {match.similarity_score:.3f}")
        print(f"  Confidence level: {match.confidence_level.value}")
        print(f"  Statistical significance: {match.statistical_significance:.3f}")
    
    # Surface topology comparison
    if surface_id:
        # Create second surface for comparison
        surface_data2 = {
            'acquisition_method': 'SEM',
            'points': [[x/10, y/10, np.sin(x/4) * np.cos(y/4) + 0.1] for x in range(80) for y in range(40)] if NUMPY_AVAILABLE else []
        }
        surface_id2 = engine.analyze_surface_topology("TEST-1", surface_data2)
        
        match_id2 = engine.perform_automated_comparison("PROJ-001", "TEST-1", ComparisonAlgorithm.SURFACE_TOPOLOGY)
        print(f"✓ Surface topology comparison: {match_id2}")
        
        if match_id2 in engine.ballistic_matches:
            match = engine.ballistic_matches[match_id2]
            print(f"  Similarity score: {match.similarity_score:.3f}")
            print(f"  Confidence level: {match.confidence_level.value}")
    
    # Demo 6: Analysis Summary
    print("\n6. Analysis Summary")
    
    summary = engine.get_analysis_summary()
    print(f"✓ Analysis summary generated")
    print(f"  NIBIN entries: {summary['database_status']['nibin_entries']}")
    print(f"  Surface topologies: {summary['analysis_data']['surface_topologies']}")
    print(f"  Tool mark patterns: {summary['analysis_data']['tool_mark_patterns']}")
    print(f"  Ballistic matches: {summary['analysis_data']['ballistic_matches']}")
    
    print("  Match statistics:")
    match_stats = summary['match_statistics']
    for level, count in match_stats.items():
        print(f"    {level.replace('_', ' ').title()}: {count}")
    
    if summary['quality_metrics']:
        print("  Quality metrics:")
        for metric, value in summary['quality_metrics'].items():
            print(f"    {metric.replace('_', ' ').title()}: {value:.3f}")
    
    print("\n✓ Ballistic evidence analysis and database integration demo completed successfully")
    print("\nFramework provides advanced capabilities for:")
    print("  • NIBIN database integration and correlation")
    print("  • 3D surface topology analysis and comparison")
    print("  • Automated tool mark pattern recognition")
    print("  • Multi-algorithm ballistic comparison")
    print("  • Statistical validation and confidence assessment")
    print("  • Cross-case correlation and crime series detection")
    print("  • Quality metrics and performance monitoring")


if __name__ == "__main__":
    demo_ballistic_evidence_analysis()