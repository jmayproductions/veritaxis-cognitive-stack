"""
DivergenceAgent and ConsensusAgent - Track crowd divergence and consensus
"""

from typing import List, Dict
from ..schemas import (
    CrowdDivergenceMap,
    DivergenceAnalysis,
    ConsensusReliability,
    ConsensusAnalysis,
    DivergenceType,
)


class DivergenceAgent:
    """Maps how different groups see the same event - where reality fractures."""
    
    def __init__(self):
        pass
    
    def analyze(
        self,
        event_id: str,
        group_perspectives: Dict[str, Dict] = None
    ) -> DivergenceAnalysis:
        """Analyze crowd divergence across groups."""
        if group_perspectives is None:
            group_perspectives = {}
        
        # Simple divergence score based on group count variance
        divergence_score = min(1.0, len(group_perspectives) / 10.0)
        
        cdm = CrowdDivergenceMap(
            event_id=event_id,
            divergence_score=divergence_score,
            group_perspectives=group_perspectives,
            divergence_dimensions={DivergenceType.REGIONAL: 0.5},
            fracture_points=[],
            consensus_clusters=[],
            outlier_perspectives=[]
        )
        
        recommendation = (
            "High divergence - reality fracturing across groups" 
            if divergence_score > 0.6 
            else "Low divergence - relative consensus"
        )
        
        return DivergenceAnalysis(
            cdm=cdm,
            major_fractures=[],
            consensus_strongholds=[],
            recommendation=recommendation
        )


class ConsensusAgent:
    """Evaluates mass agreement quality - consensus ≠ truth."""
    
    def __init__(self):
        pass
    
    def analyze(
        self,
        consensus_data: Dict[str, any]
    ) -> ConsensusAnalysis:
        """Analyze consensus reliability."""
        topic = consensus_data.get('topic', 'unknown')
        consensus_strength = consensus_data.get('strength', 0.5)
        evidence_support = consensus_data.get('evidence_support', 0.5)
        
        # Reliability based on evidence support
        reliability_score = (consensus_strength + evidence_support) / 2.0
        
        # Groupthink risk increases with high consensus + low evidence
        groupthink_risk = consensus_strength * (1.0 - evidence_support)
        
        verdict = (
            "reliable" if reliability_score > 0.65 and groupthink_risk < 0.4
            else "unreliable" if reliability_score < 0.4
            else "uncertain"
        )
        
        crs = ConsensusReliability(
            topic=topic,
            consensus_strength=consensus_strength,
            reliability_score=reliability_score,
            evidence_support=evidence_support,
            historical_accuracy=0.5,
            groupthink_risk=groupthink_risk,
            contrarian_quality=0.5,
            verdict=verdict
        )
        
        consensus_topics = [topic] if consensus_strength > 0.6 else []
        reliable = [topic] if verdict == "reliable" else []
        unreliable = [topic] if verdict == "unreliable" else []
        
        return ConsensusAnalysis(
            crs=crs,
            consensus_topics=consensus_topics,
            reliable_consensus=reliable,
            unreliable_consensus=unreliable,
            contrarian_signals=[]
        )
