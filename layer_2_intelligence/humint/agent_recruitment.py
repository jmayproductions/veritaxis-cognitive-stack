"""
Agent Recruitment & MICE Framework
===================================

Human intelligence (HUMINT) agent recruitment using MICE methodology:
- Money: Financial motivation
- Ideology: Political/ideological beliefs
- Compromise: Blackmail/coercion
- Ego: Recognition/validation

Based on CIA/FBI recruitment tradecraft and psychological profiling.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from uuid import uuid4


class MotivationType(Enum):
    """MICE motivation types"""
    MONEY = "money"  # Financial gain
    IDEOLOGY = "ideology"  # Political/religious beliefs
    COMPROMISE = "compromise"  # Coercion/blackmail
    EGO = "ego"  # Recognition/validation
    EXCITEMENT = "excitement"  # Thrill-seeking (MICE+E)
    REVENGE = "revenge"  # Grievance against organization


class RecruitmentPhase(Enum):
    """Recruitment lifecycle phases"""
    SPOTTING = "spotting"  # Identifying potential targets
    ASSESSING = "assessing"  # Evaluating suitability
    DEVELOPING = "developing"  # Building relationship
    RECRUITING = "recruiting"  # Making the pitch
    HANDLING = "handling"  # Post-recruitment management
    TERMINATED = "terminated"  # Relationship ended


class RecruitmentVector(Enum):
    """Approach vectors for recruitment"""
    DIRECT_APPROACH = "direct_approach"  # Overt recruitment pitch
    DEVELOPMENTAL = "developmental"  # Gradual cultivation
    FALSE_FLAG = "false_flag"  # Pretending to be different service
    CO_OPTATION = "co_optation"  # Using existing relationship
    PROVOCATION = "provocation"  # Creating crisis to exploit
    WALK_IN = "walk_in"  # Target initiates contact


class AccessLevel(Enum):
    """Target's access to information"""
    CRITICAL = "critical"  # Top-level access
    HIGH = "high"  # Significant access
    MODERATE = "moderate"  # Useful access
    LIMITED = "limited"  # Minor access
    NONE = "none"  # No current access


class RecruitmentRisk(Enum):
    """Risk level of recruitment attempt"""
    LOW = "low"  # Low probability of detection
    MODERATE = "moderate"  # Some detection risk
    HIGH = "high"  # Significant detection risk
    CRITICAL = "critical"  # Very high risk of compromise


@dataclass
class MICE_Profile:
    """MICE motivation profile for target"""
    profile_id: str = field(default_factory=lambda: str(uuid4()))
    target_id: str = ""
    
    # MICE scores (0.0-1.0)
    money_score: float = 0.0  # Financial motivation
    ideology_score: float = 0.0  # Ideological alignment
    compromise_score: float = 0.0  # Vulnerability to coercion
    ego_score: float = 0.0  # Ego/recognition needs
    
    # Additional factors
    excitement_score: float = 0.0  # Thrill-seeking
    revenge_score: float = 0.0  # Grievance/revenge
    
    # Primary motivation
    primary_motivation: MotivationType = MotivationType.MONEY
    secondary_motivation: Optional[MotivationType] = None
    
    # Supporting evidence
    financial_indicators: List[str] = field(default_factory=list)
    ideological_indicators: List[str] = field(default_factory=list)
    compromise_indicators: List[str] = field(default_factory=list)
    ego_indicators: List[str] = field(default_factory=list)
    
    # Assessment
    assessed_date: datetime = field(default_factory=datetime.now)
    assessed_by: str = ""
    confidence_level: float = 0.0  # 0.0-1.0
    
    def calculate_primary_motivation(self) -> MotivationType:
        """Determine primary MICE motivation"""
        scores = {
            MotivationType.MONEY: self.money_score,
            MotivationType.IDEOLOGY: self.ideology_score,
            MotivationType.COMPROMISE: self.compromise_score,
            MotivationType.EGO: self.ego_score,
            MotivationType.EXCITEMENT: self.excitement_score,
            MotivationType.REVENGE: self.revenge_score
        }
        
        # Get top 2 motivations
        sorted_motivations = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        self.primary_motivation = sorted_motivations[0][0]
        if len(sorted_motivations) > 1 and sorted_motivations[1][1] > 0.3:
            self.secondary_motivation = sorted_motivations[1][0]
        
        return self.primary_motivation


@dataclass
class TargetAssessment:
    """Comprehensive target assessment"""
    assessment_id: str = field(default_factory=lambda: str(uuid4()))
    target_id: str = ""
    target_name: str = ""
    
    # Demographic
    age: Optional[int] = None
    occupation: str = ""
    employer: str = ""
    position: str = ""
    security_clearance: str = ""
    
    # Access
    access_level: AccessLevel = AccessLevel.NONE
    information_access: List[str] = field(default_factory=list)
    network_access: List[str] = field(default_factory=list)
    physical_access: List[str] = field(default_factory=list)
    
    # Vulnerabilities
    financial_vulnerability: float = 0.0  # Debt, gambling, lifestyle
    personal_vulnerability: float = 0.0  # Affairs, addiction, secrets
    professional_vulnerability: float = 0.0  # Job dissatisfaction, passed over
    ideological_vulnerability: float = 0.0  # Disillusionment, radicalization
    
    # Psychology
    personality_traits: List[str] = field(default_factory=list)
    psychological_weaknesses: List[str] = field(default_factory=list)
    ego_needs: List[str] = field(default_factory=list)
    risk_tolerance: float = 0.5  # 0.0 (risk-averse) to 1.0 (risk-seeking)
    
    # Operational factors
    surveillance_detection_ability: float = 0.5  # 0.0-1.0
    compartmentalization_capability: float = 0.5  # Can keep secrets
    stress_tolerance: float = 0.5  # Handle pressure
    
    # Risk assessment
    recruitment_risk: RecruitmentRisk = RecruitmentRisk.MODERATE
    counterintelligence_risk: float = 0.5  # Risk of being CI plant
    
    # MICE profile
    mice_profile: Optional[MICE_Profile] = None
    
    # Overall suitability
    suitability_score: float = 0.0  # 0.0-1.0
    recruitment_recommendation: bool = False
    
    def calculate_suitability_score(self) -> float:
        """Calculate overall recruitment suitability"""
        # Access value (40%)
        access_scores = {
            AccessLevel.CRITICAL: 1.0,
            AccessLevel.HIGH: 0.8,
            AccessLevel.MODERATE: 0.5,
            AccessLevel.LIMITED: 0.2,
            AccessLevel.NONE: 0.0
        }
        access_value = access_scores.get(self.access_level, 0.0) * 0.4
        
        # Vulnerability (30%)
        avg_vulnerability = (
            self.financial_vulnerability +
            self.personal_vulnerability +
            self.professional_vulnerability +
            self.ideological_vulnerability
        ) / 4 * 0.3
        
        # Operational capability (20%)
        operational_capability = (
            self.compartmentalization_capability +
            self.stress_tolerance +
            (1.0 - self.surveillance_detection_ability)  # Lower detection = better
        ) / 3 * 0.2
        
        # Risk adjustment (10% penalty for high risk)
        risk_scores = {
            RecruitmentRisk.LOW: 1.0,
            RecruitmentRisk.MODERATE: 0.8,
            RecruitmentRisk.HIGH: 0.5,
            RecruitmentRisk.CRITICAL: 0.2
        }
        risk_adjustment = risk_scores.get(self.recruitment_risk, 0.5) * 0.1
        
        self.suitability_score = min(1.0, access_value + avg_vulnerability + operational_capability + risk_adjustment)
        self.recruitment_recommendation = self.suitability_score > 0.6
        
        return self.suitability_score


@dataclass
class ApproachPlan:
    """Recruitment approach plan"""
    plan_id: str = field(default_factory=lambda: str(uuid4()))
    target_id: str = ""
    
    # Approach strategy
    recruitment_vector: RecruitmentVector = RecruitmentVector.DEVELOPMENTAL
    approach_timeline: str = ""  # "immediate", "3-6 months", "6-12 months"
    
    # Relationship building
    cultivation_activities: List[str] = field(default_factory=list)
    rapport_building_steps: List[str] = field(default_factory=list)
    trust_building_milestones: List[str] = field(default_factory=list)
    
    # The pitch
    pitch_timing: str = ""  # When to make recruitment pitch
    pitch_location: str = ""  # Where to approach
    pitch_approach: str = ""  # How to frame the pitch
    primary_appeal: MotivationType = MotivationType.MONEY
    
    # Compensation/inducement
    financial_offer: Optional[float] = None
    ideological_framing: str = ""
    ego_appeal: str = ""
    leverage_points: List[str] = field(default_factory=list)  # For compromise
    
    # Fallback strategies
    rejection_response: str = ""
    compromise_detection_response: str = ""
    alternative_vectors: List[RecruitmentVector] = field(default_factory=list)
    
    # Operational security
    cover_story: str = ""
    meeting_protocols: List[str] = field(default_factory=list)
    communication_plan: str = ""
    
    # Risk mitigation
    risk_mitigation_steps: List[str] = field(default_factory=list)
    abort_criteria: List[str] = field(default_factory=list)
    
    approved: bool = False
    approved_by: str = ""
    approval_date: Optional[datetime] = None


class AgentRecruitmentManager:
    """Manage agent recruitment operations"""
    
    def __init__(self, case_officer: str):
        self.case_officer = case_officer
        self.targets: Dict[str, TargetAssessment] = {}
        self.mice_profiles: Dict[str, MICE_Profile] = {}
        self.approach_plans: Dict[str, ApproachPlan] = {}
        self.recruitment_attempts: List[Dict[str, Any]] = []
    
    def assess_target(
        self,
        target_name: str,
        occupation: str,
        employer: str,
        access_level: AccessLevel
    ) -> TargetAssessment:
        """Create initial target assessment"""
        assessment = TargetAssessment(
            target_name=target_name,
            occupation=occupation,
            employer=employer,
            access_level=access_level
        )
        
        self.targets[assessment.target_id] = assessment
        return assessment
    
    def build_mice_profile(
        self,
        target_id: str,
        financial_indicators: List[str],
        ideological_indicators: List[str],
        compromise_indicators: List[str],
        ego_indicators: List[str]
    ) -> MICE_Profile:
        """Build MICE motivation profile"""
        profile = MICE_Profile(
            target_id=target_id,
            assessed_by=self.case_officer
        )
        
        # Assign indicators
        profile.financial_indicators = financial_indicators
        profile.ideological_indicators = ideological_indicators
        profile.compromise_indicators = compromise_indicators
        profile.ego_indicators = ego_indicators
        
        # Calculate scores based on indicator count and strength
        profile.money_score = min(1.0, len(financial_indicators) * 0.2)
        profile.ideology_score = min(1.0, len(ideological_indicators) * 0.2)
        profile.compromise_score = min(1.0, len(compromise_indicators) * 0.2)
        profile.ego_score = min(1.0, len(ego_indicators) * 0.2)
        
        # Determine primary motivation
        profile.calculate_primary_motivation()
        
        # Calculate confidence based on total indicators
        total_indicators = len(financial_indicators + ideological_indicators + 
                               compromise_indicators + ego_indicators)
        profile.confidence_level = min(1.0, total_indicators * 0.15)
        
        self.mice_profiles[target_id] = profile
        
        # Update target assessment with MICE profile
        if target_id in self.targets:
            self.targets[target_id].mice_profile = profile
            self.targets[target_id].calculate_suitability_score()
        
        return profile
    
    def create_approach_plan(
        self,
        target_id: str,
        recruitment_vector: RecruitmentVector,
        timeline: str
    ) -> ApproachPlan:
        """Create recruitment approach plan"""
        if target_id not in self.targets:
            raise ValueError(f"Target {target_id} not found")
        
        target = self.targets[target_id]
        mice_profile = self.mice_profiles.get(target_id)
        
        plan = ApproachPlan(
            target_id=target_id,
            recruitment_vector=recruitment_vector,
            approach_timeline=timeline
        )
        
        # Set primary appeal based on MICE profile
        if mice_profile:
            plan.primary_appeal = mice_profile.primary_motivation
            
            # Customize approach based on motivation
            if mice_profile.primary_motivation == MotivationType.MONEY:
                plan.financial_offer = 50000.0  # Starting offer
                plan.pitch_approach = "Emphasize financial compensation and security"
            elif mice_profile.primary_motivation == MotivationType.IDEOLOGY:
                plan.ideological_framing = "Frame cooperation as serving higher cause"
                plan.pitch_approach = "Appeal to ideological beliefs and values"
            elif mice_profile.primary_motivation == MotivationType.EGO:
                plan.ego_appeal = "Emphasize importance and unique contribution"
                plan.pitch_approach = "Validate expertise and insider status"
            elif mice_profile.primary_motivation == MotivationType.COMPROMISE:
                plan.leverage_points = mice_profile.compromise_indicators
                plan.pitch_approach = "Present cooperation as solution to problem"
        
        # Default cultivation activities
        plan.cultivation_activities = [
            "Establish initial contact through professional/social channels",
            "Build rapport through shared interests",
            "Gradually increase interaction frequency",
            "Demonstrate trustworthiness and discretion"
        ]
        
        # Operational security
        plan.cover_story = "Professional contact/business relationship"
        plan.meeting_protocols = [
            "Initial meetings in public, professional settings",
            "Use secure communication channels",
            "Maintain cover throughout cultivation"
        ]
        
        # Risk mitigation
        plan.abort_criteria = [
            "Target shows signs of reporting approach",
            "Counterintelligence interest detected",
            "Target access/position changes significantly",
            "Unacceptable operational security risk"
        ]
        
        self.approach_plans[plan.plan_id] = plan
        return plan
    
    def record_recruitment_attempt(
        self,
        target_id: str,
        plan_id: str,
        successful: bool,
        notes: str
    ) -> Dict[str, Any]:
        """Record outcome of recruitment attempt"""
        attempt = {
            "target_id": target_id,
            "plan_id": plan_id,
            "case_officer": self.case_officer,
            "date": datetime.now().isoformat(),
            "successful": successful,
            "notes": notes
        }
        
        self.recruitment_attempts.append(attempt)
        
        # Update target status
        if target_id in self.targets:
            if successful:
                self.targets[target_id].suitability_score = 1.0
            else:
                self.targets[target_id].recruitment_recommendation = False
        
        return attempt
    
    def get_recruitment_pipeline(self) -> Dict[str, List[TargetAssessment]]:
        """Get targets organized by recruitment phase"""
        pipeline = {
            "spotting": [],
            "assessing": [],
            "developing": [],
            "ready_for_pitch": [],
            "recruited": []
        }
        
        for target in self.targets.values():
            if not target.mice_profile:
                pipeline["spotting"].append(target)
            elif target.suitability_score == 0.0:
                pipeline["assessing"].append(target)
            elif target.suitability_score < 0.6:
                pipeline["developing"].append(target)
            elif target.suitability_score >= 0.6 and target.recruitment_recommendation:
                pipeline["ready_for_pitch"].append(target)
        
        return pipeline
    
    def generate_recruitment_report(self, target_id: str) -> Dict[str, Any]:
        """Generate comprehensive recruitment assessment report"""
        if target_id not in self.targets:
            return {"error": "Target not found"}
        
        target = self.targets[target_id]
        mice_profile = self.mice_profiles.get(target_id)
        plans = [p for p in self.approach_plans.values() if p.target_id == target_id]
        
        return {
            "target_assessment": {
                "name": target.target_name,
                "employer": target.employer,
                "position": target.position,
                "access_level": target.access_level.value,
                "suitability_score": target.suitability_score,
                "recommendation": target.recruitment_recommendation
            },
            "mice_analysis": {
                "primary_motivation": mice_profile.primary_motivation.value if mice_profile else None,
                "secondary_motivation": mice_profile.secondary_motivation.value if mice_profile and mice_profile.secondary_motivation else None,
                "money_score": mice_profile.money_score if mice_profile else 0.0,
                "ideology_score": mice_profile.ideology_score if mice_profile else 0.0,
                "compromise_score": mice_profile.compromise_score if mice_profile else 0.0,
                "ego_score": mice_profile.ego_score if mice_profile else 0.0
            },
            "vulnerabilities": {
                "financial": target.financial_vulnerability,
                "personal": target.personal_vulnerability,
                "professional": target.professional_vulnerability,
                "ideological": target.ideological_vulnerability
            },
            "operational_assessment": {
                "compartmentalization": target.compartmentalization_capability,
                "stress_tolerance": target.stress_tolerance,
                "counterintelligence_risk": target.counterintelligence_risk,
                "recruitment_risk": target.recruitment_risk.value
            },
            "approach_plans": len(plans),
            "attempts": len([a for a in self.recruitment_attempts if a["target_id"] == target_id])
        }
