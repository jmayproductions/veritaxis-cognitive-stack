# Post-Polarization Restoration and Healing Systems
"""
Advanced systems for post-conflict narrative restoration, identity healing,
and cultural reconciliation. Implements Post-Polarization Restoration Engine (PPRE),
Identity Unbinding Framework, and Convergence Protocols.
"""

from ..core.base_model import PsychModel
from typing import Dict, List, Tuple, Optional, Any, Union
import numpy as np
from dataclasses import dataclass
from enum import Enum


class PolarizationLevel(Enum):
    MINIMAL = "minimal"
    MODERATE = "moderate" 
    SEVERE = "severe"
    EXTREME = "extreme"


class RestorationType(Enum):
    NARRATIVE_BRIDGE_BUILDING = "narrative_bridge_building"
    IDENTITY_INTEGRATION = "identity_integration"
    EMPATHY_RESTORATION = "empathy_restoration"
    TRUST_RECONSTRUCTION = "trust_reconstruction"
    COLLECTIVE_HEALING = "collective_healing"


class ConvergenceStage(Enum):
    RECOGNITION = "recognition"
    DIALOGUE = "dialogue"
    UNDERSTANDING = "understanding"
    RECONCILIATION = "reconciliation"
    INTEGRATION = "integration"


@dataclass
class PolarizationAssessment:
    polarization_level: PolarizationLevel
    narrative_fragmentation_score: float
    identity_rigidity_index: float
    empathy_deficit_measure: float
    trust_erosion_level: float
    healing_potential_score: float


@dataclass
class RestorationProtocol:
    restoration_type: RestorationType
    convergence_stages: List[ConvergenceStage]
    estimated_duration_days: int
    success_probability: float
    required_interventions: List[str]


@dataclass
class HealingTrajectory:
    initial_assessment: PolarizationAssessment
    restoration_protocols: List[RestorationProtocol]
    convergence_timeline: Dict[str, int]
    risk_factors: List[str]
    success_indicators: List[str]


class PostPolarizationRestorationEngine(PsychModel):
    """
    Post-Polarization Restoration Engine (PPRE)
    Advanced system for healing polarized communities and restoring social cohesion.
    """
    
    def __init__(self):
        super().__init__()
        self.restoration_algorithms = {
            RestorationType.NARRATIVE_BRIDGE_BUILDING: {
                "base_duration": 90,
                "success_rate": 0.7,
                "required_empathy": 0.4
            },
            RestorationType.IDENTITY_INTEGRATION: {
                "base_duration": 120,
                "success_rate": 0.6,
                "required_empathy": 0.5
            },
            RestorationType.EMPATHY_RESTORATION: {
                "base_duration": 60,
                "success_rate": 0.8,
                "required_empathy": 0.3
            },
            RestorationType.TRUST_RECONSTRUCTION: {
                "base_duration": 150,
                "success_rate": 0.5,
                "required_empathy": 0.6
            },
            RestorationType.COLLECTIVE_HEALING: {
                "base_duration": 180,
                "success_rate": 0.4,
                "required_empathy": 0.7
            }
        }
        self.convergence_patterns = {
            ConvergenceStage.RECOGNITION: {"base_time": 14, "failure_rate": 0.3},
            ConvergenceStage.DIALOGUE: {"base_time": 30, "failure_rate": 0.4},
            ConvergenceStage.UNDERSTANDING: {"base_time": 45, "failure_rate": 0.3},
            ConvergenceStage.RECONCILIATION: {"base_time": 60, "failure_rate": 0.2},
            ConvergenceStage.INTEGRATION: {"base_time": 90, "failure_rate": 0.1}
        }
        self.healing_trajectories = []
        
    def analyze(self, community_data: Dict[str, Any], 
                polarization_indicators: Dict[str, float]) -> HealingTrajectory:
        """
        Comprehensive analysis of post-polarization restoration needs and protocols.
        """
        # Assess current polarization state
        assessment = self._assess_polarization(community_data, polarization_indicators)
        
        # Generate restoration protocols
        protocols = self._generate_restoration_protocols(assessment, community_data)
        
        # Calculate convergence timeline
        timeline = self._calculate_convergence_timeline(protocols, assessment)
        
        # Identify risk factors and success indicators
        risk_factors = self._identify_risk_factors(assessment, community_data)
        success_indicators = self._identify_success_indicators(assessment, protocols)
        
        trajectory = HealingTrajectory(
            initial_assessment=assessment,
            restoration_protocols=protocols,
            convergence_timeline=timeline,
            risk_factors=risk_factors,
            success_indicators=success_indicators
        )
        
        self.healing_trajectories.append({
            "community": community_data.get("name", "unknown"),
            "trajectory": trajectory,
            "timestamp": self._get_timestamp()
        })
        
        return trajectory
    
    def _assess_polarization(self, community_data: Dict[str, Any], 
                           indicators: Dict[str, float]) -> PolarizationAssessment:
        """Assess current level and characteristics of polarization."""
        
        # Calculate narrative fragmentation
        narrative_frag = indicators.get("narrative_fragmentation", 0.5)
        
        # Calculate identity rigidity
        identity_rigidity = indicators.get("identity_rigidity", 0.5)
        
        # Calculate empathy deficit
        empathy_deficit = indicators.get("empathy_deficit", 0.5)
        
        # Calculate trust erosion
        trust_erosion = indicators.get("trust_erosion", 0.5)
        
        # Overall polarization level
        overall_polarization = np.mean([narrative_frag, identity_rigidity, empathy_deficit, trust_erosion])
        
        if overall_polarization < 0.3:
            polarization_level = PolarizationLevel.MINIMAL
        elif overall_polarization < 0.5:
            polarization_level = PolarizationLevel.MODERATE
        elif overall_polarization < 0.8:
            polarization_level = PolarizationLevel.SEVERE
        else:
            polarization_level = PolarizationLevel.EXTREME
        
        # Calculate healing potential
        healing_potential = self._calculate_healing_potential(
            community_data, overall_polarization
        )
        
        return PolarizationAssessment(
            polarization_level=polarization_level,
            narrative_fragmentation_score=narrative_frag,
            identity_rigidity_index=identity_rigidity,
            empathy_deficit_measure=empathy_deficit,
            trust_erosion_level=trust_erosion,
            healing_potential_score=healing_potential
        )
    
    def _calculate_healing_potential(self, community_data: Dict[str, Any], 
                                   polarization_score: float) -> float:
        """Calculate the potential for successful healing."""
        
        # Community resilience factors
        social_capital = community_data.get("social_capital", 0.5)
        leadership_quality = community_data.get("leadership_quality", 0.5)
        shared_history = community_data.get("shared_positive_history", 0.5)
        external_support = community_data.get("external_support", 0.5)
        
        # Calculate base healing potential
        base_potential = np.mean([social_capital, leadership_quality, shared_history, external_support])
        
        # Adjust for polarization level (higher polarization reduces potential)
        polarization_penalty = polarization_score * 0.4
        
        healing_potential = max(0.1, base_potential - polarization_penalty)
        
        return healing_potential
    
    def _generate_restoration_protocols(self, assessment: PolarizationAssessment,
                                      community_data: Dict[str, Any]) -> List[RestorationProtocol]:
        """Generate appropriate restoration protocols based on assessment."""
        protocols = []
        
        # Determine needed restoration types
        needed_restorations = self._determine_needed_restorations(assessment)
        
        for restoration_type in needed_restorations:
            protocol = self._create_restoration_protocol(
                restoration_type, assessment, community_data
            )
            protocols.append(protocol)
        
        return protocols
    
    def _determine_needed_restorations(self, assessment: PolarizationAssessment) -> List[RestorationType]:
        """Determine which restoration types are needed based on assessment."""
        needed = []
        
        # Narrative bridge building for high fragmentation
        if assessment.narrative_fragmentation_score > 0.6:
            needed.append(RestorationType.NARRATIVE_BRIDGE_BUILDING)
        
        # Identity integration for high rigidity
        if assessment.identity_rigidity_index > 0.6:
            needed.append(RestorationType.IDENTITY_INTEGRATION)
        
        # Empathy restoration for high empathy deficit
        if assessment.empathy_deficit_measure > 0.5:
            needed.append(RestorationType.EMPATHY_RESTORATION)
        
        # Trust reconstruction for high trust erosion
        if assessment.trust_erosion_level > 0.7:
            needed.append(RestorationType.TRUST_RECONSTRUCTION)
        
        # Collective healing for severe/extreme polarization
        if assessment.polarization_level in [PolarizationLevel.SEVERE, PolarizationLevel.EXTREME]:
            needed.append(RestorationType.COLLECTIVE_HEALING)
        
        return needed
    
    def _create_restoration_protocol(self, restoration_type: RestorationType,
                                   assessment: PolarizationAssessment,
                                   community_data: Dict[str, Any]) -> RestorationProtocol:
        """Create specific restoration protocol."""
        
        algorithm = self.restoration_algorithms[restoration_type]
        
        # Adjust duration based on polarization severity
        severity_multiplier = {
            PolarizationLevel.MINIMAL: 0.7,
            PolarizationLevel.MODERATE: 1.0,
            PolarizationLevel.SEVERE: 1.5,
            PolarizationLevel.EXTREME: 2.0
        }
        
        base_duration = algorithm["base_duration"]
        duration = int(base_duration * severity_multiplier[assessment.polarization_level])
        
        # Adjust success probability based on healing potential
        base_success = algorithm["success_rate"]
        success_probability = min(0.95, base_success * assessment.healing_potential_score)
        
        # Determine convergence stages
        convergence_stages = self._determine_convergence_stages(restoration_type, assessment)
        
        # Generate required interventions
        interventions = self._generate_required_interventions(restoration_type, assessment)
        
        return RestorationProtocol(
            restoration_type=restoration_type,
            convergence_stages=convergence_stages,
            estimated_duration_days=duration,
            success_probability=success_probability,
            required_interventions=interventions
        )
    
    def _determine_convergence_stages(self, restoration_type: RestorationType,
                                    assessment: PolarizationAssessment) -> List[ConvergenceStage]:
        """Determine appropriate convergence stages for restoration type."""
        
        base_stages = [
            ConvergenceStage.RECOGNITION,
            ConvergenceStage.DIALOGUE,
            ConvergenceStage.UNDERSTANDING
        ]
        
        # Add additional stages based on restoration type
        if restoration_type in [RestorationType.TRUST_RECONSTRUCTION, RestorationType.COLLECTIVE_HEALING]:
            base_stages.extend([ConvergenceStage.RECONCILIATION, ConvergenceStage.INTEGRATION])
        elif restoration_type == RestorationType.IDENTITY_INTEGRATION:
            base_stages.append(ConvergenceStage.RECONCILIATION)
        
        return base_stages
    
    def _generate_required_interventions(self, restoration_type: RestorationType,
                                       assessment: PolarizationAssessment) -> List[str]:
        """Generate list of required interventions for restoration type."""
        
        intervention_map = {
            RestorationType.NARRATIVE_BRIDGE_BUILDING: [
                "Facilitated storytelling sessions",
                "Cross-group narrative workshops",
                "Shared history exploration",
                "Future visioning exercises"
            ],
            RestorationType.IDENTITY_INTEGRATION: [
                "Identity mapping workshops",
                "Intersectionality dialogue groups",
                "Cultural exchange programs",
                "Shared identity exploration"
            ],
            RestorationType.EMPATHY_RESTORATION: [
                "Perspective-taking exercises",
                "Structured intergroup contact",
                "Empathy circle facilitation",
                "Shared experience activities"
            ],
            RestorationType.TRUST_RECONSTRUCTION: [
                "Gradual trust-building activities",
                "Transparency initiatives", 
                "Accountability mechanisms",
                "Mutual support projects"
            ],
            RestorationType.COLLECTIVE_HEALING: [
                "Community healing circles",
                "Trauma-informed facilitation",
                "Collective ritual creation",
                "Restorative justice processes"
            ]
        }
        
        base_interventions = intervention_map.get(restoration_type, [])
        
        # Add assessment-specific interventions
        if assessment.empathy_deficit_measure > 0.7:
            base_interventions.append("Intensive empathy training")
        
        if assessment.trust_erosion_level > 0.8:
            base_interventions.append("Third-party mediation")
        
        return base_interventions
    
    def _calculate_convergence_timeline(self, protocols: List[RestorationProtocol],
                                      assessment: PolarizationAssessment) -> Dict[str, int]:
        """Calculate timeline for convergence stages across all protocols."""
        
        timeline = {}
        
        # Determine the longest protocol duration
        max_duration = max(p.estimated_duration_days for p in protocols) if protocols else 0
        
        # Calculate stage timelines
        total_stages = len(ConvergenceStage)
        stage_duration = max_duration // total_stages if total_stages > 0 else 0
        
        cumulative_time = 0
        for i, stage in enumerate(ConvergenceStage):
            cumulative_time += stage_duration
            timeline[stage.value] = cumulative_time
        
        return timeline
    
    def _identify_risk_factors(self, assessment: PolarizationAssessment,
                             community_data: Dict[str, Any]) -> List[str]:
        """Identify risk factors that could undermine restoration efforts."""
        risk_factors = []
        
        # Polarization-based risks
        if assessment.polarization_level == PolarizationLevel.EXTREME:
            risk_factors.append("Extreme polarization may resist initial interventions")
        
        if assessment.trust_erosion_level > 0.8:
            risk_factors.append("Severe trust erosion complicates relationship repair")
        
        if assessment.identity_rigidity_index > 0.7:
            risk_factors.append("High identity rigidity may prevent perspective shifts")
        
        # Community-based risks
        leadership_quality = community_data.get("leadership_quality", 0.5)
        if leadership_quality < 0.4:
            risk_factors.append("Weak leadership may undermine restoration efforts")
        
        external_pressure = community_data.get("external_pressure", 0.5)
        if external_pressure > 0.6:
            risk_factors.append("External pressures may sabotage internal healing")
        
        resource_availability = community_data.get("resource_availability", 0.5)
        if resource_availability < 0.4:
            risk_factors.append("Limited resources may constrain intervention scope")
        
        return risk_factors
    
    def _identify_success_indicators(self, assessment: PolarizationAssessment,
                                   protocols: List[RestorationProtocol]) -> List[str]:
        """Identify indicators of restoration success."""
        indicators = []
        
        # Generic success indicators
        indicators.extend([
            "Increased intergroup contact and cooperation",
            "Reduced inflammatory rhetoric in community discourse", 
            "Enhanced perspective-taking and empathy measures",
            "Improved community trust and social capital metrics"
        ])
        
        # Protocol-specific indicators
        for protocol in protocols:
            if protocol.restoration_type == RestorationType.NARRATIVE_BRIDGE_BUILDING:
                indicators.append("Emergence of shared narratives and common ground")
            elif protocol.restoration_type == RestorationType.IDENTITY_INTEGRATION:
                indicators.append("Development of inclusive, multi-faceted identity frameworks")
            elif protocol.restoration_type == RestorationType.EMPATHY_RESTORATION:
                indicators.append("Increased ability to understand opposing viewpoints")
            elif protocol.restoration_type == RestorationType.TRUST_RECONSTRUCTION:
                indicators.append("Successful completion of collaborative projects")
            elif protocol.restoration_type == RestorationType.COLLECTIVE_HEALING:
                indicators.append("Community participation in shared healing rituals")
        
        # Assessment-based indicators
        if assessment.healing_potential_score > 0.7:
            indicators.append("High healing potential suggests sustainable change")
        
        return indicators
    
    def simulate_healing_trajectory(self, trajectory: HealingTrajectory,
                                  days: int = 365) -> List[Dict[str, Any]]:
        """Simulate the healing trajectory over time."""
        simulation = []
        
        current_polarization = trajectory.initial_assessment.polarization_level
        current_trust = 1.0 - trajectory.initial_assessment.trust_erosion_level
        current_empathy = 1.0 - trajectory.initial_assessment.empathy_deficit_measure
        
        healing_rate = trajectory.initial_assessment.healing_potential_score / 100
        
        for day in range(1, days + 1):
            # Simulate healing progress
            if day in trajectory.convergence_timeline.values():
                # Convergence stage reached - boost healing
                healing_rate *= 1.1
                current_trust = min(1.0, current_trust + 0.05)
                current_empathy = min(1.0, current_empathy + 0.05)
            
            # Daily healing increment
            daily_improvement = healing_rate * 0.01
            current_trust = min(1.0, current_trust + daily_improvement)
            current_empathy = min(1.0, current_empathy + daily_improvement)
            
            # Random events can affect trajectory
            random_event = np.random.random()
            if random_event < 0.02:  # 2% chance of setback
                current_trust *= 0.95
                current_empathy *= 0.95
            elif random_event > 0.98:  # 2% chance of breakthrough
                current_trust = min(1.0, current_trust * 1.05)
                current_empathy = min(1.0, current_empathy * 1.05)
            
            # Update polarization level based on trust and empathy
            polarization_score = 1.0 - (current_trust * 0.5 + current_empathy * 0.5)
            
            simulation.append({
                "day": day,
                "trust_level": current_trust,
                "empathy_level": current_empathy,
                "polarization_score": polarization_score,
                "healing_progress": 1.0 - polarization_score
            })
        
        return simulation
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train restoration prediction models."""
        for epoch in range(epochs):
            for case in training_data:
                community_data = case["community_data"]
                indicators = case["polarization_indicators"]
                actual_outcomes = case.get("actual_outcomes", {})
                
                predicted_trajectory = self.analyze(community_data, indicators)
                
                # Update algorithms based on prediction accuracy
                self._update_restoration_algorithms(predicted_trajectory, actual_outcomes)
    
    def _update_restoration_algorithms(self, predicted: HealingTrajectory, 
                                     actual: Dict[str, Any]):
        """Update restoration algorithms based on prediction accuracy."""
        for protocol in predicted.restoration_protocols:
            actual_success = actual.get(f"{protocol.restoration_type.value}_success", 0.5)
            predicted_success = protocol.success_probability
            
            error = abs(actual_success - predicted_success)
            
            # Adjust success rates and durations
            if error > 0.2:
                adjustment = 0.95 if actual_success < predicted_success else 1.05
                self.restoration_algorithms[protocol.restoration_type]["success_rate"] *= adjustment
                self.restoration_algorithms[protocol.restoration_type]["success_rate"] = max(0.1, min(0.95, 
                    self.restoration_algorithms[protocol.restoration_type]["success_rate"]))
    
    def export(self) -> Dict:
        """Export healing trajectory analysis and configurations."""
        return {
            "healing_trajectories": self.healing_trajectories,
            "restoration_algorithms": {k.value: v for k, v in self.restoration_algorithms.items()},
            "convergence_patterns": {k.value: v for k, v in self.convergence_patterns.items()},
            "total_analyses": len(self.healing_trajectories)
        }
    
    def reset(self):
        """Reset analysis logs and restore default configurations."""
        self.healing_trajectories.clear()
        self.__init__()


class IdentityUnbindingFramework(PsychModel):
    """
    Framework for unbinding rigid, polarized identities and enabling identity flexibility.
    """
    
    def __init__(self):
        super().__init__()
        self.identity_dimensions = {
            "narrative_coherence": 0.0,
            "emotional_attachment": 0.0,
            "social_validation": 0.0,
            "cognitive_flexibility": 0.0,
            "intersectional_awareness": 0.0
        }
        self.unbinding_protocols = {
            "narrative_deconstruction": {"duration": 30, "intensity": 0.7},
            "emotional_detachment": {"duration": 45, "intensity": 0.8},
            "social_reframing": {"duration": 60, "intensity": 0.6},
            "cognitive_expansion": {"duration": 90, "intensity": 0.5},
            "identity_integration": {"duration": 120, "intensity": 0.9}
        }
        self.unbinding_sessions = []
    
    def analyze(self, identity_profile: Dict[str, float],
                rigidity_indicators: Dict[str, float]) -> Dict[str, Any]:
        """
        Analyze identity rigidity and determine unbinding interventions needed.
        """
        # Assess identity rigidity across dimensions
        rigidity_assessment = self._assess_identity_rigidity(identity_profile, rigidity_indicators)
        
        # Generate unbinding protocol recommendations
        recommended_protocols = self._recommend_unbinding_protocols(rigidity_assessment)
        
        # Calculate intervention timeline
        timeline = self._calculate_intervention_timeline(recommended_protocols)
        
        # Estimate unbinding success probability
        success_probability = self._estimate_unbinding_success(rigidity_assessment, identity_profile)
        
        analysis_result = {
            "rigidity_assessment": rigidity_assessment,
            "recommended_protocols": recommended_protocols,
            "intervention_timeline": timeline,
            "success_probability": success_probability,
            "flexibility_potential": 1.0 - np.mean(list(rigidity_assessment.values()))
        }
        
        self.unbinding_sessions.append({
            "identity_profile": identity_profile,
            "analysis": analysis_result,
            "timestamp": self._get_timestamp()
        })
        
        return analysis_result
    
    def _assess_identity_rigidity(self, identity_profile: Dict[str, float],
                                rigidity_indicators: Dict[str, float]) -> Dict[str, float]:
        """Assess rigidity across different identity dimensions."""
        
        rigidity_scores = {}
        
        # Narrative coherence rigidity
        narrative_investment = identity_profile.get("narrative_investment", 0.5)
        story_flexibility = rigidity_indicators.get("story_flexibility", 0.5)
        rigidity_scores["narrative_rigidity"] = narrative_investment * (1.0 - story_flexibility)
        
        # Emotional attachment rigidity
        emotional_intensity = identity_profile.get("emotional_intensity", 0.5)
        emotional_regulation = rigidity_indicators.get("emotional_regulation", 0.5)
        rigidity_scores["emotional_rigidity"] = emotional_intensity * (1.0 - emotional_regulation)
        
        # Social validation rigidity
        social_dependency = identity_profile.get("social_dependency", 0.5)
        independence_capacity = rigidity_indicators.get("independence_capacity", 0.5)
        rigidity_scores["social_rigidity"] = social_dependency * (1.0 - independence_capacity)
        
        # Cognitive rigidity
        belief_certainty = identity_profile.get("belief_certainty", 0.5)
        openness_to_change = rigidity_indicators.get("openness_to_change", 0.5)
        rigidity_scores["cognitive_rigidity"] = belief_certainty * (1.0 - openness_to_change)
        
        return rigidity_scores
    
    def _recommend_unbinding_protocols(self, rigidity_assessment: Dict[str, float]) -> List[str]:
        """Recommend specific unbinding protocols based on rigidity assessment."""
        
        recommendations = []
        
        # Threshold for protocol recommendation
        threshold = 0.6
        
        if rigidity_assessment.get("narrative_rigidity", 0) > threshold:
            recommendations.append("narrative_deconstruction")
        
        if rigidity_assessment.get("emotional_rigidity", 0) > threshold:
            recommendations.append("emotional_detachment")
        
        if rigidity_assessment.get("social_rigidity", 0) > threshold:
            recommendations.append("social_reframing")
        
        if rigidity_assessment.get("cognitive_rigidity", 0) > threshold:
            recommendations.append("cognitive_expansion")
        
        # Always recommend integration if multiple protocols needed
        if len(recommendations) > 1:
            recommendations.append("identity_integration")
        
        return recommendations
    
    def _calculate_intervention_timeline(self, protocols: List[str]) -> Dict[str, int]:
        """Calculate timeline for unbinding interventions."""
        
        timeline = {}
        cumulative_days = 0
        
        for protocol in protocols:
            if protocol in self.unbinding_protocols:
                duration = self.unbinding_protocols[protocol]["duration"]
                cumulative_days += duration
                timeline[protocol] = cumulative_days
        
        return timeline
    
    def _estimate_unbinding_success(self, rigidity_assessment: Dict[str, float],
                                  identity_profile: Dict[str, float]) -> float:
        """Estimate probability of successful identity unbinding."""
        
        # Base success rate
        base_success = 0.6
        
        # Average rigidity penalty
        avg_rigidity = np.mean(list(rigidity_assessment.values()))
        rigidity_penalty = avg_rigidity * 0.4
        
        # Flexibility enhancers
        openness = identity_profile.get("openness", 0.5)
        self_awareness = identity_profile.get("self_awareness", 0.5)
        flexibility_bonus = (openness + self_awareness) * 0.2
        
        success_probability = base_success - rigidity_penalty + flexibility_bonus
        return max(0.1, min(0.9, success_probability))
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train identity unbinding prediction model."""
        for epoch in range(epochs):
            for case in training_data:
                identity_profile = case["identity_profile"]
                rigidity_indicators = case["rigidity_indicators"]
                actual_success = case.get("actual_unbinding_success", 0.5)
                
                predicted = self.analyze(identity_profile, rigidity_indicators)
                predicted_success = predicted["success_probability"]
                
                # Update protocols based on accuracy
                error = abs(actual_success - predicted_success)
                if error > 0.2:
                    self._adjust_unbinding_protocols(error, actual_success < predicted_success)
    
    def _adjust_unbinding_protocols(self, error: float, was_overestimate: bool):
        """Adjust unbinding protocol parameters based on prediction errors."""
        adjustment = 0.95 if was_overestimate else 1.05
        
        for protocol in self.unbinding_protocols:
            if error > 0.3:
                self.unbinding_protocols[protocol]["intensity"] *= adjustment
                self.unbinding_protocols[protocol]["intensity"] = max(0.1, min(1.0,
                    self.unbinding_protocols[protocol]["intensity"]))
    
    def export(self) -> Dict:
        """Export unbinding framework analysis and configurations."""
        return {
            "unbinding_sessions": self.unbinding_sessions,
            "unbinding_protocols": self.unbinding_protocols,
            "identity_dimensions": self.identity_dimensions,
            "total_sessions": len(self.unbinding_sessions)
        }
    
    def reset(self):
        """Reset session logs and restore default configurations."""
        self.unbinding_sessions.clear()
        self.__init__()