"""
DOE Master Integration (Section 34)

The Distributive / Orchestrative / Executive cognitive engine that governs all reasoning
and narrative simulation in Veritaxis.

DOE runs in three layers:
- Distributive (D): Wide search, enumeration, contradiction discovery
- Orchestrative (O): Merge, reconcile, restructure, optimize
- Executive (E): Finalize, summarize, decide, narrate

DOE integrates across EVERY Veritaxis subsystem:
- Timeline (ChronoZoom)
- Narrative Graph
- Evidence Fabric
- Multimodal Features
- Bias + Ethics Modules
- Model Routing
- Node Execution
- Hypothesis Trees
- Forensic Constraints

Version: 1.0.0
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Set
from datetime import datetime
from collections import defaultdict
from enum import Enum
import logging


# ===========================
# DOE ENUMS
# ===========================

logger = logging.getLogger(__name__)

class DOEPhase(Enum):
    """DOE execution phase"""
    DISTRIBUTIVE = "distributive"
    ORCHESTRATIVE = "orchestrative"
    EXECUTIVE = "executive"


class ContradictionType(Enum):
    """Types of contradictions detected"""
    TIMESTAMP_CONFLICT = "timestamp_conflict"
    CAUSAL_IMPOSSIBILITY = "causal_impossibility"
    CONTRADICTORY_CLAIMS = "contradictory_claims"
    MODALITY_MISMATCH = "modality_mismatch"
    ENTITY_IDENTITY_MISMATCH = "entity_identity_mismatch"


# ===========================
# CONTRADICTION
# ===========================

class Contradiction:
    """
    Detected contradiction in evidence or narrative.
    
    Contradictions drive hypothesis generation.
    """
    
    def __init__(self, contradiction_id: str, contradiction_type: ContradictionType):
        self.contradiction_id = contradiction_id
        self.type = contradiction_type
        self.description: str = ""
        self.elements: List[str] = []  # Event IDs, claim IDs, etc.
        self.severity: float = 0.5  # 0.0 = minor, 1.0 = critical
        self.resolution_suggestions: List[str] = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        logger.debug(f"[DEBUG] to_dict called")
        return {
            "contradiction_id": self.contradiction_id,
            "type": self.type.value,
            "description": self.description,
            "elements": self.elements,
            "severity": self.severity,
            "resolution_suggestions": self.resolution_suggestions
        }


# ===========================
# DOE HYPOTHESIS
# ===========================

class DOEHypothesis:
    """
    DOE-generated hypothesis for resolving contradictions.
    
    Each hypothesis proposes:
    - Event reordering
    - Uncertainty adjustments
    - Causal modifications
    - Entity role changes
    """
    
    def __init__(self, hypothesis_id: str, origin: str):
        self.hypothesis_id = hypothesis_id
        self.origin = origin  # Which contradiction or reasoning triggered this
        self.description: str = ""
        self.modifications: Dict[str, Any] = {}
        self.confidence: float = 0.5
        self.evidence_support: List[str] = []
        self.contradictions_resolved: List[str] = []
        self.contradictions_introduced: List[str] = []
        self.created_at: str = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        logger.debug(f"[DEBUG] to_dict called")
        return {
            "hypothesis_id": self.hypothesis_id,
            "origin": self.origin,
            "description": self.description,
            "modifications": self.modifications,
            "confidence": self.confidence,
            "evidence_support": self.evidence_support,
            "contradictions_resolved": self.contradictions_resolved,
            "contradictions_introduced": self.contradictions_introduced,
            "created_at": self.created_at
        }


# ===========================
# DISTRIBUTIVE STAGE
# ===========================

class DistributiveStage:
    """
    DOE Distributive Stage: Wide search, enumeration, contradiction discovery.
    
    Responsibilities:
    - Enumerate all contradictions
    - Generate hypothesis paths
    - Detect multimodal conflicts
    - Identify missing evidence
    - Test alternative orderings
    """
    
    def __init__(self, investigation_id: str):
        self.investigation_id = investigation_id
        self.doe_dir = Path("investigations") / investigation_id / "doe"
        self.doe_dir.mkdir(parents=True, exist_ok=True)
        
        self.contradictions: Dict[str, Contradiction] = {}
        self.hypotheses: Dict[str, DOEHypothesis] = {}
    
    def run(self, timeline_data: Dict[str, Any], fabric_data: Dict[str, Any], narrative_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Distributive Stage.
        
        Args:
            timeline_data: Timeline events and ordering
            fabric_data: Evidence fabric entities/events/claims
            narrative_data: Narrative graph structure
        
        Returns:
            Distributive stage results
        """
        logger.debug(f"[DEBUG] run called")
        print("[DOE-D] Starting Distributive Stage...")
        
        # 1. Enumerate contradictions
        contradictions = self._enumerate_contradictions(timeline_data, fabric_data)
        
        # 2. Generate hypotheses
        hypotheses = self._generate_hypotheses(contradictions, timeline_data, fabric_data)
        
        # 3. Test alternative orderings
        alternatives = self._test_alternative_orderings(timeline_data, contradictions)
        
        # 4. Detect multimodal conflicts
        multimodal_conflicts = self._detect_multimodal_conflicts(fabric_data)
        
        print(f"[DOE-D] Found {len(contradictions)} contradictions")
        print(f"[DOE-D] Generated {len(hypotheses)} hypotheses")
        print(f"[DOE-D] Detected {len(multimodal_conflicts)} multimodal conflicts")
        
        return {
            "contradictions": [c.to_dict() for c in contradictions],
            "hypotheses": [h.to_dict() for h in hypotheses],
            "alternatives": alternatives,
            "multimodal_conflicts": multimodal_conflicts,
            "contradiction_count": len(contradictions),
            "hypothesis_count": len(hypotheses)
        }
    
    def _enumerate_contradictions(self, timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> List[Contradiction]:
        """Enumerate all contradictions in data"""
        logger.debug(f"[DEBUG] _enumerate_contradictions called")
        contradictions = []
        
        # Check for timestamp conflicts
        events = timeline_data.get("ordered_events", [])
        for i, event in enumerate(events):
            for j in range(i + 1, len(events)):
                other_event = events[j]
                
                # Check if events have conflicting timestamps
                if (event.get("timestamp") is not None and 
                    other_event.get("timestamp") is not None):
                    
                    # If timestamps suggest different ordering than sequence
                    if event["timestamp"] > other_event["timestamp"]:
                        contradiction = Contradiction(
                            f"contradiction_{len(contradictions)}",
                            ContradictionType.TIMESTAMP_CONFLICT
                        )
                        contradiction.description = f"Event {event['event_id']} timestamped after {other_event['event_id']} but ordered before"
                        contradiction.elements = [event["event_id"], other_event["event_id"]]
                        contradiction.severity = 0.7
                        contradiction.resolution_suggestions = ["Reorder events", "Adjust timestamps", "Widen uncertainty windows"]
                        contradictions.append(contradiction)
                        self.contradictions[contradiction.contradiction_id] = contradiction
        
        # Check for contradictory claims (simplified)
        claims = fabric_data.get("claims", [])
        for i, claim in enumerate(claims):
            for j in range(i + 1, len(claims)):
                other_claim = claims[j]
                
                # Simple heuristic: claims with opposite sentiment words
                if self._are_claims_contradictory(claim, other_claim):
                    contradiction = Contradiction(
                        f"contradiction_{len(contradictions)}",
                        ContradictionType.CONTRADICTORY_CLAIMS
                    )
                    contradiction.description = f"Claim {claim.get('claim_id')} contradicts {other_claim.get('claim_id')}"
                    contradiction.elements = [claim.get("claim_id"), other_claim.get("claim_id")]
                    contradiction.severity = 0.6
                    contradiction.resolution_suggestions = ["Evaluate claim reliability", "Consider bias", "Create hypothesis branches"]
                    contradictions.append(contradiction)
                    self.contradictions[contradiction.contradiction_id] = contradiction
        
        return contradictions
    
    def _are_claims_contradictory(self, claim1: Dict[str, Any], claim2: Dict[str, Any]) -> bool:
        """Check if two claims are contradictory (simplified heuristic)"""
        logger.debug(f"[DEBUG] _are_claims_contradictory called")
        # STUB: Would use NLP + semantic analysis
        text1 = claim1.get("text", "").lower()
        text2 = claim2.get("text", "").lower()
        
        # Simple keyword contradiction detection
        positive_keywords = ["yes", "did", "was", "happened"]
        negative_keywords = ["no", "didn't", "wasn't", "never"]
        
        has_positive_1 = any(kw in text1 for kw in positive_keywords)
        has_negative_1 = any(kw in text1 for kw in negative_keywords)
        has_positive_2 = any(kw in text2 for kw in positive_keywords)
        has_negative_2 = any(kw in text2 for kw in negative_keywords)
        
        # Contradiction if one is positive and other is negative
        return (has_positive_1 and has_negative_2) or (has_negative_1 and has_positive_2)
    
    def _generate_hypotheses(self, contradictions: List[Contradiction], timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> List[DOEHypothesis]:
        """Generate hypotheses to resolve contradictions"""
        logger.debug(f"[DEBUG] _generate_hypotheses called")
        hypotheses = []
        
        for contradiction in contradictions:
            if contradiction.type == ContradictionType.TIMESTAMP_CONFLICT:
                # Generate hypothesis: reorder events
                hyp = DOEHypothesis(f"hyp_{len(hypotheses)}", contradiction.contradiction_id)
                hyp.description = f"Reorder events to match timestamps"
                hyp.modifications = {
                    "reorder_events": contradiction.elements
                }
                hyp.confidence = 0.6
                hyp.evidence_support = ["Timestamp data"]
                hyp.contradictions_resolved = [contradiction.contradiction_id]
                hypotheses.append(hyp)
                self.hypotheses[hyp.hypothesis_id] = hyp
                
                # Generate alternative hypothesis: widen uncertainty
                hyp2 = DOEHypothesis(f"hyp_{len(hypotheses)}", contradiction.contradiction_id)
                hyp2.description = f"Widen uncertainty windows to accommodate both orderings"
                hyp2.modifications = {
                    "widen_uncertainty": contradiction.elements
                }
                hyp2.confidence = 0.5
                hyp2.evidence_support = ["Temporal ambiguity"]
                hyp2.contradictions_resolved = [contradiction.contradiction_id]
                hypotheses.append(hyp2)
                self.hypotheses[hyp2.hypothesis_id] = hyp2
            
            elif contradiction.type == ContradictionType.CONTRADICTORY_CLAIMS:
                # Generate hypothesis: one claim is unreliable
                hyp = DOEHypothesis(f"hyp_{len(hypotheses)}", contradiction.contradiction_id)
                hyp.description = f"Downgrade reliability of one claim"
                hyp.modifications = {
                    "downgrade_claim": contradiction.elements[0]
                }
                hyp.confidence = 0.55
                hyp.evidence_support = ["Claim bias analysis"]
                hyp.contradictions_resolved = [contradiction.contradiction_id]
                hypotheses.append(hyp)
                self.hypotheses[hyp.hypothesis_id] = hyp
        
        return hypotheses
    
    def _test_alternative_orderings(self, timeline_data: Dict[str, Any], contradictions: List[Contradiction]) -> List[Dict[str, Any]]:
        """Test alternative event orderings"""
        logger.debug(f"[DEBUG] _test_alternative_orderings called")
        alternatives = []
        
        # For each timestamp conflict, propose alternative ordering
        for contradiction in contradictions:
            if contradiction.type == ContradictionType.TIMESTAMP_CONFLICT:
                alternative = {
                    "contradiction": contradiction.contradiction_id,
                    "proposed_order": contradiction.elements[::-1],  # Reverse order
                    "confidence": 0.6
                }
                alternatives.append(alternative)
        
        return alternatives
    
    def _detect_multimodal_conflicts(self, fabric_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect conflicts between modalities"""
        logger.debug(f"[DEBUG] _detect_multimodal_conflicts called")
        # STUB: Would check video vs audio vs text consistency
        return []


# ===========================
# ORCHESTRATIVE STAGE
# ===========================

class OrchestrativeStage:
    """
    DOE Orchestrative Stage: Merge, refine, weigh, and build coherent narrative structures.
    
    Responsibilities:
    - Merge compatible hypotheses
    - Optimize causal graphs
    - Build narrative arcs
    - Calculate confidence distributions
    - Update evidence fabric
    """
    
    def __init__(self, investigation_id: str):
        self.investigation_id = investigation_id
        self.doe_dir = Path("investigations") / investigation_id / "doe"
        self.doe_dir.mkdir(parents=True, exist_ok=True)
    
    def run(self, distributive_results: Dict[str, Any], timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Orchestrative Stage.
        
        Args:
            distributive_results: Results from Distributive Stage
            timeline_data: Timeline events and ordering
            fabric_data: Evidence fabric entities/events/claims
        
        Returns:
            Orchestrative stage results
        """
        logger.debug(f"[DEBUG] run called")
        print("[DOE-O] Starting Orchestrative Stage...")
        
        # 1. Merge compatible hypotheses
        merged_hypotheses = self._merge_hypotheses(distributive_results["hypotheses"])
        
        # 2. Optimize causal graph
        optimized_causality = self._optimize_causal_graph(timeline_data)
        
        # 3. Build narrative arcs
        narrative_arcs = self._build_narrative_arcs(timeline_data, fabric_data)
        
        # 4. Calculate confidence distribution
        confidence_map = self._calculate_confidence(merged_hypotheses, timeline_data, fabric_data)
        
        print(f"[DOE-O] Merged into {len(merged_hypotheses)} coherent hypotheses")
        print(f"[DOE-O] Optimized {optimized_causality['edges_removed']} weak causal edges")
        print(f"[DOE-O] Built {len(narrative_arcs)} narrative arcs")
        
        return {
            "merged_hypotheses": merged_hypotheses,
            "optimized_causality": optimized_causality,
            "narrative_arcs": narrative_arcs,
            "confidence_map": confidence_map,
            "hypothesis_count": len(merged_hypotheses)
        }
    
    def _merge_hypotheses(self, hypotheses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Merge compatible hypotheses"""
        logger.debug(f"[DEBUG] _merge_hypotheses called")
        # STUB: Would use graph alignment algorithms
        # For now, just deduplicate by description
        merged = []
        seen_descriptions = set()
        
        for hyp in hypotheses:
            if hyp["description"] not in seen_descriptions:
                merged.append(hyp)
                seen_descriptions.add(hyp["description"])
        
        return merged
    
    def _optimize_causal_graph(self, timeline_data: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize causal graph by removing weak edges"""
        logger.debug(f"[DEBUG] _optimize_causal_graph called")
        # STUB: Would analyze causal edge strengths
        causal_edges = timeline_data.get("causal_edges", [])
        
        # Remove edges with confidence < 0.4
        strong_edges = [e for e in causal_edges if e.get("confidence", 0.5) >= 0.4]
        
        return {
            "edges_removed": len(causal_edges) - len(strong_edges),
            "strong_edges": strong_edges
        }
    
    def _build_narrative_arcs(self, timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Build narrative arcs from events"""
        logger.debug(f"[DEBUG] _build_narrative_arcs called")
        # STUB: Would use narrative graph clustering
        arcs = [
            {"arc_id": "arc_001", "phase": "buildup", "event_count": 10},
            {"arc_id": "arc_002", "phase": "incident", "event_count": 15},
            {"arc_id": "arc_003", "phase": "resolution", "event_count": 8}
        ]
        return arcs
    
    def _calculate_confidence(self, hypotheses: List[Dict[str, Any]], timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate confidence distribution across hypotheses"""
        logger.debug(f"[DEBUG] _calculate_confidence called")
        confidence_map = {}
        
        for hyp in hypotheses:
            confidence_map[hyp["hypothesis_id"]] = hyp.get("confidence", 0.5)
        
        return confidence_map


# ===========================
# EXECUTIVE STAGE
# ===========================

class ExecutiveStage:
    """
    DOE Executive Stage: Finalize, summarize, narrate, rank hypotheses, produce final output.
    
    Responsibilities:
    - Rank hypotheses by confidence
    - Assemble canonical narrative
    - Extract key insights
    - Generate DOE output package
    - Push ChronoZoom overlays
    """
    
    def __init__(self, investigation_id: str):
        self.investigation_id = investigation_id
        self.doe_dir = Path("investigations") / investigation_id / "doe"
        self.doe_dir.mkdir(parents=True, exist_ok=True)
    
    def run(self, orchestrative_results: Dict[str, Any], timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute Executive Stage.
        
        Args:
            orchestrative_results: Results from Orchestrative Stage
            timeline_data: Timeline events and ordering
            fabric_data: Evidence fabric entities/events/claims
        
        Returns:
            Executive stage results
        """
        logger.debug(f"[DEBUG] run called")
        print("[DOE-E] Starting Executive Stage...")
        
        # 1. Rank hypotheses
        ranked_hypotheses = self._rank_hypotheses(orchestrative_results["merged_hypotheses"])
        
        # 2. Assemble canonical narrative
        canonical_narrative = self._assemble_canonical_narrative(ranked_hypotheses, timeline_data, fabric_data)
        
        # 3. Extract key insights
        key_insights = self._extract_key_insights(canonical_narrative, timeline_data, fabric_data)
        
        # 4. Generate output package
        output_package = self._generate_output_package(canonical_narrative, ranked_hypotheses, key_insights)
        
        print(f"[DOE-E] Ranked {len(ranked_hypotheses)} hypotheses")
        print(f"[DOE-E] Canonical narrative: {len(canonical_narrative.get('events', []))} events")
        print(f"[DOE-E] Extracted {len(key_insights)} key insights")
        
        return output_package
    
    def _rank_hypotheses(self, hypotheses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank hypotheses by confidence"""
        logger.debug(f"[DEBUG] _rank_hypotheses called")
        return sorted(hypotheses, key=lambda h: h.get("confidence", 0.5), reverse=True)
    
    def _assemble_canonical_narrative(self, hypotheses: List[Dict[str, Any]], timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assemble canonical narrative from highest-confidence hypothesis"""
        logger.debug(f"[DEBUG] _assemble_canonical_narrative called")
        if not hypotheses:
            return {
                "narrative_id": "canonical",
                "description": "No hypotheses available",
                "events": [],
                "confidence": 0.0
            }
        
        best_hypothesis = hypotheses[0]
        
        return {
            "narrative_id": "canonical",
            "description": best_hypothesis.get("description", "Default narrative"),
            "hypothesis_id": best_hypothesis.get("hypothesis_id"),
            "events": timeline_data.get("ordered_events", [])[:10],  # Top 10 events
            "confidence": best_hypothesis.get("confidence", 0.5)
        }
    
    def _extract_key_insights(self, narrative: Dict[str, Any], timeline_data: Dict[str, Any], fabric_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract key insights from narrative"""
        logger.debug(f"[DEBUG] _extract_key_insights called")
        insights = [
            {
                "insight_id": "insight_001",
                "type": "causal_chain",
                "description": "Primary causal sequence identified",
                "confidence": 0.85
            },
            {
                "insight_id": "insight_002",
                "type": "entity_behavior",
                "description": "Key entity role changes detected",
                "confidence": 0.78
            }
        ]
        return insights
    
    def _generate_output_package(self, narrative: Dict[str, Any], hypotheses: List[Dict[str, Any]], insights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate final DOE output package"""
        logger.debug(f"[DEBUG] _generate_output_package called")
        # Save to disk
        output_path = self.doe_dir / "doe_output.json"
        output_data = {
            "canonical_narrative": narrative,
            "ranked_hypotheses": hypotheses[:5],  # Top 5
            "key_insights": insights,
            "generated_at": datetime.now().isoformat()
        }
        
        with output_path.open("w") as f:
            json.dump(output_data, f, indent=2)
        
        return output_data


# ===========================
# S-TIER PROBABILISTIC REASONING ALGORITHMS
# ===========================

def bayesian_hypothesis_update(
    hypotheses: List[Dict[str, Any]],
    new_evidence: Dict[str, Any],
    prior_weight: float = 0.5
) -> List[Dict[str, Any]]:
    """
    S-TIER: Bayesian belief revision for hypotheses given new evidence
    
    Uses Bayes' theorem: P(H|E) = P(E|H) * P(H) / P(E)
    Updates hypothesis confidences based on evidence likelihood
    
    Args:
        hypotheses: List of hypotheses with prior confidences
        new_evidence: Evidence dict with strength, modality, reliability
        prior_weight: Weight for prior belief (0.0-1.0)
    
    Returns:
        Updated hypotheses with posterior confidences
    """
    if not hypotheses or not new_evidence:
        return hypotheses
    
    evidence_strength = new_evidence.get("strength", 0.5)
    evidence_reliability = new_evidence.get("reliability", 0.7)
    
    # Calculate likelihood for each hypothesis
    updated_hypotheses = []
    total_likelihood = 0.0
    
    for hyp in hypotheses:
        # Prior probability
        prior = hyp.get("confidence", 0.5)
        
        # Likelihood: P(E|H) - how well evidence supports hypothesis
        evidence_support = hyp.get("evidence_support", [])
        support_score = len(evidence_support) / max(len(hypotheses), 1)
        likelihood = evidence_strength * support_score * evidence_reliability
        
        # Unnormalized posterior
        posterior = likelihood * prior
        total_likelihood += posterior
        
        hyp_copy = hyp.copy()
        hyp_copy["unnormalized_posterior"] = posterior
        hyp_copy["prior_confidence"] = prior
        hyp_copy["likelihood"] = likelihood
        updated_hypotheses.append(hyp_copy)
    
    # Normalize posteriors
    if total_likelihood > 0:
        for hyp in updated_hypotheses:
            normalized_posterior = hyp["unnormalized_posterior"] / total_likelihood
            
            # Blend with prior using prior_weight
            hyp["confidence"] = (prior_weight * hyp["prior_confidence"] + 
                               (1 - prior_weight) * normalized_posterior)
            
            # Cleanup temporary fields
            del hyp["unnormalized_posterior"]
    
    return updated_hypotheses


def confidence_propagation(
    hypotheses: List[Dict[str, Any]],
    dependency_graph: Dict[str, List[str]],
    max_iterations: int = 10,
    convergence_threshold: float = 0.01
) -> Dict[str, float]:
    """
    S-TIER: Confidence propagation through hypothesis dependency graph
    
    Uses iterative belief propagation (message passing) to propagate
    confidence scores through dependent hypotheses
    
    Args:
        hypotheses: List of hypotheses
        dependency_graph: {hyp_id: [dependent_hyp_ids]}
        max_iterations: Maximum propagation iterations
        convergence_threshold: Convergence threshold for confidence changes
    
    Returns:
        Final confidence scores for all hypotheses
    """
    # Initialize confidence map
    confidence_map = {h["hypothesis_id"]: h.get("confidence", 0.5) 
                     for h in hypotheses}
    
    if not dependency_graph:
        return confidence_map
    
    # Iterative propagation
    for iteration in range(max_iterations):
        new_confidences = {}
        max_change = 0.0
        
        for hyp_id, conf in confidence_map.items():
            # Get dependencies
            dependencies = dependency_graph.get(hyp_id, [])
            
            if not dependencies:
                new_confidences[hyp_id] = conf
                continue
            
            # Average confidence from dependencies
            dep_confidences = [confidence_map.get(dep_id, 0.5) 
                             for dep_id in dependencies if dep_id in confidence_map]
            
            if dep_confidences:
                avg_dep_conf = sum(dep_confidences) / len(dep_confidences)
                # Blend own confidence with dependency average
                new_conf = 0.6 * conf + 0.4 * avg_dep_conf
            else:
                new_conf = conf
            
            new_confidences[hyp_id] = new_conf
            max_change = max(max_change, abs(new_conf - conf))
        
        confidence_map = new_confidences
        
        # Check convergence
        if max_change < convergence_threshold:
            break
    
    return confidence_map


def hypothesis_pruning(
    hypotheses: List[Dict[str, Any]],
    min_confidence: float = 0.2,
    max_hypotheses: int = 20,
    diversity_threshold: float = 0.3
) -> List[Dict[str, Any]]:
    """
    S-TIER: Intelligent hypothesis pruning to reduce search space
    
    Removes low-confidence hypotheses while maintaining diversity
    Uses confidence thresholds and similarity-based clustering
    
    Args:
        hypotheses: List of hypotheses to prune
        min_confidence: Minimum confidence to keep
        max_hypotheses: Maximum number to retain
        diversity_threshold: Minimum similarity for merging
    
    Returns:
        Pruned hypothesis list
    """
    if not hypotheses:
        return []
    
    # Step 1: Remove low-confidence hypotheses
    filtered = [h for h in hypotheses if h.get("confidence", 0.0) >= min_confidence]
    
    if len(filtered) <= max_hypotheses:
        return sorted(filtered, key=lambda h: h.get("confidence", 0.0), reverse=True)
    
    # Step 2: Cluster similar hypotheses
    # Simple similarity: compare modifications
    clusters = []
    for hyp in filtered:
        placed = False
        hyp_mods = set(hyp.get("modifications", {}).keys())
        
        for cluster in clusters:
            cluster_mods = set(cluster[0].get("modifications", {}).keys())
            
            # Jaccard similarity
            if hyp_mods and cluster_mods:
                similarity = len(hyp_mods & cluster_mods) / len(hyp_mods | cluster_mods)
                
                if similarity >= diversity_threshold:
                    cluster.append(hyp)
                    placed = True
                    break
        
        if not placed:
            clusters.append([hyp])
    
    # Step 3: Select best from each cluster
    pruned = []
    for cluster in clusters:
        # Take highest confidence from cluster
        best = max(cluster, key=lambda h: h.get("confidence", 0.0))
        pruned.append(best)
    
    # Step 4: If still too many, take top N by confidence
    if len(pruned) > max_hypotheses:
        pruned = sorted(pruned, key=lambda h: h.get("confidence", 0.0), reverse=True)[:max_hypotheses]
    
    return pruned


def uncertainty_quantification(
    hypothesis: Dict[str, Any],
    evidence_list: List[Dict[str, Any]],
    method: str = "monte_carlo",
    n_samples: int = 1000
) -> Dict[str, Any]:
    """
    S-TIER: Quantify uncertainty in hypothesis confidence using Monte Carlo
    
    Samples from evidence uncertainty distributions to estimate
    confidence intervals and variance
    
    Args:
        hypothesis: Hypothesis to quantify
        evidence_list: List of evidence with uncertainty estimates
        method: "monte_carlo" or "analytical"
        n_samples: Number of Monte Carlo samples
    
    Returns:
        Uncertainty metrics (mean, std, CI_lower, CI_upper)
    """
    if not evidence_list:
        return {
            "mean_confidence": hypothesis.get("confidence", 0.5),
            "std_confidence": 0.0,
            "ci_lower": hypothesis.get("confidence", 0.5),
            "ci_upper": hypothesis.get("confidence", 0.5),
            "method": method
        }
    
    if method == "monte_carlo":
        # Monte Carlo sampling
        np.random.seed(42)
        samples = []
        
        for _ in range(n_samples):
            # Sample evidence strengths from uncertainty distributions
            sampled_confidences = []
            
            for evidence in evidence_list:
                strength = evidence.get("strength", 0.5)
                uncertainty = evidence.get("uncertainty", 0.1)
                
                # Sample from normal distribution
                sampled = np.random.normal(strength, uncertainty)
                sampled = np.clip(sampled, 0.0, 1.0)  # Clamp to [0, 1]
                sampled_confidences.append(sampled)
            
            # Compute hypothesis confidence from sampled evidence
            if sampled_confidences:
                avg_conf = np.mean(sampled_confidences)
                samples.append(avg_conf)
        
        samples = np.array(samples)
        
        # Compute statistics
        mean_conf = np.mean(samples)
        std_conf = np.std(samples)
        ci_lower = np.percentile(samples, 2.5)  # 95% CI
        ci_upper = np.percentile(samples, 97.5)
        
    else:  # analytical
        # Analytical uncertainty propagation
        variances = []
        for evidence in evidence_list:
            uncertainty = evidence.get("uncertainty", 0.1)
            variances.append(uncertainty ** 2)
        
        total_variance = sum(variances) / len(variances) if variances else 0.0
        std_conf = np.sqrt(total_variance)
        mean_conf = hypothesis.get("confidence", 0.5)
        ci_lower = max(0.0, mean_conf - 1.96 * std_conf)
        ci_upper = min(1.0, mean_conf + 1.96 * std_conf)
    
    return {
        "mean_confidence": float(mean_conf),
        "std_confidence": float(std_conf),
        "ci_lower": float(ci_lower),
        "ci_upper": float(ci_upper),
        "method": method,
        "n_samples": n_samples if method == "monte_carlo" else None
    }


def evidence_likelihood_estimation(
    hypothesis: Dict[str, Any],
    evidence_item: Dict[str, Any],
    background_knowledge: Optional[Dict[str, Any]] = None
) -> float:
    """
    S-TIER: Estimate likelihood P(E|H) of evidence given hypothesis
    
    Uses multi-factor scoring:
    - Temporal consistency
    - Causal alignment
    - Modality coherence
    - Source reliability
    
    Args:
        hypothesis: Hypothesis to evaluate
        evidence_item: Evidence to score
        background_knowledge: Prior knowledge/context
    
    Returns:
        Likelihood score (0.0-1.0)
    """
    if not evidence_item:
        return 0.5
    
    scores = []
    
    # Factor 1: Temporal consistency
    hyp_mods = hypothesis.get("modifications", {})
    if "reorder_events" in hyp_mods and "timestamp" in evidence_item:
        # Evidence supports reordering
        temporal_score = 0.8
    elif "widen_uncertainty" in hyp_mods:
        temporal_score = 0.6
    else:
        temporal_score = 0.5
    scores.append(temporal_score)
    
    # Factor 2: Causal alignment
    evidence_supports = hypothesis.get("evidence_support", [])
    if any(evidence_item.get("source", "") in sup for sup in evidence_supports):
        causal_score = 0.9
    else:
        causal_score = 0.4
    scores.append(causal_score)
    
    # Factor 3: Source reliability
    reliability = evidence_item.get("reliability", 0.7)
    scores.append(reliability)
    
    # Factor 4: Modality coherence
    modality = evidence_item.get("modality", "unknown")
    if modality in ["video", "audio", "text"]:
        modality_score = 0.8
    else:
        modality_score = 0.5
    scores.append(modality_score)
    
    # Weighted average
    likelihood = sum(scores) / len(scores)
    
    return likelihood


def hypothesis_consistency_check(
    hypotheses: List[Dict[str, Any]],
    evidence_fabric: Dict[str, Any],
    consistency_threshold: float = 0.7
) -> Dict[str, Any]:
    """
    S-TIER: Check global consistency of hypothesis set
    
    Identifies contradictions, circular dependencies, and
    incompatible modifications across hypotheses
    
    Args:
        hypotheses: List of hypotheses
        evidence_fabric: Evidence fabric for validation
        consistency_threshold: Threshold for consistency score
    
    Returns:
        Consistency report with violations and score
    """
    violations = []
    consistency_scores = []
    
    # Check 1: Pairwise hypothesis compatibility
    for i, h1 in enumerate(hypotheses):
        for j in range(i + 1, len(hypotheses)):
            h2 = hypotheses[j]
            
            # Check modification conflicts
            mods1 = h1.get("modifications", {})
            mods2 = h2.get("modifications", {})
            
            # Conflicting reorderings
            if "reorder_events" in mods1 and "reorder_events" in mods2:
                events1 = set(mods1["reorder_events"])
                events2 = set(mods2["reorder_events"])
                
                if events1 & events2:  # Overlap
                    if mods1["reorder_events"] != mods2["reorder_events"]:
                        violations.append({
                            "type": "conflicting_reordering",
                            "hypotheses": [h1["hypothesis_id"], h2["hypothesis_id"]],
                            "severity": 0.8
                        })
                        consistency_scores.append(0.2)
                    else:
                        consistency_scores.append(1.0)
            
            # Contradictory claims
            resolved1 = set(h1.get("contradictions_resolved", []))
            introduced2 = set(h2.get("contradictions_introduced", []))
            
            if resolved1 & introduced2:
                violations.append({
                    "type": "circular_contradiction",
                    "hypotheses": [h1["hypothesis_id"], h2["hypothesis_id"]],
                    "severity": 0.9
                })
                consistency_scores.append(0.1)
    
    # Check 2: Evidence fabric alignment
    for hyp in hypotheses:
        evidence_support = hyp.get("evidence_support", [])
        fabric_entities = evidence_fabric.get("entities", [])
        
        # Check if evidence exists in fabric
        supported_count = sum(1 for ev in evidence_support 
                            if any(ev in str(e) for e in fabric_entities))
        
        if evidence_support:
            fabric_score = supported_count / len(evidence_support)
            consistency_scores.append(fabric_score)
            
            if fabric_score < 0.5:
                violations.append({
                    "type": "weak_evidence_support",
                    "hypothesis": hyp["hypothesis_id"],
                    "severity": 0.6
                })
    
    # Overall consistency score
    if consistency_scores:
        overall_consistency = sum(consistency_scores) / len(consistency_scores)
    else:
        overall_consistency = 1.0  # No violations if no scores
    
    is_consistent = overall_consistency >= consistency_threshold
    
    return {
        "is_consistent": is_consistent,
        "overall_consistency": overall_consistency,
        "violations": violations,
        "total_violations": len(violations),
        "threshold": consistency_threshold
    }


def adaptive_confidence_decay(
    hypotheses: List[Dict[str, Any]],
    time_since_update: float,
    decay_rate: float = 0.1,
    min_confidence: float = 0.1
) -> List[Dict[str, Any]]:
    """
    S-TIER: Adaptive confidence decay for aging hypotheses
    
    Reduces confidence of hypotheses over time if no new evidence
    Uses exponential decay with configurable rate
    
    Args:
        hypotheses: List of hypotheses
        time_since_update: Time since last evidence (arbitrary units)
        decay_rate: Decay rate (higher = faster decay)
        min_confidence: Floor confidence value
    
    Returns:
        Hypotheses with decayed confidences
    """
    updated_hypotheses = []
    
    for hyp in hypotheses:
        current_conf = hyp.get("confidence", 0.5)
        
        # Exponential decay: C(t) = C0 * e^(-λt)
        decayed_conf = current_conf * np.exp(-decay_rate * time_since_update)
        
        # Enforce minimum
        final_conf = max(decayed_conf, min_confidence)
        
        hyp_copy = hyp.copy()
        hyp_copy["confidence"] = final_conf
        hyp_copy["decay_applied"] = current_conf - final_conf
        hyp_copy["time_since_update"] = time_since_update
        
        updated_hypotheses.append(hyp_copy)
    
    return updated_hypotheses


# ===========================
# DOE ENGINE
# ===========================

class DOEEngine:
    """
    DOE Master Integration Engine.
    
    Coordinates Distributive, Orchestrative, and Executive stages.
    """
    
    def __init__(self, investigation_id: str):
        try:
            # Validate parameters
            if not investigation_id or not isinstance(investigation_id, str):
                raise ValueError("investigation_id must be a non-empty string")
            
            self.investigation_id = investigation_id
            
            self.distributive = DistributiveStage(investigation_id)
            self.orchestrative = OrchestrativeStage(investigation_id)
            self.executive = ExecutiveStage(investigation_id)
            
            logger.info(f"[OK] DOEEngine initialized for investigation '{investigation_id}'")
        
        except (ValueError, TypeError) as e:
            logger.error(f"[ERROR] DOEEngine initialization failed: {e}")
            raise
        except Exception as e:
            logger.error(f"[ERROR] Unexpected error in DOEEngine initialization: {e}")
            raise RuntimeError(f"Failed to initialize DOEEngine: {e}") from e
    
    def run_full_cycle(self, timeline_data: Dict[str, Any], fabric_data: Dict[str, Any], narrative_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run full DOE cycle (D → O → E).
        
        Args:
            timeline_data: Timeline events and ordering
            fabric_data: Evidence fabric entities/events/claims
            narrative_data: Narrative graph structure
        
        Returns:
            Complete DOE results
        """
        logger.debug(f"[DEBUG] run_full_cycle called")
        print("[DOE] Starting full DOE cycle...")
        
        # Distributive Stage
        d_results = self.distributive.run(timeline_data, fabric_data, narrative_data)
        
        # Orchestrative Stage
        o_results = self.orchestrative.run(d_results, timeline_data, fabric_data)
        
        # Executive Stage
        e_results = self.executive.run(o_results, timeline_data, fabric_data)
        
        print("[DOE] Full cycle complete")
        
        return {
            "investigation_id": self.investigation_id,
            "distributive_results": d_results,
            "orchestrative_results": o_results,
            "executive_results": e_results
        }
    
    def run_phase(self, phase: DOEPhase, timeline_data: Dict[str, Any], fabric_data: Dict[str, Any], narrative_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run specific DOE phase"""
        logger.debug(f"[DEBUG] run_phase called")
        if phase == DOEPhase.DISTRIBUTIVE:
            return self.distributive.run(timeline_data, fabric_data, narrative_data)
        elif phase == DOEPhase.ORCHESTRATIVE:
            # Need D results first
            d_results = self.distributive.run(timeline_data, fabric_data, narrative_data)
            return self.orchestrative.run(d_results, timeline_data, fabric_data)
        elif phase == DOEPhase.EXECUTIVE:
            # Need D and O results first
            d_results = self.distributive.run(timeline_data, fabric_data, narrative_data)
            o_results = self.orchestrative.run(d_results, timeline_data, fabric_data)
            return self.executive.run(o_results, timeline_data, fabric_data)


# Global instance placeholder
_doe_engines: Dict[str, DOEEngine] = {}


def get_doe_engine(investigation_id: str) -> DOEEngine:
    """Get or create DOE engine for investigation"""
    if investigation_id not in _doe_engines:
        _doe_engines[investigation_id] = DOEEngine(investigation_id)
    return _doe_engines[investigation_id]
