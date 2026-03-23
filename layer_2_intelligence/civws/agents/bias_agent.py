"""
BiasAgent - Computes Bias Distortion Index (BDI)
Detects cognitive/emotional bias warping crowd perception.
"""

from typing import List, Dict, Optional
from ..schemas import (
    BiasDistortionIndex,
    BiasAnalysis,
    PerceptionDistortion,
)


class BiasAgent:
    """
    Detects and quantifies bias distorting crowd perception.
    Produces BDI (Bias Distortion Index).
    """
    
    def __init__(self, distortion_threshold: float = 0.6):
        self.distortion_threshold = distortion_threshold
    
    def compute_bdi(
        self,
        emotional_skew: float = 0.0,
        echo_chamber_density: float = 0.0,
        identity_alignment_bias: float = 0.0,
        platform_bias_factor: float = 0.0
    ) -> BiasDistortionIndex:
        """
        Compute Bias Distortion Index from component biases.
        
        Args:
            emotional_skew: Emotional vs rational content (0.0 to 1.0)
            echo_chamber_density: How insular the discussion is (0.0 to 1.0)
            identity_alignment_bias: Tribal thinking strength (0.0 to 1.0)
            platform_bias_factor: Platform-specific distortion (0.0 to 1.0)
        
        Returns:
            BiasDistortionIndex with overall distortion score
        """
        # Compute overall distortion (weighted average)
        weights = {
            'emotional': 0.3,
            'echo_chamber': 0.3,
            'identity': 0.25,
            'platform': 0.15
        }
        
        overall_distortion = (
            emotional_skew * weights['emotional'] +
            echo_chamber_density * weights['echo_chamber'] +
            identity_alignment_bias * weights['identity'] +
            platform_bias_factor * weights['platform']
        )
        
        # Build distortion type map
        distortion_types = {}
        if emotional_skew > 0.3:
            distortion_types[PerceptionDistortion.EMOTIONAL_SKEW] = emotional_skew
        if echo_chamber_density > 0.4:
            distortion_types[PerceptionDistortion.ECHO_CHAMBER] = echo_chamber_density
        if identity_alignment_bias > 0.4:
            distortion_types[PerceptionDistortion.IDENTITY_ALIGNMENT] = identity_alignment_bias
        if platform_bias_factor > 0.3:
            distortion_types[PerceptionDistortion.PLATFORM_BIAS] = platform_bias_factor
        
        # Generate mitigation suggestions
        mitigations = []
        if emotional_skew > 0.6:
            mitigations.append("Seek rational counter-analysis")
        if echo_chamber_density > 0.6:
            mitigations.append("Cross-platform validation required")
        if identity_alignment_bias > 0.6:
            mitigations.append("Tribal bias detected - seek diverse perspectives")
        if platform_bias_factor > 0.5:
            mitigations.append("Platform algorithmic bias likely - verify external sources")
        
        return BiasDistortionIndex(
            overall_distortion=overall_distortion,
            distortion_types=distortion_types,
            emotional_skew_magnitude=emotional_skew,
            echo_chamber_density=echo_chamber_density,
            identity_alignment_bias=identity_alignment_bias,
            platform_bias_factor=platform_bias_factor,
            mitigation_suggestions=mitigations
        )
    
    def analyze(
        self,
        crowd_data: Dict[str, any],
        detect_coordination: bool = True
    ) -> BiasAnalysis:
        """
        Analyze crowd data for bias distortion.
        
        Args:
            crowd_data: Dict with keys: 'emotional_content_ratio', 'echo_score',
                       'identity_markers', 'platform_type', 'coordination_signals'
            detect_coordination: Whether to check for coordinated manipulation
        
        Returns:
            BiasAnalysis with BDI and recommendations
        """
        emotional_skew = crowd_data.get('emotional_content_ratio', 0.0)
        echo_score = crowd_data.get('echo_score', 0.0)
        identity_markers = crowd_data.get('identity_markers', {})
        platform_type = crowd_data.get('platform_type', 'generic')
        coordination_signals = crowd_data.get('coordination_signals', [])
        
        # Compute identity alignment bias from markers
        identity_bias = self._compute_identity_bias(identity_markers)
        
        # Compute platform bias
        platform_bias = self._compute_platform_bias(platform_type)
        
        # Compute BDI
        bdi = self.compute_bdi(
            emotional_skew=emotional_skew,
            echo_chamber_density=echo_score,
            identity_alignment_bias=identity_bias,
            platform_bias_factor=platform_bias
        )
        
        # Check for coordination (adds to distortion)
        if detect_coordination and len(coordination_signals) > 3:
            bdi.distortion_types[PerceptionDistortion.COORDINATION] = 0.8
            bdi.overall_distortion = min(1.0, bdi.overall_distortion + 0.2)
        
        # Determine primary biases (top 2)
        primary_biases = sorted(
            bdi.distortion_types.items(),
            key=lambda x: x[1],
            reverse=True
        )[:2]
        primary_bias_types = [bias[0] for bias in primary_biases]
        
        # Determine severity
        if bdi.overall_distortion > 0.75:
            severity = "severe"
        elif bdi.overall_distortion > 0.5:
            severity = "moderate"
        else:
            severity = "low"
        
        return BiasAnalysis(
            bdi=bdi,
            primary_biases=primary_bias_types,
            bias_impact_severity=severity,
            debiasing_recommendations=bdi.mitigation_suggestions
        )
    
    def _compute_identity_bias(self, identity_markers: Dict[str, float]) -> float:
        """Compute identity alignment bias from markers."""
        if not identity_markers:
            return 0.0
        
        # High concentration in few markers = high bias
        values = list(identity_markers.values())
        if not values:
            return 0.0
        
        max_marker = max(values)
        avg_marker = sum(values) / len(values)
        
        # Concentration ratio
        if avg_marker == 0:
            return 0.0
        
        concentration = max_marker / avg_marker
        # Normalize to 0-1 range (concentration of 3+ is very high)
        return min(1.0, (concentration - 1.0) / 2.0)
    
    def _compute_platform_bias(self, platform_type: str) -> float:
        """Compute platform-specific bias factor."""
        # Platform bias lookup (based on known algorithmic biases)
        platform_biases = {
            'twitter': 0.6,  # Engagement-optimized, viral spread
            'facebook': 0.5,  # Echo chamber effect
            'reddit': 0.4,  # Vote-based amplification
            'tiktok': 0.7,  # Algorithm-driven, minimal context
            '4chan': 0.8,  # Extreme views amplified
            'telegram': 0.6,  # Group-based echo chambers
            'generic': 0.3,  # Default
        }
        
        return platform_biases.get(platform_type.lower(), 0.3)
    
    def detect_warped_perception(
        self,
        bdi: BiasDistortionIndex,
        alignment_score: float
    ) -> bool:
        """
        Detect if bias is significantly warping crowd perception of reality.
        
        Args:
            bdi: Bias Distortion Index
            alignment_score: CTAS alignment score
        
        Returns:
            True if perception is heavily warped
        """
        # High distortion + low alignment = warped perception
        return bdi.overall_distortion > 0.7 and alignment_score < 0.4
