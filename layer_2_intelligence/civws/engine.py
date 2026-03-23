"""
Collective Intelligence Validation & Weighting System (CIVWS) - Main Engine
Orchestrates all agents to validate and weight crowd intelligence.
"""

from typing import List, Dict, Optional
from .schemas import (
    CrowdIntelligenceVerdict,
    CIVWSConfig,
)
from .agents.alignment_agent import AlignmentAgent
from .agents.bias_agent import BiasAgent
from .agents.legitimacy_agent import LegitimacyAgent
from .agents.insight_agent import InsightAgent
from .agents.support_agents import DivergenceAgent, ConsensusAgent
from .agents.fusion_agent import FusionAgent


class CIVWSEngine:
    """
    Main CIVWS engine that orchestrates validation and weighting of crowd intelligence.
    
    Turns "what people think" into "what people think that aligns with reality".
    """
    
    def __init__(self, config: Optional[CIVWSConfig] = None):
        """
        Initialize CIVWS engine with config.
        
        Args:
            config: CIVWSConfig or None (uses defaults)
        """
        self.config = config or CIVWSConfig()
        
        # Initialize agents
        self.alignment_agent = AlignmentAgent(
            evidence_threshold=self.config.alignment_threshold
        )
        self.bias_agent = BiasAgent(
            distortion_threshold=self.config.bias_distortion_threshold
        )
        self.legitimacy_agent = LegitimacyAgent(
            legitimacy_threshold=self.config.legitimacy_threshold
        )
        self.insight_agent = InsightAgent(
            insight_threshold=self.config.insight_density_threshold
        )
        self.divergence_agent = DivergenceAgent()
        self.consensus_agent = ConsensusAgent()
        self.fusion_agent = FusionAgent()
    
    def validate(
        self,
        query: str,
        crowd_hypotheses: List[Dict[str, any]],
        crowd_signals: List[Dict[str, any]],
        crowd_comments: List[Dict[str, any]],
        crowd_metadata: Optional[Dict[str, any]] = None
    ) -> CrowdIntelligenceVerdict:
        """
        Validate and weight crowd intelligence.
        
        Args:
            query: The topic/question being investigated
            crowd_hypotheses: List of crowd hypotheses with evidence
                              (keys: 'hypothesis', 'signal_strength', 
                               'verified_evidence', 'contradicting_evidence')
            crowd_signals: List of crowd signals to filter
                          (keys: 'id', 'text', 'relevance', 'density', 
                           'novelty', 'actionability')
            crowd_comments: List of comments for insight extraction
                           (keys: 'id', 'text', 'expertise_signals',
                            'first_hand_signals', 'technical_depth', 
                            'novelty', 'actionable')
            crowd_metadata: Optional metadata (emotion, platform, etc.)
        
        Returns:
            CrowdIntelligenceVerdict with validated findings
        """
        metadata = crowd_metadata or {}
        
        # 1. Run AlignmentAgent (CTAS)
        alignment = self.alignment_agent.analyze(
            hypotheses=crowd_hypotheses,
            evidence_db=None
        )
        
        # 2. Run BiasAgent (BDI)
        bias_data = {
            'emotional_content_ratio': metadata.get('emotional_ratio', 0.5),
            'echo_score': metadata.get('echo_score', 0.3),
            'identity_markers': metadata.get('identity_markers', {}),
            'platform_type': metadata.get('platform', 'generic'),
            'coordination_signals': metadata.get('coordination_signals', [])
        }
        bias_analysis = self.bias_agent.analyze(
            crowd_data=bias_data,
            detect_coordination=True
        )
        
        # 3. Run LegitimacyAgent (SLS)
        legitimacy = self.legitimacy_agent.analyze(
            signals=crowd_signals
        )
        
        # 4. Run DivergenceAgent (CDM) if enabled
        if self.config.enable_divergence_mapping:
            event_id = metadata.get('event_id', query)
            group_perspectives = metadata.get('group_perspectives', {})
            divergence = self.divergence_agent.analyze(
                event_id=event_id,
                group_perspectives=group_perspectives
            )
        else:
            # Stub divergence
            from .schemas import CrowdDivergenceMap, DivergenceAnalysis
            divergence = DivergenceAnalysis(
                cdm=CrowdDivergenceMap(
                    event_id=query,
                    divergence_score=0.0
                ),
                major_fractures=[],
                consensus_strongholds=[],
                recommendation="Divergence mapping disabled"
            )
        
        # 5. Run InsightAgent (IDS) if enabled
        if self.config.enable_insight_extraction:
            insights = self.insight_agent.extract(
                comments=crowd_comments,
                max_insights=self.config.max_insights_to_extract
            )
        else:
            # Stub insights
            from .schemas import InsightExtraction
            insights = InsightExtraction(
                elite_insights=[],
                high_value_insights=[],
                total_comments_analyzed=len(crowd_comments),
                extraction_efficiency=0.0
            )
        
        # 6. Run ConsensusAgent (CRS)
        consensus_data = {
            'topic': query,
            'strength': metadata.get('consensus_strength', 0.5),
            'evidence_support': metadata.get('evidence_support', 0.5)
        }
        consensus = self.consensus_agent.analyze(consensus_data)
        
        # 7. Fuse into final verdict
        verdict = self.fusion_agent.synthesize(
            query=query,
            alignment=alignment,
            bias_analysis=bias_analysis,
            legitimacy=legitimacy,
            divergence=divergence,
            insights=insights,
            consensus=consensus
        )
        
        return verdict
    
    def quick_validate(
        self,
        query: str,
        crowd_hypothesis: str,
        verified_evidence: List[str],
        contradicting_evidence: List[str] = None
    ) -> Dict[str, any]:
        """
        Quick validation for single hypothesis (simplified API).
        
        Args:
            query: The topic
            crowd_hypothesis: Single hypothesis to validate
            verified_evidence: Supporting evidence
            contradicting_evidence: Contradicting evidence
        
        Returns:
            Dict with alignment_score, verdict, confidence
        """
        contradicting = contradicting_evidence or []
        
        ctas = self.alignment_agent.compute_ctas(
            hypothesis=crowd_hypothesis,
            verified_evidence=verified_evidence,
            contradicting_evidence=contradicting,
            crowd_signal_strength=0.7
        )
        
        if ctas.alignment_score > self.config.alignment_threshold:
            verdict = "ALIGNED - Crowd is onto something real"
        elif ctas.alignment_score < (1.0 - self.config.alignment_threshold):
            verdict = "MISALIGNED - Crowd is off track"
        else:
            verdict = "UNCERTAIN - Insufficient evidence"
        
        return {
            'hypothesis': crowd_hypothesis,
            'alignment_score': ctas.alignment_score,
            'verdict': verdict,
            'confidence': ctas.confidence,
            'verified_count': ctas.verified_evidence_count,
            'contradicting_count': ctas.contradicting_evidence_count
        }
    
    def detect_capabilities(self, verdict: CrowdIntelligenceVerdict) -> Dict[str, List[str]]:
        """
        Demonstrate CIVWS's 5 key capabilities from the verdict.
        
        Returns dict with:
        - early_truth: Crowd is right BEFORE media
        - mass_delusion: Crowd believes something false
        - suppressed_truth: Low coverage + high alignment
        - engineered_organic: High authenticity + low alignment
        - elite_signals: IDS extraction
        """
        return {
            'early_truth': self.fusion_agent.detect_early_truth_signal(verdict),
            'mass_delusion': self.fusion_agent.detect_mass_delusion_signals(verdict),
            'suppressed_truth': verdict.suppressed_truths,
            'engineered_organic': verdict.engineered_narratives,
            'elite_signals': [
                f"{ins.comment_id}: {ins.insight_quality.value}" 
                for ins in verdict.elite_signals
            ]
        }
