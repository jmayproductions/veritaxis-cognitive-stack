"""
SharedReality — Consensus Drift Detection Module
Version: 1.0.0
Author: Veritaxis Core Logic Group
Date: 2025-12-25
Status: Production

Detects when narratives diverge from established consensus or factual baselines.
Identifies consensus manipulation, reality distortion, and coordinated narrative shifts.
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import logging
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class ConsensusBaseline:
    """Established consensus on a topic"""
    topic: str
    consensus_position: str
    confidence: float  # 0-1
    sources_count: int
    last_updated: datetime
    evidence: List[str] = field(default_factory=list)


@dataclass
class ConsensusDrift:
    """Detected drift from consensus"""
    topic: str
    baseline_position: str
    observed_position: str
    drift_magnitude: float  # 0-1 (0=aligned, 1=completely opposite)
    drift_type: str  # "gradual", "sudden", "coordinated"
    confidence: float
    evidence: List[str] = field(default_factory=list)


@dataclass
class SharedRealityResult:
    """Complete consensus analysis result"""
    text: str
    consensus_alignment: float  # 0-1 (1=fully aligned with consensus)
    drift_detected: bool
    drift_details: List[ConsensusDrift]
    manipulation_indicators: List[str]
    reality_distortion_score: float  # 0-1
    coordinated_shift_probability: float  # 0-1
    confidence: float
    timestamp: datetime


class SharedRealityAgent:
    """
    Consensus Drift Detection & Reality Alignment Analysis
    
    Detects:
    - Divergence from established factual consensus
    - Coordinated reality distortion campaigns
    - Gradual vs sudden narrative shifts
    - Manufactured consensus vs organic evolution
    """
    
    def __init__(self):
        self.name = "SharedReality"
        self.consensus_baselines: Dict[str, ConsensusBaseline] = {}
        self._initialize_baselines()
    
    def _initialize_baselines(self):
        """Initialize known consensus baselines"""
        # Core factual consensus (can be expanded with RAG/knowledge base)
        baselines = [
            {
                "topic": "climate_change",
                "position": "human-caused warming is occurring",
                "confidence": 0.97,
                "sources": 195
            },
            {
                "topic": "vaccine_safety",
                "position": "vaccines are safe and effective",
                "confidence": 0.95,
                "sources": 150
            },
            {
                "topic": "holocaust",
                "position": "systematic genocide of 6 million Jews occurred",
                "confidence": 0.99,
                "sources": 500
            },
            {
                "topic": "evolution",
                "position": "species evolve through natural selection",
                "confidence": 0.98,
                "sources": 200
            },
            {
                "topic": "moon_landing",
                "position": "humans landed on moon in 1969",
                "confidence": 0.99,
                "sources": 300
            }
        ]
        
        for baseline in baselines:
            self.consensus_baselines[baseline["topic"]] = ConsensusBaseline(
                topic=baseline["topic"],
                consensus_position=baseline["position"],
                confidence=baseline["confidence"],
                sources_count=baseline["sources"],
                last_updated=datetime.now(),
                evidence=[f"Scientific consensus ({baseline['sources']}+ sources)"]
            )
    
    def analyze(self, text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Analyze text for consensus drift and reality distortion
        
        Args:
            text: Text to analyze
            context: Additional context (timeline, sources, etc.)
            
        Returns:
            SharedRealityResult as dict
        """
        context = context or {}
        
        # Detect topics being discussed
        detected_topics = self._detect_topics(text)
        
        # Analyze drift for each topic
        drift_details = []
        manipulation_indicators = []
        
        for topic in detected_topics:
            if topic in self.consensus_baselines:
                drift = self._analyze_topic_drift(text, topic)
                if drift.drift_magnitude > 0.3:  # Significant drift threshold
                    drift_details.append(drift)
        
        # Calculate overall alignment
        if drift_details:
            consensus_alignment = 1.0 - (sum(d.drift_magnitude for d in drift_details) / len(drift_details))
        else:
            consensus_alignment = 0.9  # Neutral if no consensus topics detected
        
        # Detect manipulation patterns
        manipulation_indicators = self._detect_manipulation_patterns(text, context)
        
        # Calculate reality distortion score
        reality_distortion_score = self._calculate_distortion_score(
            drift_details, manipulation_indicators, text
        )
        
        # Detect coordinated shifts
        coordinated_probability = self._detect_coordinated_shift(text, context)
        
        result = SharedRealityResult(
            text=text[:200] + "..." if len(text) > 200 else text,
            consensus_alignment=max(0.0, min(1.0, consensus_alignment)),
            drift_detected=len(drift_details) > 0,
            drift_details=drift_details,
            manipulation_indicators=manipulation_indicators,
            reality_distortion_score=reality_distortion_score,
            coordinated_shift_probability=coordinated_probability,
            confidence=0.75,  # Base confidence
            timestamp=datetime.now()
        )
        
        return {
            "shared_reality": {
                "consensus_alignment": result.consensus_alignment,
                "drift_detected": result.drift_detected,
                "drift_count": len(result.drift_details),
                "reality_distortion_score": result.reality_distortion_score,
                "coordinated_shift_probability": result.coordinated_shift_probability,
                "manipulation_indicators": result.manipulation_indicators,
                "confidence": result.confidence,
                "details": [
                    {
                        "topic": d.topic,
                        "drift_magnitude": d.drift_magnitude,
                        "drift_type": d.drift_type,
                        "baseline": d.baseline_position,
                        "observed": d.observed_position
                    }
                    for d in result.drift_details
                ]
            }
        }
    
    def _detect_topics(self, text: str) -> List[str]:
        """Detect which consensus topics are being discussed"""
        text_lower = text.lower()
        detected = []
        
        topic_keywords = {
            "climate_change": ["climate change", "global warming", "carbon", "greenhouse"],
            "vaccine_safety": ["vaccine", "vaccination", "immunization", "antivax"],
            "holocaust": ["holocaust", "auschwitz", "nazi genocide", "final solution"],
            "evolution": ["evolution", "darwin", "natural selection", "creationism"],
            "moon_landing": ["moon landing", "apollo", "neil armstrong", "moon hoax"]
        }
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                detected.append(topic)
        
        return detected
    
    def _analyze_topic_drift(self, text: str, topic: str) -> ConsensusDrift:
        """Analyze drift on a specific topic"""
        baseline = self.consensus_baselines[topic]
        text_lower = text.lower()
        
        # Detect denial/opposition patterns
        denial_patterns = [
            "hoax", "fake", "lie", "conspiracy", "not real", "fabricated",
            "doesn't exist", "myth", "propaganda", "scam"
        ]
        
        opposition_score = sum(1 for pattern in denial_patterns if pattern in text_lower)
        
        # Calculate drift magnitude
        drift_magnitude = min(1.0, opposition_score / 3.0)  # Normalize to 0-1
        
        # Determine drift type
        if opposition_score >= 3:
            drift_type = "sudden"
        elif opposition_score >= 2:
            drift_type = "gradual"
        else:
            drift_type = "coordinated" if "everyone knows" in text_lower else "gradual"
        
        observed_position = "oppositional" if drift_magnitude > 0.5 else "skeptical"
        
        return ConsensusDrift(
            topic=topic,
            baseline_position=baseline.consensus_position,
            observed_position=observed_position,
            drift_magnitude=drift_magnitude,
            drift_type=drift_type,
            confidence=0.7,
            evidence=[f"Detected {opposition_score} denial pattern(s)"]
        )
    
    def _detect_manipulation_patterns(self, text: str, context: Dict[str, Any]) -> List[str]:
        """Detect patterns of consensus manipulation"""
        indicators = []
        text_lower = text.lower()
        
        # Appeal to common knowledge (manufactured consensus)
        if any(phrase in text_lower for phrase in ["everyone knows", "it's obvious", "clearly", "wake up"]):
            indicators.append("manufactured_consensus")
        
        # Reality denial markers
        if any(phrase in text_lower for phrase in ["mainstream media lies", "official narrative", "they want you to believe"]):
            indicators.append("reality_denial")
        
        # Coordinated messaging (if context has timeline)
        if context.get("timeline_density", 0) > 3:  # Multiple events in short time
            indicators.append("coordinated_messaging")
        
        # Source discrediting
        if any(phrase in text_lower for phrase in ["don't trust", "ignore", "suppressed evidence"]):
            indicators.append("source_discrediting")
        
        return indicators
    
    def _calculate_distortion_score(self, drifts: List[ConsensusDrift], 
                                   indicators: List[str], text: str) -> float:
        """Calculate overall reality distortion score"""
        score = 0.0
        
        # Drift contribution
        if drifts:
            avg_drift = sum(d.drift_magnitude for d in drifts) / len(drifts)
            score += avg_drift * 0.5
        
        # Manipulation indicators contribution
        score += (len(indicators) / 10.0) * 0.3
        
        # Absolutist language
        absolutist_words = ["always", "never", "everyone", "nobody", "all", "none"]
        text_lower = text.lower()
        absolutist_count = sum(1 for word in absolutist_words if word in text_lower)
        score += min(1.0, absolutist_count / 5.0) * 0.2
        
        return min(1.0, score)
    
    def _detect_coordinated_shift(self, text: str, context: Dict[str, Any]) -> float:
        """Detect probability of coordinated narrative shift"""
        probability = 0.0
        
        # Check for identical messaging patterns (from context)
        if context.get("duplicate_content_ratio", 0) > 0.7:
            probability += 0.5
        
        # Check for sudden volume spike
        if context.get("volume_spike", False):
            probability += 0.3
        
        # Check for bot-like patterns
        if context.get("suspected_bot_activity", False):
            probability += 0.2
        
        return min(1.0, probability)
    
    def update_baseline(self, topic: str, new_consensus: str, 
                       sources_count: int, confidence: float):
        """Update consensus baseline (for dynamic learning)"""
        self.consensus_baselines[topic] = ConsensusBaseline(
            topic=topic,
            consensus_position=new_consensus,
            confidence=confidence,
            sources_count=sources_count,
            last_updated=datetime.now(),
            evidence=[f"Updated consensus ({sources_count} sources)"]
        )
        logger.info(f"[SharedReality] Updated baseline for topic: {topic}")


# Singleton instance for easy import
shared_reality_agent = SharedRealityAgent()


def analyze_consensus_drift(text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """Convenience function for consensus drift analysis"""
    return shared_reality_agent.analyze(text, context)
