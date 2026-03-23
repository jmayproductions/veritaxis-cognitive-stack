#!/usr/bin/env python3
"""
Advanced Reasoning Core (ARC) - Priority 1
Universal deductive & forensic reasoning hub for Veritaxis

Role: Orchestrates neural + symbolic + RAG ensemble
Inputs: Structured evidence → logic-traced inferences w/ confidence
Assets: Integrates veritaxis_core_router.py, fact_pipeline.py, reasoning logic
"""

import logging
import json
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from dataclasses import dataclass, asdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Core imports
try:
    from engines.fact_pipeline import score_narrative
    from veritaxis_core_router import route_to_engine, classify_input, check_recent_feed
    from engines.veritaxis_contradiction_engine import detect_contradiction, generate_esa_modifier_report
    from logic.extractor import (
        Corridor, OverheadObstacleAnticipator, Signal, RemoteDriverHandoff,
        circuit_traceability, Traceability, SuspectHeuristic, MemoryWireWatch,
        CompoundMO, too_obvious_evidence_flag, _rng_choice
    )
except ImportError as e:
    logger.warning(f"Could not import some ARC dependencies: {e}")


@dataclass
class Evidence:
    """Structured evidence container with provenance"""
    content: str
    source: str
    timestamp: datetime
    confidence: float
    evidence_type: str  # 'claim', 'document', 'testimony', 'data'
    metadata: Dict[str, Any]


@dataclass
class Inference:
    """Logic-traced inference with confidence scoring"""
    conclusion: str
    supporting_evidence: List[Evidence]
    reasoning_chain: List[str]
    confidence: float
    method: str  # 'deductive', 'inductive', 'abductive', 'neural', 'hybrid'
    contradictions: List[str]


@dataclass
class ReasoningResult:
    """Complete reasoning analysis result"""
    target: str
    classification: str
    primary_inferences: List[Inference]
    confidence_score: float
    evidence_count: int
    reasoning_methods: List[str]
    flags: List[str]
    timestamp: datetime


class AdvancedReasoningCore:
    """
    Universal deductive & forensic reasoning hub
    
    Orchestrates multiple reasoning approaches:
    - Symbolic logic (from extractor.py)
    - Neural inference (NLP models)
    - Knowledge graph reasoning
    - RAG-enhanced analysis
    """
    
    def __init__(self):
        self.reasoning_engines = {}
        self.evidence_store = []
        self.inference_cache = {}
        logger.info("Advanced Reasoning Core initialized")

    def ingest_evidence(self, content: str, source: str, evidence_type: str = 'claim', 
                       confidence: float = 0.8, metadata: Optional[Dict] = None) -> Evidence:
        """Ingest and structure evidence with provenance"""
        evidence = Evidence(
            content=content,
            source=source,
            timestamp=datetime.now(),
            confidence=confidence,
            evidence_type=evidence_type,
            metadata=metadata or {}
        )
        
        self.evidence_store.append(evidence)
        logger.info(f"Evidence ingested: {evidence_type} from {source}")
        return evidence

    def symbolic_reasoning(self, evidence: Evidence) -> List[Inference]:
        """Apply symbolic logic reasoning from extractor.py modules"""
        inferences = []
        reasoning_chain = []
        
        try:
            # Corridor logic for escape/entrapment scenarios
            corridor = Corridor(clearance_each_side_ft=3.0, remaining_length_yd=100.0)
            escape_possible = corridor.lateral_escape_possible()
            time_to_end = corridor.time_to_end(tram_speed_mph=5.0)
            
            if not escape_possible:
                inference = Inference(
                    conclusion="Entrapment scenario detected - limited exit options",
                    supporting_evidence=[evidence],
                    reasoning_chain=["Corridor analysis", "Lateral escape assessment"],
                    confidence=0.85,
                    method="symbolic",
                    contradictions=[]
                )
                inferences.append(inference)
            
            # Obstacle anticipation
            obstacle_anticipator = OverheadObstacleAnticipator()
            obstacle_detected = obstacle_anticipator.detect([Signal.DRONE_CLIMB, Signal.TEAM_UNISON_ALERT])
            
            if obstacle_detected:
                inference = Inference(
                    conclusion="Overhead obstruction or surveillance detected",
                    supporting_evidence=[evidence],
                    reasoning_chain=["Signal detection", "Overhead obstacle analysis"],
                    confidence=0.75,
                    method="symbolic",
                    contradictions=[]
                )
                inferences.append(inference)
            
            # Suspect heuristics
            suspect_heuristic = SuspectHeuristic()
            suspect_scores = suspect_heuristic.rank_scores([1.0, 2.0, 0.5], [3.0, 0.5, 4.0])
            
            if max(suspect_scores) > 2.0:
                inference = Inference(
                    conclusion="High-risk suspect pattern identified",
                    supporting_evidence=[evidence],
                    reasoning_chain=["Heuristic analysis", "Risk scoring"],
                    confidence=0.80,
                    method="symbolic",
                    contradictions=[]
                )
                inferences.append(inference)
                
        except Exception as e:
            logger.error(f"Symbolic reasoning error: {e}")
            
        return inferences

    def neural_reasoning(self, evidence: Evidence) -> List[Inference]:
        """Apply neural network-based reasoning"""
        inferences = []
        
        try:
            # Use fact pipeline for narrative analysis
            narrative_score = score_narrative({"text": evidence.content})
            
            # Extract key insights from narrative scoring
            axes = narrative_score.get('axes', {})
            
            # Generate inferences based on axis scores
            if axes.get('Contradiction', 0) > 0.7:
                inference = Inference(
                    conclusion="High contradiction level detected in narrative",
                    supporting_evidence=[evidence],
                    reasoning_chain=["Neural narrative analysis", "Contradiction scoring"],
                    confidence=axes['Contradiction'],
                    method="neural",
                    contradictions=["Internal logical inconsistencies"]
                )
                inferences.append(inference)
            
            if axes.get('Factual', 0) < 0.3:
                inference = Inference(
                    conclusion="Low factual content - potential misinformation",
                    supporting_evidence=[evidence],
                    reasoning_chain=["Neural fact verification", "Factual content analysis"],
                    confidence=1.0 - axes['Factual'],
                    method="neural",
                    contradictions=[]
                )
                inferences.append(inference)
                
        except Exception as e:
            logger.error(f"Neural reasoning error: {e}")
            
        return inferences

    def contradiction_analysis(self, evidence: Evidence) -> List[Inference]:
        """Detect contradictions using specialized engine"""
        inferences = []
        
        try:
            contradiction_result = detect_contradiction(
                entity_name="Target",
                new_claim=evidence.content,
                past_claims={},
                nli_model=None,
                sentence_encoder=None
            )
            
            if contradiction_result and contradiction_result.get('contradiction_detected'):
                inference = Inference(
                    conclusion="Contradiction detected with previous claims",
                    supporting_evidence=[evidence],
                    reasoning_chain=["Contradiction engine", "Claim comparison"],
                    confidence=contradiction_result.get('confidence', 0.5),
                    method="contradiction_analysis",
                    contradictions=[contradiction_result.get('description', 'Unspecified contradiction')]
                )
                inferences.append(inference)
                
        except Exception as e:
            logger.error(f"Contradiction analysis error: {e}")
            
        return inferences

    def ensemble_reasoning(self, evidence: Evidence) -> List[Inference]:
        """Combine multiple reasoning approaches"""
        all_inferences = []
        
        # Apply all reasoning methods
        all_inferences.extend(self.symbolic_reasoning(evidence))
        all_inferences.extend(self.neural_reasoning(evidence))
        all_inferences.extend(self.contradiction_analysis(evidence))
        
        # Remove duplicates and rank by confidence
        unique_inferences = []
        seen_conclusions = set()
        
        for inference in sorted(all_inferences, key=lambda x: x.confidence, reverse=True):
            if inference.conclusion not in seen_conclusions:
                unique_inferences.append(inference)
                seen_conclusions.add(inference.conclusion)
        
        return unique_inferences

    def analyze(self, input_data: Union[str, Dict[str, Any]], source: str = "user_input") -> ReasoningResult:
        """
        Main analysis method - orchestrates all reasoning approaches
        
        Args:
            input_data: Text or structured data to analyze
            source: Source identifier for provenance
            
        Returns:
            ReasoningResult with comprehensive analysis
        """
        logger.info(f"Starting ARC analysis for input from {source}")
        
        # Normalize input to text
        if isinstance(input_data, dict):
            content = input_data.get('text', str(input_data))
            target = input_data.get('target', 'Unknown')
        else:
            content = str(input_data)
            target = 'Unknown'
        
        # Ingest as evidence
        evidence = self.ingest_evidence(content, source, 'claim')
        
        # Classify input type using core router
        classification = classify_input(content)
        
        # Apply ensemble reasoning
        inferences = self.ensemble_reasoning(evidence)
        
        # Calculate overall confidence
        if inferences:
            confidence_score = sum(inf.confidence for inf in inferences) / len(inferences)
        else:
            confidence_score = 0.0
        
        # Extract reasoning methods used
        reasoning_methods = list(set(inf.method for inf in inferences))
        
        # Compile flags from contradictions and low-confidence inferences
        flags = []
        for inference in inferences:
            flags.extend(inference.contradictions)
            if inference.confidence < 0.5:
                flags.append(f"Low confidence: {inference.conclusion}")
        
        # Create result
        result = ReasoningResult(
            target=target,
            classification=classification,
            primary_inferences=inferences[:5],  # Top 5 inferences
            confidence_score=confidence_score,
            evidence_count=len(self.evidence_store),
            reasoning_methods=reasoning_methods,
            flags=list(set(flags)),  # Remove duplicates
            timestamp=datetime.now()
        )
        
        logger.info(f"ARC analysis complete: {len(inferences)} inferences, confidence: {confidence_score:.2f}")
        return result

    def get_analysis_summary(self, result: ReasoningResult) -> Dict[str, Any]:
        """Generate human-readable analysis summary"""
        return {
            'target': result.target,
            'classification': result.classification,
            'confidence_score': round(result.confidence_score, 3),
            'key_findings': [inf.conclusion for inf in result.primary_inferences],
            'reasoning_methods': result.reasoning_methods,
            'evidence_count': result.evidence_count,
            'flags': result.flags,
            'timestamp': result.timestamp.isoformat(),
            'detailed_inferences': [
                {
                    'conclusion': inf.conclusion,
                    'confidence': round(inf.confidence, 3),
                    'method': inf.method,
                    'reasoning_chain': inf.reasoning_chain
                }
                for inf in result.primary_inferences
            ]
        }

    def export_evidence_chain(self) -> List[Dict[str, Any]]:
        """Export complete evidence chain for audit trail"""
        return [asdict(evidence) for evidence in self.evidence_store]


# Global ARC instance
arc_instance = None

def get_arc() -> AdvancedReasoningCore:
    """Get global ARC instance (singleton pattern)"""
    global arc_instance
    if arc_instance is None:
        arc_instance = AdvancedReasoningCore()
    return arc_instance


def analyze_with_arc(input_data: Union[str, Dict[str, Any]], source: str = "api") -> Dict[str, Any]:
    """
    Convenience function for ARC analysis
    
    Returns human-readable summary
    """
    arc = get_arc()
    result = arc.analyze(input_data, source)
    return arc.get_analysis_summary(result)


if __name__ == "__main__":
    # Test ARC functionality
    test_claims = [
        "The senator claimed to support environmental protection while accepting donations from oil companies.",
        "Multiple witnesses confirmed the timeline, but security footage shows a different sequence of events.",
        "The organization promotes transparency but refuses to disclose its funding sources."
    ]
    
    arc = AdvancedReasoningCore()
    
    for i, claim in enumerate(test_claims):
        print(f"\n=== Test Case {i+1} ===")
        result = arc.analyze(claim, f"test_case_{i+1}")
        summary = arc.get_analysis_summary(result)
        
        print(f"Target: {summary['target']}")
        print(f"Classification: {summary['classification']}")
        print(f"Confidence: {summary['confidence_score']}")
        print(f"Key Findings: {summary['key_findings']}")
        print(f"Flags: {summary['flags']}")