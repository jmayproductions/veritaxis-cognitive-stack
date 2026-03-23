"""
AlignmentAgent - Computes Crowd Truth Alignment Score (CTAS)
Links crowd hypotheses to verified evidence.
"""

from typing import List, Dict, Optional
from ..schemas import (
    CrowdTruthAlignmentScore,
    AlignmentAnalysis,
)


class AlignmentAgent:
    """
    Evaluates how well crowd hypotheses align with verified evidence.
    Produces CTAS (Crowd Truth Alignment Score).
    """
    
    def __init__(self, evidence_threshold: float = 0.7):
        self.evidence_threshold = evidence_threshold
    
    def compute_ctas(
        self,
        hypothesis: str,
        verified_evidence: List[str],
        contradicting_evidence: List[str],
        crowd_signal_strength: float = 0.5
    ) -> CrowdTruthAlignmentScore:
        """
        Compute CTAS for a single hypothesis.
        
        Args:
            hypothesis: The crowd's hypothesis/claim
            verified_evidence: Evidence supporting the hypothesis
            contradicting_evidence: Evidence contradicting it
            crowd_signal_strength: How strong the crowd signal is (0.0 to 1.0)
        
        Returns:
            CrowdTruthAlignmentScore with alignment metrics
        """
        verified_count = len(verified_evidence)
        contradicting_count = len(contradicting_evidence)
        total_evidence = verified_count + contradicting_count
        
        # Calculate alignment score
        if total_evidence == 0:
            alignment_score = 0.5  # No evidence = neutral
            confidence = 0.0
        else:
            alignment_score = verified_count / total_evidence
            # Confidence increases with evidence volume
            confidence = min(1.0, total_evidence / 10.0)
        
        return CrowdTruthAlignmentScore(
            hypothesis=hypothesis,
            alignment_score=alignment_score,
            verified_evidence_count=verified_count,
            contradicting_evidence_count=contradicting_count,
            confidence=confidence,
            ground_truth_sources=verified_evidence,
            crowd_signal_strength=crowd_signal_strength
        )
    
    def analyze(
        self,
        hypotheses: List[Dict[str, any]],
        evidence_db: Optional[Dict[str, List[str]]] = None
    ) -> AlignmentAnalysis:
        """
        Analyze multiple crowd hypotheses against evidence.
        
        Args:
            hypotheses: List of dicts with keys: 'hypothesis', 'signal_strength',
                       'verified_evidence', 'contradicting_evidence'
            evidence_db: Optional external evidence database
        
        Returns:
            AlignmentAnalysis with categorized hypotheses
        """
        aligned = []
        misaligned = []
        uncertain = []
        
        ctas_scores = []
        
        for hyp_data in hypotheses:
            hypothesis = hyp_data.get('hypothesis', '')
            verified = hyp_data.get('verified_evidence', [])
            contradicting = hyp_data.get('contradicting_evidence', [])
            signal_strength = hyp_data.get('signal_strength', 0.5)
            
            # Compute CTAS
            ctas = self.compute_ctas(
                hypothesis=hypothesis,
                verified_evidence=verified,
                contradicting_evidence=contradicting,
                crowd_signal_strength=signal_strength
            )
            ctas_scores.append(ctas)
            
            # Categorize
            if ctas.alignment_score >= self.evidence_threshold and ctas.confidence > 0.5:
                aligned.append(hypothesis)
            elif ctas.alignment_score < (1.0 - self.evidence_threshold) and ctas.confidence > 0.5:
                misaligned.append(hypothesis)
            else:
                uncertain.append(hypothesis)
        
        # Return analysis with primary CTAS
        primary_ctas = ctas_scores[0] if ctas_scores else CrowdTruthAlignmentScore(
            hypothesis="No hypotheses provided",
            alignment_score=0.0,
            verified_evidence_count=0,
            contradicting_evidence_count=0,
            confidence=0.0
        )
        
        return AlignmentAnalysis(
            ctas=primary_ctas,
            aligned_hypotheses=aligned,
            misaligned_hypotheses=misaligned,
            uncertainty_areas=uncertain
        )
    
    def detect_early_truth(
        self,
        ctas: CrowdTruthAlignmentScore,
        media_coverage: float = 0.0
    ) -> bool:
        """
        Detect if crowd is right BEFORE mainstream media.
        
        Args:
            ctas: Crowd truth alignment score
            media_coverage: Media coverage intensity (0.0 to 1.0)
        
        Returns:
            True if this is an early truth signal
        """
        # High alignment + high crowd signal + low media coverage = early truth
        return (
            ctas.alignment_score > 0.7 and
            ctas.crowd_signal_strength > 0.6 and
            media_coverage < 0.3 and
            ctas.confidence > 0.5
        )
    
    def detect_mass_delusion(
        self,
        ctas: CrowdTruthAlignmentScore
    ) -> bool:
        """
        Detect if crowd thinks something that's demonstrably false.
        
        Args:
            ctas: Crowd truth alignment score
        
        Returns:
            True if this is likely mass delusion
        """
        # High crowd signal + low alignment + high confidence = delusion
        return (
            ctas.crowd_signal_strength > 0.7 and
            ctas.alignment_score < 0.3 and
            ctas.confidence > 0.6
        )
    
    def detect_suppressed_truth(
        self,
        ctas: CrowdTruthAlignmentScore,
        media_coverage: float = 0.0,
        platform_suppression: float = 0.0
    ) -> bool:
        """
        Detect truth that's being suppressed or ignored.
        
        Args:
            ctas: Crowd truth alignment score
            media_coverage: Media coverage intensity
            platform_suppression: Platform suppression signals
        
        Returns:
            True if this is likely suppressed truth
        """
        # High alignment + low coverage + suppression signals = suppressed truth
        return (
            ctas.alignment_score > 0.8 and
            ctas.confidence > 0.6 and
            (media_coverage < 0.2 or platform_suppression > 0.5)
        )
