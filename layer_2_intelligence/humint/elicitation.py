"""
Elicitation & Information Extraction
=====================================

Techniques for extracting information through conversation, persuasion,
and psychological manipulation without arousing suspicion.

Based on CIA/FBI elicitation tradecraft and social engineering.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class ElicitationTechnique(Enum):
    """Information extraction techniques"""
    FLATTERY = "flattery"
    FALSE_STATEMENTS = "false_statements"
    BRACKETING = "bracketing"
    ASSUMED_KNOWLEDGE = "assumed_knowledge"
    CONFIDENTIAL_BAIT = "confidential_bait"
    QUID_PRO_QUO = "quid_pro_quo"
    OBLIQUE_REFERENCE = "oblique_reference"
    PROVOCATIVE_STATEMENT = "provocative_statement"
    GOOD_LISTENER = "good_listener"
    SYMPATHY = "sympathy"


class ConversationPhase(Enum):
    """Phases of elicitation conversation"""
    RAPPORT_BUILDING = "rapport_building"
    TOPIC_INTRODUCTION = "topic_introduction"
    INFORMATION_GATHERING = "information_gathering"
    VERIFICATION = "verification"
    CLOSURE = "closure"


@dataclass
class Target:
    """Elicitation target"""
    target_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    position: str = ""
    organization: str = ""
    
    # Access
    access_to_information: List[str] = field(default_factory=list)
    security_clearance: str = ""
    
    # Psychology
    personality_profile: Dict[str, float] = field(default_factory=dict)
    vulnerabilities: List[str] = field(default_factory=list)
    interests: List[str] = field(default_factory=list)
    
    # Susceptibility
    susceptibility_score: float = 0.5  # 0.0-1.0
    effective_techniques: List[ElicitationTechnique] = field(default_factory=list)


@dataclass
class ElicitationPlan:
    """Plan for eliciting information"""
    plan_id: str = field(default_factory=lambda: str(uuid4()))
    target_id: str = ""
    
    # Objectives
    information_objectives: List[str] = field(default_factory=list)
    priority_questions: List[str] = field(default_factory=list)
    
    # Approach
    setting: str = ""  # Social event, business meeting, casual encounter
    pretext: str = ""
    cover_story: str = ""
    
    # Techniques
    primary_techniques: List[ElicitationTechnique] = field(default_factory=list)
    fallback_techniques: List[ElicitationTechnique] = field(default_factory=list)
    
    # Execution
    conversation_phases: List[ConversationPhase] = field(default_factory=list)
    talking_points: Dict[str, List[str]] = field(default_factory=dict)
    
    # Success criteria
    success_probability: float = 0.6


@dataclass
class ElicitationSession:
    """Record of elicitation attempt"""
    session_id: str = field(default_factory=lambda: str(uuid4()))
    plan_id: str = ""
    target_id: str = ""
    
    # Execution
    date: Optional[datetime] = None
    location: str = ""
    duration_minutes: int = 0
    
    # Techniques used
    techniques_employed: List[ElicitationTechnique] = field(default_factory=list)
    phases_completed: List[ConversationPhase] = field(default_factory=list)
    
    # Results
    information_obtained: List[str] = field(default_factory=list)
    objectives_met: List[str] = field(default_factory=list)
    target_suspicion_level: str = "none"  # none, low, moderate, high
    
    # Quality
    information_quality: float = 0.0  # 0.0-1.0
    verification_needed: List[str] = field(default_factory=list)
    
    # Success
    success_score: float = 0.0  # 0.0-1.0


class ElicitationSpecialist:
    """Information elicitation and extraction"""
    
    def __init__(self):
        self.targets: Dict[str, Target] = {}
        self.plans: Dict[str, ElicitationPlan] = {}
        self.sessions: List[ElicitationSession] = []
    
    def profile_target(
        self,
        name: str,
        position: str,
        organization: str,
        access_to_information: List[str]
    ) -> Target:
        """Profile elicitation target"""
        target = Target(
            name=name,
            position=position,
            organization=organization,
            access_to_information=access_to_information
        )
        
        self.targets[target.target_id] = target
        return target
    
    def assess_susceptibility(
        self,
        target_id: str,
        personality_traits: Dict[str, float],
        vulnerabilities: List[str]
    ) -> Dict[str, Any]:
        """Assess target's susceptibility to elicitation"""
        if target_id not in self.targets:
            return {"error": "Target not found"}
        
        target = self.targets[target_id]
        target.personality_profile = personality_traits
        target.vulnerabilities = vulnerabilities
        
        # Calculate susceptibility based on traits
        # High scores on: talkative, proud, trusting, need_for_approval
        # Low scores on: skeptical, cautious, security_conscious
        susceptibility_factors = {
            "talkative": 0.15,
            "proud": 0.15,
            "trusting": 0.15,
            "need_for_approval": 0.15,
            "naive": 0.15,
            "skeptical": -0.10,
            "cautious": -0.10,
            "security_conscious": -0.15
        }
        
        susceptibility = 0.5  # Baseline
        for trait, value in personality_traits.items():
            if trait in susceptibility_factors:
                susceptibility += susceptibility_factors[trait] * value
        
        # Vulnerabilities increase susceptibility
        susceptibility += len(vulnerabilities) * 0.05
        
        target.susceptibility_score = max(0.0, min(1.0, susceptibility))
        
        # Recommend effective techniques
        if personality_traits.get("proud", 0) > 0.7:
            target.effective_techniques.append(ElicitationTechnique.FLATTERY)
        if personality_traits.get("competitive", 0) > 0.7:
            target.effective_techniques.append(ElicitationTechnique.PROVOCATIVE_STATEMENT)
        if personality_traits.get("helpful", 0) > 0.7:
            target.effective_techniques.append(ElicitationTechnique.SYMPATHY)
        if personality_traits.get("knowledgeable", 0) > 0.7:
            target.effective_techniques.append(ElicitationTechnique.FALSE_STATEMENTS)
        
        return {
            "target_id": target_id,
            "name": target.name,
            "susceptibility_score": target.susceptibility_score,
            "effective_techniques": [t.value for t in target.effective_techniques],
            "assessment": self._susceptibility_assessment(target.susceptibility_score)
        }
    
    def _susceptibility_assessment(self, score: float) -> str:
        """Assess susceptibility level"""
        if score > 0.8:
            return "HIGHLY SUSCEPTIBLE - Easy target for elicitation"
        elif score > 0.6:
            return "MODERATELY SUSCEPTIBLE - Good candidate with right approach"
        elif score > 0.4:
            return "LOW SUSCEPTIBILITY - Requires skilled approach"
        else:
            return "RESISTANT - High security awareness, difficult target"
    
    def create_elicitation_plan(
        self,
        target_id: str,
        information_objectives: List[str],
        setting: str
    ) -> ElicitationPlan:
        """Create elicitation plan"""
        if target_id not in self.targets:
            return None
        
        target = self.targets[target_id]
        
        plan = ElicitationPlan(
            target_id=target_id,
            information_objectives=information_objectives,
            setting=setting
        )
        
        # Use target's effective techniques
        plan.primary_techniques = target.effective_techniques[:2] if target.effective_techniques else [
            ElicitationTechnique.GOOD_LISTENER,
            ElicitationTechnique.FLATTERY
        ]
        
        # Standard conversation phases
        plan.conversation_phases = [
            ConversationPhase.RAPPORT_BUILDING,
            ConversationPhase.TOPIC_INTRODUCTION,
            ConversationPhase.INFORMATION_GATHERING,
            ConversationPhase.VERIFICATION,
            ConversationPhase.CLOSURE
        ]
        
        # Calculate success probability
        plan.success_probability = min(0.9, target.susceptibility_score * 0.8 + 0.2)
        
        self.plans[plan.plan_id] = plan
        return plan
    
    def execute_elicitation(
        self,
        plan_id: str,
        location: str,
        duration_minutes: int
    ) -> ElicitationSession:
        """Execute elicitation and record results"""
        if plan_id not in self.plans:
            return None
        
        plan = self.plans[plan_id]
        
        session = ElicitationSession(
            plan_id=plan_id,
            target_id=plan.target_id,
            date=datetime.now(),
            location=location,
            duration_minutes=duration_minutes,
            techniques_employed=plan.primary_techniques,
            phases_completed=plan.conversation_phases
        )
        
        self.sessions.append(session)
        return session
    
    def record_information_obtained(
        self,
        session_id: str,
        information: List[str],
        objectives_met: List[str],
        target_suspicion: str = "none"
    ) -> Dict[str, Any]:
        """Record information obtained during elicitation"""
        session = next((s for s in self.sessions if s.session_id == session_id), None)
        if not session:
            return {"error": "Session not found"}
        
        session.information_obtained = information
        session.objectives_met = objectives_met
        session.target_suspicion_level = target_suspicion
        
        # Calculate information quality
        plan = self.plans[session.plan_id]
        total_objectives = len(plan.information_objectives)
        met_objectives = len(objectives_met)
        
        session.information_quality = met_objectives / total_objectives if total_objectives > 0 else 0.0
        
        # Calculate success score (quality - suspicion penalty)
        suspicion_penalties = {
            "none": 0.0,
            "low": 0.1,
            "moderate": 0.3,
            "high": 0.6
        }
        suspicion_penalty = suspicion_penalties.get(target_suspicion, 0.2)
        
        session.success_score = max(0.0, session.information_quality - suspicion_penalty)
        
        return {
            "session_id": session_id,
            "information_items": len(information),
            "objectives_met": met_objectives,
            "total_objectives": total_objectives,
            "quality_score": session.information_quality,
            "target_suspicion": target_suspicion,
            "success_score": session.success_score,
            "assessment": self._session_assessment(session.success_score, target_suspicion)
        }
    
    def _session_assessment(self, success_score: float, suspicion: str) -> str:
        """Assess elicitation session outcome"""
        if success_score > 0.7 and suspicion == "none":
            return "EXCELLENT - High quality information, no suspicion raised"
        elif success_score > 0.5 and suspicion in ["none", "low"]:
            return "GOOD - Useful information obtained, minimal risk"
        elif success_score > 0.3:
            return "MODERATE - Some information, monitor for suspicion"
        elif suspicion in ["moderate", "high"]:
            return "COMPROMISED - High suspicion, avoid future contact"
        else:
            return "POOR - Limited information, reassess approach"
    
    def analyze_technique_effectiveness(self) -> Dict[str, Any]:
        """Analyze which elicitation techniques are most effective"""
        # Track success by technique
        technique_stats: Dict[ElicitationTechnique, List[float]] = {}
        
        for session in self.sessions:
            for technique in session.techniques_employed:
                if technique not in technique_stats:
                    technique_stats[technique] = []
                technique_stats[technique].append(session.success_score)
        
        # Calculate average effectiveness
        technique_effectiveness = {
            technique.value: sum(scores) / len(scores) if scores else 0.0
            for technique, scores in technique_stats.items()
        }
        
        # Sort by effectiveness
        sorted_techniques = sorted(
            technique_effectiveness.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            "total_sessions": len(self.sessions),
            "techniques_analyzed": len(technique_effectiveness),
            "most_effective": sorted_techniques[:3],
            "least_effective": sorted_techniques[-3:] if len(sorted_techniques) >= 3 else [],
            "recommendations": self._generate_technique_recommendations(sorted_techniques)
        }
    
    def _generate_technique_recommendations(
        self,
        sorted_techniques: List[tuple]
    ) -> List[str]:
        """Generate recommendations based on technique effectiveness"""
        recommendations = []
        
        if not sorted_techniques:
            return ["Insufficient data for recommendations"]
        
        # Most effective
        if sorted_techniques[0][1] > 0.7:
            recommendations.append(
                f"Continue using {sorted_techniques[0][0]} - highly effective"
            )
        
        # Least effective
        if sorted_techniques and sorted_techniques[-1][1] < 0.3:
            recommendations.append(
                f"Avoid {sorted_techniques[-1][0]} - low effectiveness"
            )
        
        return recommendations
    
    def generate_elicitation_report(self) -> Dict[str, Any]:
        """Generate comprehensive elicitation operations report"""
        # Target analysis
        high_susceptibility_targets = [
            t for t in self.targets.values()
            if t.susceptibility_score > 0.7
        ]
        
        # Session statistics
        successful_sessions = [
            s for s in self.sessions
            if s.success_score > 0.6
        ]
        
        compromised_sessions = [
            s for s in self.sessions
            if s.target_suspicion_level in ["moderate", "high"]
        ]
        
        # Average metrics
        avg_success = sum(s.success_score for s in self.sessions) / len(self.sessions) if self.sessions else 0.0
        avg_quality = sum(s.information_quality for s in self.sessions) / len(self.sessions) if self.sessions else 0.0
        
        return {
            "total_targets": len(self.targets),
            "high_susceptibility_targets": len(high_susceptibility_targets),
            "total_sessions": len(self.sessions),
            "successful_sessions": len(successful_sessions),
            "compromised_sessions": len(compromised_sessions),
            "average_success_score": avg_success,
            "average_information_quality": avg_quality,
            "technique_analysis": self.analyze_technique_effectiveness(),
            "top_targets": [
                {
                    "name": t.name,
                    "organization": t.organization,
                    "susceptibility": t.susceptibility_score,
                    "effective_techniques": [tech.value for tech in t.effective_techniques]
                }
                for t in high_susceptibility_targets[:5]
            ]
        }
