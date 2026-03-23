"""
Module 145 Extension: Political Gaslighting Detection Domain
==============================================================

Source: "Detecting Political Gaslighting in Discourse" PDF research
Integration Date: November 4, 2025

Political gaslighting refers to manipulative discourse where leaders distort, deny,
or reinvent reality to make the public doubt their own perceptions. This module
extends Module 145 with specialized detection patterns for gaslighting tactics.

Detection Rules: R55-R59
-------------------------
R55: Reality Denial Pattern - Persistent denial of observable facts
R56: Self-Contradiction Pattern - Flip-flops and inconsistencies over time
R57: Deflection Pattern - Red herrings and whataboutism
R58: Truth-Teller Attack Pattern - Discrediting credible sources
R59: Alternate Reality Construction - Counter-narrative spinning

Gaslighting Plausibility Score (GPDS): 0-100
---------------------------------------------
Measures likelihood that discourse employs gaslighting tactics.

Integration with Module 145:
- Enhances Authoritarian Domain (ADSS)
- Complements False Flag Domain (FFPD)
- Provides narrative manipulation context for OSINT correlation
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class GaslightingTactic(Enum):
    """Enumeration of gaslighting tactics from research."""
    REALITY_DENIAL = "reality_denial"
    SELF_CONTRADICTION = "self_contradiction"
    DEFLECTION = "deflection"
    DISCREDITING = "discrediting"
    ALTERNATE_NARRATIVE = "alternate_narrative"


@dataclass
class FactCheckResult:
    """Result from fact-checking verification."""
    claim: str
    veracity: str  # "true", "false", "misleading", "unverifiable"
    confidence: float  # 0.0-1.0
    evidence_sources: List[str]
    contradiction_detected: bool
    timestamp: datetime


@dataclass
class StatementPair:
    """Pair of statements for contradiction analysis."""
    statement_1: str
    statement_2: str
    timestamp_1: datetime
    timestamp_2: datetime
    speaker: str
    context_1: str
    context_2: str


@dataclass
class ContradictionResult:
    """Result of contradiction detection."""
    is_contradictory: bool
    contradiction_type: str  # "surface", "factual", "value", "policy"
    severity: float  # 0.0-1.0 (1.0 = blatant contradiction)
    explanation: str
    time_gap_days: int


@dataclass
class DeflectionAnalysis:
    """Analysis of deflection in question-answer exchange."""
    question: str
    answer: str
    semantic_overlap: float  # 0.0-1.0 (1.0 = perfect answer)
    is_deflection: bool
    deflection_type: str  # "topic_change", "whataboutism", "blame_shift", "evasion"
    red_herring_detected: bool


@dataclass
class DiscreditingPattern:
    """Pattern of attacking credible sources."""
    target: str  # "media", "scientists", "experts", "institutions", "opposition"
    attack_language: List[str]  # Specific phrases used
    sentiment_score: float  # Negative sentiment (-1.0 to 0.0)
    propaganda_techniques: List[str]  # "name_calling", "loaded_language", etc.
    frequency: int  # Number of attacks
    intensity: float  # 0.0-1.0


@dataclass
class AlternateNarrativeAnalysis:
    """Analysis of counter-reality narrative construction."""
    narrative_summary: str
    divergence_from_mainstream: float  # 0.0-1.0 (1.0 = complete divergence)
    conspiracy_indicators: List[str]
    emotional_language_score: float  # 0.0-1.0
    propaganda_score: float  # 0.0-1.0
    fear_appeal_detected: bool
    victimhood_narrative: bool


class RealityDenialDetector:
    """
    R55: Reality Denial Pattern Detection
    
    Detects persistent denial of observable facts despite clear evidence.
    Uses fact-checking and knowledge retrieval to identify falsehoods.
    
    Scoring: 0-20 points
    - <5: Minimal denial, mostly truthful
    - 5-10: Some denial of minor facts
    - 10-15: Significant denial of documented events
    - 15-20: Persistent denial of observable reality
    """
    
    def __init__(self):
        self.denial_threshold = 0.7  # Confidence threshold for identifying denial
    
    def analyze_reality_denial(
        self,
        statements: List[str],
        fact_check_results: List[FactCheckResult],
        video_evidence_contradicted: bool = False,
        documented_event_denied: bool = False
    ) -> Dict:
        """
        Analyze reality denial patterns.
        
        Args:
            statements: List of statements to analyze
            fact_check_results: Fact-checking results from trusted sources
            video_evidence_contradicted: Whether video evidence is contradicted
            documented_event_denied: Whether documented events are denied
        
        Returns:
            Dictionary with denial score and evidence
        """
        denial_score = 0.0
        denial_count = 0
        high_confidence_denials = []
        
        # Count false statements with high confidence
        for result in fact_check_results:
            if result.veracity == "false" and result.confidence >= self.denial_threshold:
                denial_count += 1
                high_confidence_denials.append({
                    "claim": result.claim,
                    "confidence": result.confidence,
                    "evidence": result.evidence_sources
                })
        
        # Base score from denial frequency
        if len(statements) > 0:
            denial_rate = denial_count / len(statements)
            denial_score += denial_rate * 10  # 0-10 points
        
        # Bonus points for contradicting video evidence
        if video_evidence_contradicted:
            denial_score += 5  # Major red flag
        
        # Bonus points for denying documented events
        if documented_event_denied:
            denial_score += 5  # Major red flag
        
        # Cap at 20 points
        denial_score = min(20.0, denial_score)
        
        return {
            "reality_denial_score": round(denial_score, 2),
            "denial_count": denial_count,
            "denial_rate": round(denial_count / len(statements), 3) if statements else 0,
            "high_confidence_denials": high_confidence_denials,
            "video_contradiction": video_evidence_contradicted,
            "documented_event_denial": documented_event_denied,
            "severity": self._classify_severity(denial_score)
        }
    
    def _classify_severity(self, score: float) -> str:
        """Classify denial severity."""
        if score < 5:
            return "MINIMAL"
        elif score < 10:
            return "MODERATE"
        elif score < 15:
            return "SIGNIFICANT"
        else:
            return "PERSISTENT"


class SelfContradictionDetector:
    """
    R56: Self-Contradiction Pattern Detection
    
    Detects contradictions and inconsistencies in speaker's own statements over time.
    Tracks flip-flops, policy reversals, and denials of earlier promises.
    
    Scoring: 0-20 points
    - <5: Minimal contradictions, consistent positions
    - 5-10: Some minor inconsistencies
    - 10-15: Multiple contradictions on key issues
    - 15-20: Blatant flip-flops and systematic inconsistency
    """
    
    def __init__(self):
        self.contradiction_types = {
            "surface": 1.0,      # Direct opposite statements
            "factual": 0.8,      # Factual inconsistencies
            "value": 0.6,        # Value inconsistencies
            "policy": 0.9        # Policy reversals
        }
    
    def analyze_contradictions(
        self,
        statement_pairs: List[Tuple[StatementPair, ContradictionResult]]
    ) -> Dict:
        """
        Analyze self-contradiction patterns across statement pairs.
        
        Args:
            statement_pairs: List of (statement_pair, contradiction_result) tuples
        
        Returns:
            Dictionary with contradiction score and analysis
        """
        contradiction_score = 0.0
        contradictions_found = []
        total_severity = 0.0
        
        for pair, result in statement_pairs:
            if result.is_contradictory:
                # Weight by contradiction type and severity
                type_weight = self.contradiction_types.get(result.contradiction_type, 0.5)
                weighted_severity = result.severity * type_weight
                
                contradiction_score += weighted_severity * 5  # Each contradiction worth up to 5 points
                total_severity += result.severity
                
                contradictions_found.append({
                    "statement_1": pair.statement_1[:100],
                    "statement_2": pair.statement_2[:100],
                    "type": result.contradiction_type,
                    "severity": result.severity,
                    "time_gap_days": result.time_gap_days,
                    "explanation": result.explanation
                })
        
        # Cap at 20 points
        contradiction_score = min(20.0, contradiction_score)
        
        # Calculate average severity
        avg_severity = total_severity / len(statement_pairs) if statement_pairs else 0.0
        
        return {
            "self_contradiction_score": round(contradiction_score, 2),
            "contradiction_count": len(contradictions_found),
            "average_severity": round(avg_severity, 3),
            "contradictions": contradictions_found[:5],  # Top 5 for reporting
            "pattern_classification": self._classify_pattern(contradiction_score, len(contradictions_found))
        }
    
    def _classify_pattern(self, score: float, count: int) -> str:
        """Classify contradiction pattern."""
        if score < 5 and count < 2:
            return "CONSISTENT"
        elif score < 10 and count < 4:
            return "MINOR_INCONSISTENCIES"
        elif score < 15:
            return "MULTIPLE_CONTRADICTIONS"
        else:
            return "SYSTEMATIC_FLIP_FLOPS"


class DeflectionDetector:
    """
    R57: Deflection Pattern Detection
    
    Detects deflection, red herrings, and whataboutism in discourse.
    Measures question-answer semantic overlap and identifies evasive responses.
    
    Scoring: 0-20 points
    - <5: Direct, relevant answers
    - 5-10: Some topic shifts, minor evasion
    - 10-15: Frequent deflection and whataboutism
    - 15-20: Systematic evasion and red herrings
    """
    
    def __init__(self):
        self.deflection_threshold = 0.4  # Semantic overlap below this = likely deflection
        self.whataboutism_keywords = [
            "what about", "but what about", "but they", "but you", "but the other",
            "meanwhile", "instead", "focus on"
        ]
    
    def analyze_deflection(
        self,
        qa_exchanges: List[DeflectionAnalysis]
    ) -> Dict:
        """
        Analyze deflection patterns in question-answer exchanges.
        
        Args:
            qa_exchanges: List of question-answer deflection analyses
        
        Returns:
            Dictionary with deflection score and patterns
        """
        deflection_score = 0.0
        deflections_found = []
        whataboutism_count = 0
        red_herring_count = 0
        
        for qa in qa_exchanges:
            if qa.is_deflection:
                # Score based on how low the semantic overlap is
                deflection_severity = 1.0 - qa.semantic_overlap
                deflection_score += deflection_severity * 3  # Each deflection worth up to 3 points
                
                deflections_found.append({
                    "question": qa.question[:80],
                    "answer": qa.answer[:80],
                    "type": qa.deflection_type,
                    "semantic_overlap": qa.semantic_overlap,
                    "red_herring": qa.red_herring_detected
                })
                
                if qa.deflection_type == "whataboutism":
                    whataboutism_count += 1
                if qa.red_herring_detected:
                    red_herring_count += 1
        
        # Bonus for systematic whataboutism
        if whataboutism_count >= 3:
            deflection_score += 5
        
        # Cap at 20 points
        deflection_score = min(20.0, deflection_score)
        
        deflection_rate = len(deflections_found) / len(qa_exchanges) if qa_exchanges else 0.0
        
        return {
            "deflection_score": round(deflection_score, 2),
            "deflection_count": len(deflections_found),
            "deflection_rate": round(deflection_rate, 3),
            "whataboutism_count": whataboutism_count,
            "red_herring_count": red_herring_count,
            "deflections": deflections_found[:5],  # Top 5
            "pattern": self._classify_deflection_pattern(deflection_score, deflection_rate)
        }
    
    def _classify_deflection_pattern(self, score: float, rate: float) -> str:
        """Classify deflection pattern."""
        if score < 5 and rate < 0.2:
            return "DIRECT_RESPONSES"
        elif score < 10 and rate < 0.4:
            return "MINOR_EVASION"
        elif score < 15:
            return "FREQUENT_DEFLECTION"
        else:
            return "SYSTEMATIC_EVASION"


class TruthTellerAttackDetector:
    """
    R58: Truth-Teller Attack Pattern Detection
    
    Detects systematic attacks on credible sources (journalists, scientists, experts)
    to undermine alternative information sources. Identifies propaganda techniques
    like name-calling, loaded language, and attacking the source.
    
    Scoring: 0-20 points
    - <5: Minimal attacks, respectful disagreement
    - 5-10: Some criticism, occasional hostile language
    - 10-15: Frequent attacks on credible sources
    - 15-20: Systematic discrediting campaign
    """
    
    def __init__(self):
        self.credible_target_types = ["media", "scientists", "experts", "institutions", "judiciary"]
        self.propaganda_weights = {
            "name_calling": 1.0,
            "loaded_language": 0.8,
            "attacking_source": 1.0,
            "ad_hominem": 0.9,
            "appeal_to_authority": 0.6
        }
    
    def analyze_discrediting(
        self,
        discrediting_patterns: List[DiscreditingPattern]
    ) -> Dict:
        """
        Analyze patterns of attacking truth-tellers.
        
        Args:
            discrediting_patterns: List of detected discrediting patterns
        
        Returns:
            Dictionary with discrediting score and analysis
        """
        discrediting_score = 0.0
        attacks_by_target = {}
        total_attacks = 0
        high_intensity_attacks = []
        
        for pattern in discrediting_patterns:
            # Only count attacks on credible sources
            if pattern.target in self.credible_target_types:
                # Weight by propaganda techniques used
                technique_weight = sum(
                    self.propaganda_weights.get(tech, 0.5) 
                    for tech in pattern.propaganda_techniques
                ) / max(len(pattern.propaganda_techniques), 1)
                
                # Score = frequency × intensity × technique_weight
                attack_score = pattern.frequency * pattern.intensity * technique_weight
                discrediting_score += attack_score
                
                total_attacks += pattern.frequency
                
                if pattern.intensity >= 0.7:
                    high_intensity_attacks.append({
                        "target": pattern.target,
                        "intensity": pattern.intensity,
                        "frequency": pattern.frequency,
                        "techniques": pattern.propaganda_techniques,
                        "examples": pattern.attack_language[:3]
                    })
                
                attacks_by_target[pattern.target] = attacks_by_target.get(pattern.target, 0) + pattern.frequency
        
        # Cap at 20 points
        discrediting_score = min(20.0, discrediting_score)
        
        return {
            "discrediting_score": round(discrediting_score, 2),
            "total_attacks": total_attacks,
            "targets_attacked": list(attacks_by_target.keys()),
            "attacks_by_target": attacks_by_target,
            "high_intensity_attacks": high_intensity_attacks,
            "campaign_classification": self._classify_campaign(discrediting_score, total_attacks)
        }
    
    def _classify_campaign(self, score: float, total_attacks: int) -> str:
        """Classify discrediting campaign."""
        if score < 5 and total_attacks < 3:
            return "MINIMAL_CRITICISM"
        elif score < 10 and total_attacks < 10:
            return "OCCASIONAL_ATTACKS"
        elif score < 15:
            return "FREQUENT_DISCREDITING"
        else:
            return "SYSTEMATIC_CAMPAIGN"


class AlternateRealityDetector:
    """
    R59: Alternate Reality Construction Detection
    
    Detects construction of counter-narratives that diverge from mainstream reality.
    Identifies conspiracy theories, historical revisionism, and propagandistic framing.
    
    Scoring: 0-20 points
    - <5: Narratives align with mainstream accounts
    - 5-10: Some alternative framing, minor divergence
    - 10-15: Significant divergence, conspiracy elements
    - 15-20: Complete alternate reality, systematic revisionism
    """
    
    def __init__(self):
        self.conspiracy_indicators = [
            "deep state", "hidden agenda", "they don't want you to know",
            "cover up", "false flag", "staged", "crisis actors",
            "globalists", "elites", "puppet masters"
        ]
    
    def analyze_alternate_narrative(
        self,
        narrative_analysis: AlternateNarrativeAnalysis
    ) -> Dict:
        """
        Analyze alternate reality narrative construction.
        
        Args:
            narrative_analysis: Analysis of narrative divergence
        
        Returns:
            Dictionary with alternate reality score
        """
        alternate_reality_score = 0.0
        
        # Base score from divergence (0-10 points)
        alternate_reality_score += narrative_analysis.divergence_from_mainstream * 10
        
        # Conspiracy indicators (0-5 points)
        conspiracy_count = len(narrative_analysis.conspiracy_indicators)
        alternate_reality_score += min(5.0, conspiracy_count * 1.5)
        
        # Propaganda score (0-3 points)
        alternate_reality_score += narrative_analysis.propaganda_score * 3
        
        # Emotional manipulation (0-2 points)
        if narrative_analysis.fear_appeal_detected:
            alternate_reality_score += 1
        if narrative_analysis.victimhood_narrative:
            alternate_reality_score += 1
        
        # Cap at 20 points
        alternate_reality_score = min(20.0, alternate_reality_score)
        
        return {
            "alternate_reality_score": round(alternate_reality_score, 2),
            "divergence_level": narrative_analysis.divergence_from_mainstream,
            "conspiracy_indicators": narrative_analysis.conspiracy_indicators,
            "propaganda_score": narrative_analysis.propaganda_score,
            "emotional_manipulation": {
                "fear_appeal": narrative_analysis.fear_appeal_detected,
                "victimhood": narrative_analysis.victimhood_narrative
            },
            "classification": self._classify_narrative(alternate_reality_score)
        }
    
    def _classify_narrative(self, score: float) -> str:
        """Classify alternate narrative."""
        if score < 5:
            return "MAINSTREAM_ALIGNED"
        elif score < 10:
            return "ALTERNATIVE_FRAMING"
        elif score < 15:
            return "CONSPIRACY_ELEMENTS"
        else:
            return "ALTERNATE_REALITY"


class GaslightingPlausibilityAnalyzer:
    """
    Main analyzer for Political Gaslighting Plausibility Detection Score (GPDS).
    
    GPDS Formula:
    GPDS = 0.20×R55 + 0.20×R56 + 0.20×R57 + 0.20×R58 + 0.20×R59
    
    Where:
    - R55 = Reality Denial Score (0-20)
    - R56 = Self-Contradiction Score (0-20)
    - R57 = Deflection Score (0-20)
    - R58 = Truth-Teller Attack Score (0-20)
    - R59 = Alternate Reality Score (0-20)
    
    GPDS Range: 0-100
    - 0-20: NEGLIGIBLE - Minimal gaslighting indicators
    - 20-40: LOW - Some gaslighting tactics present
    - 40-60: MODERATE - Multiple gaslighting patterns detected
    - 60-80: SUBSTANTIAL - Systematic gaslighting likely
    - 80-100: STRONG - Clear gaslighting campaign
    """
    
    def __init__(self):
        self.reality_denial_detector = RealityDenialDetector()
        self.contradiction_detector = SelfContradictionDetector()
        self.deflection_detector = DeflectionDetector()
        self.attack_detector = TruthTellerAttackDetector()
        self.alternate_reality_detector = AlternateRealityDetector()
    
    def calculate_gpds(
        self,
        reality_denial_data: Dict,
        contradiction_data: List[Tuple[StatementPair, ContradictionResult]],
        deflection_data: List[DeflectionAnalysis],
        discrediting_data: List[DiscreditingPattern],
        narrative_data: AlternateNarrativeAnalysis
    ) -> Dict:
        """
        Calculate Gaslighting Plausibility Detection Score.
        
        Args:
            reality_denial_data: Data for R55 analysis
            contradiction_data: Data for R56 analysis
            deflection_data: Data for R57 analysis
            discrediting_data: Data for R58 analysis
            narrative_data: Data for R59 analysis
        
        Returns:
            Complete GPDS analysis with component scores
        """
        # Calculate component scores
        r55_result = self.reality_denial_detector.analyze_reality_denial(**reality_denial_data)
        r56_result = self.contradiction_detector.analyze_contradictions(contradiction_data)
        r57_result = self.deflection_detector.analyze_deflection(deflection_data)
        r58_result = self.attack_detector.analyze_discrediting(discrediting_data)
        r59_result = self.alternate_reality_detector.analyze_alternate_narrative(narrative_data)
        
        # Extract scores
        r55_score = r55_result["reality_denial_score"]
        r56_score = r56_result["self_contradiction_score"]
        r57_score = r57_result["deflection_score"]
        r58_score = r58_result["discrediting_score"]
        r59_score = r59_result["alternate_reality_score"]
        
        # Calculate GPDS (equal weighting)
        gpds = (0.20 * r55_score + 
                0.20 * r56_score + 
                0.20 * r57_score + 
                0.20 * r58_score + 
                0.20 * r59_score)
        
        # Determine confidence (based on data availability)
        confidence = self._calculate_confidence(
            reality_denial_data,
            contradiction_data,
            deflection_data,
            discrediting_data
        )
        
        return {
            "gpds": round(gpds, 2),
            "confidence": round(confidence, 3),
            "interpretation": self._interpret_gpds(gpds),
            "component_scores": {
                "R55_reality_denial": r55_score,
                "R56_self_contradiction": r56_score,
                "R57_deflection": r57_score,
                "R58_discrediting": r58_score,
                "R59_alternate_reality": r59_score
            },
            "detailed_results": {
                "R55": r55_result,
                "R56": r56_result,
                "R57": r57_result,
                "R58": r58_result,
                "R59": r59_result
            },
            "dominant_tactics": self._identify_dominant_tactics({
                "reality_denial": r55_score,
                "self_contradiction": r56_score,
                "deflection": r57_score,
                "discrediting": r58_score,
                "alternate_reality": r59_score
            }),
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculate_confidence(
        self,
        reality_denial_data: Dict,
        contradiction_data: List,
        deflection_data: List,
        discrediting_data: List
    ) -> float:
        """Calculate confidence based on data availability and quality."""
        confidence_factors = []
        
        # Data volume
        statement_count = len(reality_denial_data.get("statements", []))
        if statement_count >= 10:
            confidence_factors.append(0.9)
        elif statement_count >= 5:
            confidence_factors.append(0.7)
        else:
            confidence_factors.append(0.5)
        
        # Contradiction data availability
        if len(contradiction_data) >= 5:
            confidence_factors.append(0.9)
        elif len(contradiction_data) >= 2:
            confidence_factors.append(0.7)
        else:
            confidence_factors.append(0.6)
        
        # Deflection data
        if len(deflection_data) >= 5:
            confidence_factors.append(0.9)
        else:
            confidence_factors.append(0.7)
        
        # Discrediting data
        if len(discrediting_data) >= 3:
            confidence_factors.append(0.9)
        else:
            confidence_factors.append(0.7)
        
        return sum(confidence_factors) / len(confidence_factors)
    
    def _interpret_gpds(self, gpds: float) -> Dict:
        """Interpret GPDS value."""
        if gpds < 20:
            level = "NEGLIGIBLE"
            description = "Minimal gaslighting indicators detected"
            recommendation = "Normal political discourse patterns"
        elif gpds < 40:
            level = "LOW"
            description = "Some gaslighting tactics present"
            recommendation = "Monitor for escalation; verify claims independently"
        elif gpds < 60:
            level = "MODERATE"
            description = "Multiple gaslighting patterns detected"
            recommendation = "Significant manipulation likely; seek alternative information sources"
        elif gpds < 80:
            level = "SUBSTANTIAL"
            description = "Systematic gaslighting campaign likely"
            recommendation = "High-confidence manipulation detected; critical thinking essential"
        else:
            level = "STRONG"
            description = "Clear gaslighting campaign indicators"
            recommendation = "Systematic reality distortion detected; extreme caution advised"
        
        return {
            "level": level,
            "description": description,
            "recommendation": recommendation,
            "range": self._get_range_description(gpds)
        }
    
    def _get_range_description(self, gpds: float) -> str:
        """Get GPDS range description."""
        if gpds < 20:
            return "0-20 (NEGLIGIBLE)"
        elif gpds < 40:
            return "20-40 (LOW)"
        elif gpds < 60:
            return "40-60 (MODERATE)"
        elif gpds < 80:
            return "60-80 (SUBSTANTIAL)"
        else:
            return "80-100 (STRONG)"
    
    def _identify_dominant_tactics(self, tactic_scores: Dict[str, float]) -> List[Dict]:
        """Identify the dominant gaslighting tactics (top 3)."""
        sorted_tactics = sorted(
            tactic_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {
                "tactic": tactic,
                "score": score,
                "percentage": round((score / 20.0) * 100, 1)
            }
            for tactic, score in sorted_tactics[:3]
        ]


# Integration helpers for Module 145

def integrate_with_authoritarian_domain(gpds_result: Dict, adss: float) -> Dict:
    """
    Integrate GPDS with Authoritarian Domain Score (ADSS).
    
    Gaslighting is common in authoritarian contexts. High GPDS + High ADSS
    suggests authoritarian gaslighting campaign.
    
    Args:
        gpds_result: GPDS analysis result
        adss: Authoritarian Domain Suspicion Score
    
    Returns:
        Integrated analysis
    """
    gpds = gpds_result["gpds"]
    
    # Correlation factor
    if gpds >= 60 and adss >= 60:
        correlation = "STRONG_AUTHORITARIAN_GASLIGHTING"
        confidence_boost = 15  # Boost confidence by 15%
    elif gpds >= 40 and adss >= 40:
        correlation = "MODERATE_AUTHORITARIAN_PATTERN"
        confidence_boost = 10
    else:
        correlation = "WEAK_CORRELATION"
        confidence_boost = 0
    
    return {
        "correlation": correlation,
        "gpds": gpds,
        "adss": adss,
        "confidence_boost": confidence_boost,
        "interpretation": f"GPDS {gpds:.1f} + ADSS {adss:.1f} = {correlation}"
    }


def integrate_with_false_flag_domain(gpds_result: Dict, ffpd: float) -> Dict:
    """
    Integrate GPDS with False Flag Plausibility (FFPD).
    
    Gaslighting often accompanies false flag operations to create alternate
    narratives and deny reality.
    
    Args:
        gpds_result: GPDS analysis result
        ffpd: False Flag Plausibility Detection score
    
    Returns:
        Integrated analysis
    """
    gpds = gpds_result["gpds"]
    
    # Check for alternate reality construction (R59) + false flag
    r59_score = gpds_result["component_scores"]["R59_alternate_reality"]
    
    if r59_score >= 15 and ffpd >= 60:
        correlation = "FALSE_FLAG_GASLIGHTING_PATTERN"
        alert_level = "HIGH"
    elif r59_score >= 10 and ffpd >= 40:
        correlation = "POSSIBLE_FALSE_FLAG_NARRATIVE"
        alert_level = "MODERATE"
    else:
        correlation = "NO_CLEAR_PATTERN"
        alert_level = "LOW"
    
    return {
        "correlation": correlation,
        "alert_level": alert_level,
        "gpds": gpds,
        "ffpd": ffpd,
        "r59_alternate_reality": r59_score,
        "interpretation": f"Alternate Reality ({r59_score:.1f}) + FFPD ({ffpd:.1f}) = {correlation}"
    }


# Export all classes
__all__ = [
    "GaslightingTactic",
    "FactCheckResult",
    "StatementPair",
    "ContradictionResult",
    "DeflectionAnalysis",
    "DiscreditingPattern",
    "AlternateNarrativeAnalysis",
    "RealityDenialDetector",
    "SelfContradictionDetector",
    "DeflectionDetector",
    "TruthTellerAttackDetector",
    "AlternateRealityDetector",
    "GaslightingPlausibilityAnalyzer",
    "integrate_with_authoritarian_domain",
    "integrate_with_false_flag_domain"
]
