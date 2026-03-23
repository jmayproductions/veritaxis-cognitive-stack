"""
FusionAgent - Synthesizes all CIVWS components into final verdict
Outputs CrowdIntelligenceVerdict with validated, weighted crowd intelligence.
"""

from typing import List, Optional
from datetime import datetime
from ..schemas import (
    CrowdIntelligenceVerdict,
    AlignmentAnalysis,
    BiasAnalysis,
    LegitimacyAnalysis,
    DivergenceAnalysis,
    InsightExtraction,
    ConsensusAnalysis,
    InsightDensity,
)


class FusionAgent:
    """
    Synthesizes outputs from all CIVWS agents into final validated verdict.
    """
    
    def __init__(self):
        pass
    
    def synthesize(
        self,
        query: str,
        alignment: AlignmentAnalysis,
        bias_analysis: BiasAnalysis,
        legitimacy: LegitimacyAnalysis,
        divergence: DivergenceAnalysis,
        insights: InsightExtraction,
        consensus: ConsensusAnalysis
    ) -> CrowdIntelligenceVerdict:
        """
        Fuse all component analyses into final verdict.
        
        Args:
            query: The original query/topic
            alignment: AlignmentAnalysis from AlignmentAgent
            bias_analysis: BiasAnalysis from BiasAgent
            legitimacy: LegitimacyAnalysis from LegitimacyAgent
            divergence: DivergenceAnalysis from DivergenceAgent
            insights: InsightExtraction from InsightAgent
            consensus: ConsensusAnalysis from ConsensusAgent
        
        Returns:
            CrowdIntelligenceVerdict with synthesized findings
        """
        # Compute overall reliability
        reliability_components = [
            alignment.ctas.alignment_score * 0.3,
            (1.0 - bias_analysis.bdi.overall_distortion) * 0.25,
            legitimacy.overall_signal_quality * 0.2,
            consensus.crs.reliability_score * 0.15,
            (1.0 - divergence.cdm.divergence_score) * 0.1
        ]
        overall_reliability = sum(reliability_components)
        
        # Extract key findings
        crowd_right = alignment.aligned_hypotheses
        crowd_wrong = alignment.misaligned_hypotheses
        crowd_uncertain = alignment.uncertainty_areas
        
        # Detect suppressed truths (high alignment + low coverage)
        suppressed = []
        for hyp in alignment.aligned_hypotheses:
            # If aligned but not in consensus, might be suppressed
            if hyp not in consensus.consensus_topics:
                suppressed.append(hyp)
        
        # Detect engineered narratives (high auth + low alignment)
        engineered = []
        for hyp in alignment.misaligned_hypotheses:
            # If misaligned but has high consensus, might be engineered
            if hyp in consensus.consensus_topics and consensus.crs.consensus_strength > 0.7:
                engineered.append(hyp)
        
        # Extract elite signals
        elite_signals = insights.elite_insights[:10]  # Top 10
        
        # Generate verdict summary
        verdict_summary = self._generate_summary(
            reliability=overall_reliability,
            aligned_count=len(crowd_right),
            misaligned_count=len(crowd_wrong),
            bias_severity=bias_analysis.bias_impact_severity,
            elite_count=len(insights.elite_insights)
        )
        
        # Compute confidence
        confidence = (
            alignment.ctas.confidence * 0.4 +
            (1.0 - bias_analysis.bdi.overall_distortion) * 0.3 +
            legitimacy.overall_signal_quality * 0.3
        )
        
        return CrowdIntelligenceVerdict(
            query=query,
            verdict_summary=verdict_summary,
            overall_reliability=overall_reliability,
            alignment=alignment,
            bias_analysis=bias_analysis,
            legitimacy=legitimacy,
            divergence=divergence,
            insights=insights,
            consensus=consensus,
            crowd_is_right_about=crowd_right,
            crowd_is_wrong_about=crowd_wrong,
            crowd_is_uncertain_about=crowd_uncertain,
            suppressed_truths=suppressed,
            engineered_narratives=engineered,
            elite_signals=elite_signals,
            confidence=confidence,
            timestamp=datetime.now().isoformat(),
            metadata={
                'total_signals_processed': legitimacy.total_signals,
                'elite_insights_found': len(insights.elite_insights),
                'bias_severity': bias_analysis.bias_impact_severity
            }
        )
    
    def _generate_summary(
        self,
        reliability: float,
        aligned_count: int,
        misaligned_count: int,
        bias_severity: str,
        elite_count: int
    ) -> str:
        """Generate human-readable verdict summary."""
        if reliability > 0.75:
            reliability_desc = "highly reliable"
        elif reliability > 0.55:
            reliability_desc = "moderately reliable"
        else:
            reliability_desc = "unreliable"
        
        summary = (
            f"Crowd intelligence is {reliability_desc} (R={reliability:.2f}). "
            f"Crowd aligned on {aligned_count} hypotheses, "
            f"misaligned on {misaligned_count}. "
        )
        
        if bias_severity == "severe":
            summary += "WARNING: Severe bias distortion detected. "
        elif bias_severity == "moderate":
            summary += "Moderate bias present. "
        
        if elite_count > 0:
            summary += f"{elite_count} elite-level insights extracted."
        
        return summary
    
    def detect_early_truth_signal(
        self,
        verdict: CrowdIntelligenceVerdict
    ) -> List[str]:
        """
        Detect truths crowd is onto BEFORE mainstream media.
        
        Args:
            verdict: CrowdIntelligenceVerdict
        
        Returns:
            List of early truth signals
        """
        early_truths = []
        
        # High alignment + high elite insights + suppressed = early truth
        if (verdict.alignment.ctas.alignment_score > 0.7 and
            len(verdict.elite_signals) > 5 and
            len(verdict.suppressed_truths) > 0):
            early_truths.extend(verdict.suppressed_truths)
        
        return early_truths
    
    def detect_mass_delusion_signals(
        self,
        verdict: CrowdIntelligenceVerdict
    ) -> List[str]:
        """
        Detect when crowd believes something demonstrably false.
        
        Args:
            verdict: CrowdIntelligenceVerdict
        
        Returns:
            List of mass delusion signals
        """
        delusions = []
        
        # High consensus + low alignment + high bias = delusion
        if (verdict.consensus.crs.consensus_strength > 0.7 and
            verdict.alignment.ctas.alignment_score < 0.3 and
            verdict.bias_analysis.bdi.overall_distortion > 0.6):
            delusions.extend(verdict.crowd_is_wrong_about)
        
        return delusions
