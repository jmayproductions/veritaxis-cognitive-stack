"""
Corporate Infiltration - Executive targeting and behavioral modeling.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set
from enum import Enum

from ..core.base import PsychModel


class TargetingPhase(Enum):
    RECONNAISSANCE = "reconnaissance"
    PROFILING = "profiling"
    APPROACH = "approach"
    CULTIVATION = "cultivation"
    ACTIVATION = "activation"


@dataclass
class ExecutiveProfile:
    """Profile for executive targeting."""
    target_id: str
    role: str
    company: str
    access_level: float  # 0-1, what they can access
    influence_level: float  # 0-1, organizational influence
    vulnerability_map: Dict[str, float] = field(default_factory=dict)
    behavioral_patterns: List[str] = field(default_factory=list)
    social_network: List[str] = field(default_factory=list)
    security_awareness: float = 0.5
    grooming_progress: float = 0.0


class ExecTargetGroomer(PsychModel):
    """
    Executive Target Grooming Loop
    Systematic approach to cultivating executive-level sources
    within target organizations.
    """
    
    def __init__(self):
        super().__init__()
        self.targets: Dict[str, ExecutiveProfile] = {}
        
        self.phase_requirements = {
            TargetingPhase.RECONNAISSANCE: {
                "duration_weeks": 2,
                "activities": ["osint_collection", "social_media_analysis", "network_mapping"],
                "success_criteria": 0.3
            },
            TargetingPhase.PROFILING: {
                "duration_weeks": 4,
                "activities": ["vulnerability_assessment", "behavioral_analysis", "trigger_identification"],
                "success_criteria": 0.5
            },
            TargetingPhase.APPROACH: {
                "duration_weeks": 6,
                "activities": ["casual_contact", "common_ground_establishment", "trust_building"],
                "success_criteria": 0.6
            },
            TargetingPhase.CULTIVATION: {
                "duration_weeks": 12,
                "activities": ["relationship_deepening", "dependency_creation", "small_favors"],
                "success_criteria": 0.75
            },
            TargetingPhase.ACTIVATION: {
                "duration_weeks": 4,
                "activities": ["request_framing", "commitment_securing", "control_establishment"],
                "success_criteria": 0.85
            }
        }
        
        self.vulnerability_vectors = [
            "ego", "greed", "ideology", "coercion", "revenge",
            "career_frustration", "financial_pressure", "relationship_issues",
            "recognition_need", "adventure_seeking"
        ]
    
    def register_target(self, profile: ExecutiveProfile) -> Dict:
        """Register new target for grooming."""
        self.targets[profile.target_id] = profile
        return {
            "target_id": profile.target_id,
            "registered": True,
            "initial_assessment": self._initial_assessment(profile)
        }
    
    def _initial_assessment(self, profile: ExecutiveProfile) -> Dict:
        """Generate initial target assessment."""
        vuln_score = sum(profile.vulnerability_map.values()) / max(1, len(profile.vulnerability_map))
        
        # Higher access/influence + higher vulnerability = better target
        target_value = (profile.access_level * 0.4 + profile.influence_level * 0.3) * (1 + vuln_score * 0.3)
        
        difficulty = profile.security_awareness * 0.6 + (1 - vuln_score) * 0.4
        
        return {
            "target_value": min(1.0, target_value),
            "difficulty": difficulty,
            "estimated_timeline_weeks": int(28 * (1 + difficulty * 0.5)),
            "recommended_approach": self._recommend_approach(profile)
        }
    
    def _recommend_approach(self, profile: ExecutiveProfile) -> str:
        """Recommend primary approach vector."""
        if not profile.vulnerability_map:
            return "requires_profiling"
        
        best_vuln = max(profile.vulnerability_map, key=profile.vulnerability_map.get)
        
        approach_map = {
            "ego": "flattery_networking",
            "greed": "business_opportunity",
            "ideology": "aligned_cause",
            "career_frustration": "mentor_role",
            "recognition_need": "spotlight_offer"
        }
        
        return approach_map.get(best_vuln, "relationship_building")
    
    def execute_phase(
        self,
        target_id: str,
        phase: TargetingPhase,
        activity: str,
        success_level: float
    ) -> Dict:
        """Execute grooming phase activity."""
        if target_id not in self.targets:
            return {"error": "Target not registered"}
        
        target = self.targets[target_id]
        config = self.phase_requirements[phase]
        
        if activity not in config["activities"]:
            return {"error": f"Invalid activity for {phase.value}"}
        
        # Calculate progress increment
        increment = success_level * (1.0 - target.security_awareness * 0.3) / len(config["activities"])
        target.grooming_progress = min(1.0, target.grooming_progress + increment)
        
        # Check phase completion
        phase_complete = target.grooming_progress >= config["success_criteria"]
        
        return {
            "target_id": target_id,
            "phase": phase.value,
            "activity": activity,
            "success_level": success_level,
            "grooming_progress": target.grooming_progress,
            "phase_complete": phase_complete,
            "next_phase": self._next_phase(phase).value if phase_complete else phase.value
        }
    
    def _next_phase(self, current: TargetingPhase) -> TargetingPhase:
        """Get next phase in sequence."""
        phases = list(TargetingPhase)
        idx = phases.index(current)
        return phases[min(idx + 1, len(phases) - 1)]
    
    def get_status(self, target_id: str) -> Dict:
        """Get current grooming status."""
        if target_id not in self.targets:
            return {"error": "Target not found"}
        
        target = self.targets[target_id]
        
        # Determine current phase
        current_phase = TargetingPhase.RECONNAISSANCE
        for phase in TargetingPhase:
            if target.grooming_progress >= self.phase_requirements[phase]["success_criteria"]:
                current_phase = self._next_phase(phase)
        
        return {
            "target_id": target_id,
            "current_phase": current_phase.value,
            "overall_progress": target.grooming_progress,
            "access_level": target.access_level,
            "influence_level": target.influence_level,
            "security_awareness": target.security_awareness
        }
    
    def analyze(self, data: Dict) -> Dict:
        target_id = data.get("target_id")
        if target_id and target_id in self.targets:
            return self.get_status(target_id)
        return {"registered_targets": list(self.targets.keys())}


class LeadershipShadowing(PsychModel):
    """
    Leadership Shadowing & Behavioral Modeling
    Builds behavioral models of executives for impersonation or prediction.
    """
    
    def __init__(self):
        super().__init__()
        self.behavioral_models: Dict[str, Dict] = {}
        
        self.behavior_dimensions = [
            "communication_style", "decision_patterns", "stress_responses",
            "relationship_dynamics", "priorities", "triggers", "blind_spots"
        ]
    
    def build_model(
        self,
        target_id: str,
        observations: Dict[str, List[str]]
    ) -> Dict:
        """Build behavioral model from observations."""
        model = {
            "target_id": target_id,
            "observations_count": sum(len(v) for v in observations.values()),
            "dimensions_covered": len([d for d in self.behavior_dimensions if d in observations]),
            "patterns": {},
            "model_confidence": 0.0
        }
        
        # Extract patterns
        for dim in self.behavior_dimensions:
            if dim in observations and observations[dim]:
                model["patterns"][dim] = {
                    "sample_size": len(observations[dim]),
                    "primary_pattern": observations[dim][0] if observations[dim] else None,
                    "variations": observations[dim][1:3] if len(observations[dim]) > 1 else []
                }
        
        # Calculate confidence
        model["model_confidence"] = len(model["patterns"]) / len(self.behavior_dimensions)
        
        self.behavioral_models[target_id] = model
        return model
    
    def predict_response(
        self,
        target_id: str,
        scenario: str,
        scenario_type: str
    ) -> Dict:
        """Predict target response to scenario."""
        if target_id not in self.behavioral_models:
            return {"error": "No model exists for target"}
        
        model = self.behavioral_models[target_id]
        
        # Map scenario type to relevant dimensions
        type_dimension_map = {
            "crisis": ["stress_responses", "decision_patterns", "priorities"],
            "opportunity": ["decision_patterns", "priorities", "communication_style"],
            "conflict": ["stress_responses", "relationship_dynamics", "triggers"],
            "negotiation": ["communication_style", "decision_patterns", "blind_spots"]
        }
        
        relevant_dims = type_dimension_map.get(scenario_type, ["decision_patterns"])
        
        predictions = {}
        for dim in relevant_dims:
            if dim in model["patterns"]:
                pattern = model["patterns"][dim]
                predictions[dim] = pattern["primary_pattern"]
        
        return {
            "target_id": target_id,
            "scenario": scenario,
            "scenario_type": scenario_type,
            "predicted_behaviors": predictions,
            "prediction_confidence": model["model_confidence"] * 0.8
        }
    
    def generate_impersonation_guide(self, target_id: str) -> Dict:
        """Generate guide for impersonating target in communications."""
        if target_id not in self.behavioral_models:
            return {"error": "No model exists"}
        
        model = self.behavioral_models[target_id]
        
        guide = {
            "target_id": target_id,
            "communication_style": model["patterns"].get("communication_style", {}).get("primary_pattern"),
            "key_phrases": [],  # Would be populated from analysis
            "decision_tendencies": model["patterns"].get("decision_patterns", {}).get("primary_pattern"),
            "avoid": model["patterns"].get("blind_spots", {}).get("primary_pattern"),
            "usability_score": model["model_confidence"]
        }
        
        return guide
    
    def analyze(self, data: Dict) -> Dict:
        target_id = data.get("target_id")
        if target_id and target_id in self.behavioral_models:
            return self.behavioral_models[target_id]
        return {"modeled_targets": list(self.behavioral_models.keys())}


class CorporateInfiltrationPipeline(PsychModel):
    """
    Full pipeline for corporate infiltration operations.
    """
    
    def __init__(self):
        super().__init__()
        self.operations: Dict[str, Dict] = {}
        
        self.infiltration_methods = {
            "job_placement": {"setup_time_weeks": 12, "access_potential": 0.8, "detection_risk": 0.3},
            "vendor_access": {"setup_time_weeks": 6, "access_potential": 0.5, "detection_risk": 0.2},
            "social_engineering": {"setup_time_weeks": 4, "access_potential": 0.4, "detection_risk": 0.4},
            "insider_recruitment": {"setup_time_weeks": 16, "access_potential": 0.9, "detection_risk": 0.5},
            "contractor_cover": {"setup_time_weeks": 8, "access_potential": 0.6, "detection_risk": 0.25}
        }
    
    def plan_operation(
        self,
        operation_id: str,
        target_company: str,
        objectives: List[str],
        method: str,
        timeline_weeks: int
    ) -> Dict:
        """Plan infiltration operation."""
        if method not in self.infiltration_methods:
            method = "social_engineering"
        
        config = self.infiltration_methods[method]
        
        feasibility = min(1.0, timeline_weeks / config["setup_time_weeks"])
        
        operation = {
            "operation_id": operation_id,
            "target_company": target_company,
            "objectives": objectives,
            "method": method,
            "timeline_weeks": timeline_weeks,
            "feasibility": feasibility,
            "access_potential": config["access_potential"] * feasibility,
            "detection_risk": config["detection_risk"] * (2 - feasibility),  # Rush increases risk
            "phases": self._generate_phases(method, timeline_weeks),
            "status": "planned"
        }
        
        self.operations[operation_id] = operation
        return operation
    
    def _generate_phases(self, method: str, total_weeks: int) -> List[Dict]:
        """Generate operation phases."""
        phases = [
            {"name": "preparation", "duration_pct": 0.25},
            {"name": "insertion", "duration_pct": 0.15},
            {"name": "establishment", "duration_pct": 0.20},
            {"name": "collection", "duration_pct": 0.30},
            {"name": "exfiltration", "duration_pct": 0.10}
        ]
        
        return [
            {
                "name": p["name"],
                "duration_weeks": int(total_weeks * p["duration_pct"]),
                "status": "pending"
            }
            for p in phases
        ]
    
    def update_status(self, operation_id: str, phase: str, status: str) -> Dict:
        """Update operation phase status."""
        if operation_id not in self.operations:
            return {"error": "Operation not found"}
        
        op = self.operations[operation_id]
        for p in op["phases"]:
            if p["name"] == phase:
                p["status"] = status
                break
        
        # Update overall status
        statuses = [p["status"] for p in op["phases"]]
        if all(s == "complete" for s in statuses):
            op["status"] = "complete"
        elif any(s == "failed" for s in statuses):
            op["status"] = "compromised"
        elif any(s == "in_progress" for s in statuses):
            op["status"] = "active"
        
        return op
    
    def analyze(self, data: Dict) -> Dict:
        op_id = data.get("operation_id")
        if op_id and op_id in self.operations:
            return self.operations[op_id]
        return {"active_operations": list(self.operations.keys())}


class InsiderThreatModeler(PsychModel):
    """
    Models insider threat probability within organizations.
    Can be used defensively or to identify potential assets.
    """
    
    def __init__(self):
        super().__init__()
        self.threat_indicators = {
            "access_anomalies": 0.15,
            "behavioral_changes": 0.12,
            "financial_stress": 0.13,
            "job_dissatisfaction": 0.12,
            "policy_violations": 0.10,
            "unusual_hours": 0.08,
            "data_hoarding": 0.12,
            "social_withdrawal": 0.08,
            "external_communications": 0.10
        }
    
    def assess_individual(
        self,
        employee_id: str,
        indicator_scores: Dict[str, float],
        access_level: float,
        tenure_years: float
    ) -> Dict:
        """Assess individual insider threat risk."""
        weighted_score = 0.0
        triggered = []
        
        for indicator, weight in self.threat_indicators.items():
            score = indicator_scores.get(indicator, 0.0)
            if score > 0.5:
                triggered.append(indicator)
            weighted_score += score * weight
        
        # Adjust for access (higher access = more damage potential)
        damage_potential = weighted_score * (0.5 + access_level * 0.5)
        
        # Tenure adjustment (newer employees are watched more closely)
        tenure_factor = min(1.0, tenure_years / 5)
        adjusted_risk = damage_potential * (1.1 - tenure_factor * 0.2)
        
        return {
            "employee_id": employee_id,
            "threat_score": min(1.0, adjusted_risk),
            "damage_potential": damage_potential,
            "triggered_indicators": triggered,
            "risk_level": self._risk_level(adjusted_risk),
            "recommended_action": self._recommend_action(adjusted_risk, triggered)
        }
    
    def _risk_level(self, score: float) -> str:
        if score < 0.2:
            return "low"
        elif score < 0.4:
            return "moderate"
        elif score < 0.6:
            return "elevated"
        elif score < 0.8:
            return "high"
        return "critical"
    
    def _recommend_action(self, score: float, triggered: List[str]) -> str:
        if score >= 0.7:
            return "immediate_investigation"
        elif score >= 0.5:
            return "enhanced_monitoring"
        elif len(triggered) >= 3:
            return "behavioral_interview"
        elif score >= 0.3:
            return "periodic_review"
        return "standard_monitoring"
    
    def analyze(self, data: Dict) -> Dict:
        return self.assess_individual(
            data.get("employee_id", "unknown"),
            data.get("indicators", {}),
            data.get("access_level", 0.5),
            data.get("tenure_years", 2.0)
        )


class CompetitorIntelAnalyzer(PsychModel):
    """
    Analyzes competitor organizations for intelligence opportunities.
    """
    
    def __init__(self):
        super().__init__()
        self.intel_sources = {
            "public_filings": {"reliability": 0.9, "timeliness": 0.3, "depth": 0.4},
            "trade_publications": {"reliability": 0.7, "timeliness": 0.6, "depth": 0.5},
            "conference_attendance": {"reliability": 0.8, "timeliness": 0.7, "depth": 0.6},
            "employee_linkedin": {"reliability": 0.6, "timeliness": 0.8, "depth": 0.4},
            "job_postings": {"reliability": 0.8, "timeliness": 0.9, "depth": 0.5},
            "patent_filings": {"reliability": 0.95, "timeliness": 0.4, "depth": 0.7},
            "supplier_network": {"reliability": 0.5, "timeliness": 0.6, "depth": 0.6}
        }
    
    def assess_target_company(
        self,
        company_name: str,
        industry: str,
        intel_priorities: List[str],
        available_sources: List[str]
    ) -> Dict:
        """Assess competitor intelligence collection opportunities."""
        collection_plan = []
        
        for source in available_sources:
            if source in self.intel_sources:
                config = self.intel_sources[source]
                collection_plan.append({
                    "source": source,
                    "reliability": config["reliability"],
                    "timeliness": config["timeliness"],
                    "depth": config["depth"],
                    "priority": "high" if config["reliability"] > 0.7 else "medium"
                })
        
        # Sort by composite score
        collection_plan.sort(
            key=lambda x: x["reliability"] * 0.4 + x["timeliness"] * 0.3 + x["depth"] * 0.3,
            reverse=True
        )
        
        return {
            "target_company": company_name,
            "industry": industry,
            "intel_priorities": intel_priorities,
            "collection_plan": collection_plan[:5],  # Top 5 sources
            "coverage_score": len(available_sources) / len(self.intel_sources),
            "gaps": [s for s in self.intel_sources if s not in available_sources]
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.assess_target_company(
            data.get("company", "Unknown"),
            data.get("industry", "Unknown"),
            data.get("priorities", []),
            data.get("sources", list(self.intel_sources.keys()))
        )
