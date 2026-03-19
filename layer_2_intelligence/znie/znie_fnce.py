import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class FNCEInput:
    actor_id: str
    actor_type: str # individual, organization, state_entity, corporation
    narrative_text: str
    funding_sources: List[Dict[str, Any]] # {source: str, amount: float, type: str}
    network_edges: List[Dict[str, Any]] # {target: str, type: str, weight: float}
    temporal_alignment: Dict[str, Any] # {event_time: datetime, narrative_time: datetime, drift_hours: float}
    known_narrative_patterns: List[str] # Phrases known to be coordinated

@dataclass
class FNCEOutput:
    actor_id: str
    fncs: float
    primary_links: List[str]
    coordination_probability: float
    narrative_role: str
    industrial_war_linkage: Dict[str, Any]
    review_required: bool
    details: Dict[str, Any]

class FundingNetworkCorrelationEngine:
    """
    ZNIE Funding & Network Correlation Engine (FNCE)
    
    Purpose:
    Detect when narratives are materially aligned with money, institutions, 
    or coordinated networks — not just emotionally aligned.
    """
    
    def __init__(self):
        self.component_name = "FNCE"
        
    def analyze(self, inputs: FNCEInput) -> FNCEOutput:
        """
        Main analysis pipeline for FNCE.
        """
        # 1. Calculate Funding-Narrative Correlation Score (FNCS)
        fncs_data = self._calculate_fncs(inputs)
        
        # 2. Detect Coordinated Narrative
        coordination_data = self._detect_coordination(inputs)
        
        # 3. Check Defense Contractor & AI War Flag
        industrial_war_data = self._check_industrial_war_linkage(inputs)
        
        # 4. Determine Narrative Role
        narrative_role = self._determine_role(fncs_data['score'], coordination_data['probability'])
        
        # 5. Apply Fail-Safes
        review_required = self._apply_fail_safes(fncs_data, coordination_data, industrial_war_data, inputs)
        
        return FNCEOutput(
            actor_id=inputs.actor_id,
            fncs=fncs_data['score'],
            primary_links=fncs_data['primary_links'],
            coordination_probability=coordination_data['probability'],
            narrative_role=narrative_role,
            industrial_war_linkage=industrial_war_data,
            review_required=review_required,
            details={
                "fncs_components": fncs_data['components'],
                "coordination_details": coordination_data,
                "fail_safes_triggered": review_required # Simplified
            }
        )

    def _calculate_fncs(self, inputs: FNCEInput) -> Dict[str, Any]:
        """
        4. FUNDING–NARRATIVE CORRELATION SCORE (FNCS)
        Range: 0.0–1.0
        """
        # Component 1: Funding Dependency (0.0 - 0.4)
        # Heuristic: Ratio of funding from specific aligned sources vs total/diverse funding
        # Mock logic: Check if funding sources contain "defense" or "state"
        funding_dependency = 0.0
        primary_links = []
        
        for source in inputs.funding_sources:
            s_type = source.get("type", "").lower()
            s_name = source.get("source", "").lower()
            
            if "defense" in s_type or "state" in s_type or "foundation" in s_type:
                funding_dependency += 0.1
                primary_links.append(source.get("source"))
                
        funding_dependency = min(0.4, funding_dependency)
        
        # Component 2: Narrative Alignment (0.0 - 0.3)
        # Heuristic: Overlap with known narrative patterns
        narrative_alignment = 0.0
        matches = 0
        for pattern in inputs.known_narrative_patterns:
            if pattern.lower() in inputs.narrative_text.lower():
                matches += 1
        
        if matches > 0:
            narrative_alignment = min(0.3, matches * 0.1)
            
        # Component 3: Temporal Sync (0.0 - 0.2)
        # Heuristic: Low drift hours = high sync
        temporal_sync = 0.0
        drift = inputs.temporal_alignment.get("drift_hours", 100)
        if drift < 48:
            temporal_sync = 0.2
        elif drift < 96:
            temporal_sync = 0.1
            
        # Component 4: Symmetry Avoidance (0.0 - 0.1)
        # Passed from ZNIE main agent usually, but here we can check if edges include diverse views
        # Mock: If edges are all same type, penalty
        symmetry_avoidance = 0.05 # Default mock
        
        total_score = funding_dependency + narrative_alignment + temporal_sync + symmetry_avoidance
        
        return {
            "score": min(1.0, total_score),
            "primary_links": list(set(primary_links)),
            "components": {
                "funding_dependency": funding_dependency,
                "narrative_alignment": narrative_alignment,
                "temporal_sync": temporal_sync,
                "symmetry_avoidance": symmetry_avoidance
            }
        }

    def _detect_coordination(self, inputs: FNCEInput) -> Dict[str, Any]:
        """
        5. COORDINATED NARRATIVE DETECTION
        """
        # Mock logic based on inputs
        # In real system, this queries the graph for other nodes with same phrases in same window
        
        shared_phrases_count = 0
        for pattern in inputs.known_narrative_patterns:
            if pattern.lower() in inputs.narrative_text.lower():
                shared_phrases_count += 1
        
        drift = inputs.temporal_alignment.get("drift_hours", 100)
        
        # Probability calculation
        prob = 0.1
        if shared_phrases_count >= 1 and drift < 48:
            prob = 0.74 # As per spec example
        elif shared_phrases_count >= 1:
            prob = 0.4
            
        return {
            "probability": prob,
            "shared_phrases_detected": shared_phrases_count,
            "adoption_window_hours": drift
        }

    def _check_industrial_war_linkage(self, inputs: FNCEInput) -> Dict[str, Any]:
        """
        6. DEFENSE CONTRACTOR & AI WAR FLAG
        """
        defense_contractor_overlap = False
        for source in inputs.funding_sources:
            if "defense" in source.get("type", "").lower() or "contractor" in source.get("type", "").lower():
                defense_contractor_overlap = True
                break
                
        ai_warfare_language = "ai" in inputs.narrative_text.lower() and ("war" in inputs.narrative_text.lower() or "targeting" in inputs.narrative_text.lower())
        
        risk_level = "low"
        if defense_contractor_overlap and ai_warfare_language:
            risk_level = "critical"
        elif defense_contractor_overlap or ai_warfare_language:
            risk_level = "medium"
            
        return {
            "defense_contractor_overlap": defense_contractor_overlap,
            "ai_warfare_language": ai_warfare_language,
            "policy_influence": "direct" if defense_contractor_overlap else "indirect",
            "risk_level": risk_level
        }

    def _determine_role(self, fncs: float, coordination_prob: float) -> str:
        if fncs > 0.6 and coordination_prob > 0.7:
            return "amplifier"
        if fncs > 0.6:
            return "beneficiary"
        if coordination_prob > 0.7:
            return "vector"
        return "participant"

    def _apply_fail_safes(self, fncs_data, coordination_data, industrial_war_data, inputs) -> bool:
        """
        8. FAIL-SAFES (ANTI-PARANOIA)
        """
        # "No single-edge conclusions" -> Need min edges/sources to flag high risk
        if len(inputs.funding_sources) + len(inputs.network_edges) < 3:
            # Downgrade risk if not enough data
            if fncs_data['score'] > 0.5:
                fncs_data['score'] = 0.49 # Cap it
            return False # Do not require review if data is sparse (avoid false positives on noise)
            
        # "Funding alone cannot trigger penalty" -> Need narrative alignment too
        if fncs_data['components']['funding_dependency'] > 0 and fncs_data['components']['narrative_alignment'] == 0:
             # High funding but no narrative match? Maybe just a contractor doing their job, not propaganda.
             return False
             
        # Review required if high score or critical risk
        if fncs_data['score'] > 0.6 or industrial_war_data['risk_level'] == "critical":
            return True
            
        return False
