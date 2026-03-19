"""
HUMINT and Social Engineering Module.

Based on CIA tradecraft from "Confessions of a CIA Spy" and
intelligence community methodology.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class TargetVulnerability(Enum):
    """MICE framework vulnerabilities."""
    MONEY = "money"
    IDEOLOGY = "ideology"
    COERCION = "coercion"
    EGO = "ego"
    REVENGE = "revenge"
    ROMANCE = "romance"
    EXCITEMENT = "excitement"


class OperationalPhase(Enum):
    """Phases of an intelligence operation."""
    SPOTTING = "spotting"
    ASSESSMENT = "assessment"
    DEVELOPMENT = "development"
    RECRUITMENT = "recruitment"
    HANDLING = "handling"
    TERMINATION = "termination"


class RiskLevel(Enum):
    """Operational risk levels."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class TargetProfile:
    """Profile of a potential asset/target."""
    identifier: str
    role: str
    organization: str
    access_level: str
    vulnerabilities: List[TargetVulnerability] = field(default_factory=list)
    vulnerability_scores: Dict[str, float] = field(default_factory=dict)
    digital_footprint: float = 0.0  # 0-1 exposure level
    emotional_state: Dict[str, float] = field(default_factory=dict)
    risk_score: float = 0.0
    notes: List[str] = field(default_factory=list)


@dataclass
class OperationalPlan:
    """Plan for an intelligence operation."""
    target: TargetProfile
    phase: OperationalPhase
    approach_vector: str
    cover_story: str
    objectives: List[str]
    risk_assessment: RiskLevel
    contingencies: List[str]
    timeline: Dict[str, str] = field(default_factory=dict)


# =============================================================================
# VULNERABILITY ASSESSMENT
# =============================================================================

class MICEAnalyzer:
    """
    MICE Vulnerability Analysis Framework.
    
    Assesses targets for Money, Ideology, Coercion, and Ego vulnerabilities.
    Extended with RASCLS: Revenge, Romance, Excitement.
    """
    
    def __init__(self):
        self.weight_factors = {
            TargetVulnerability.MONEY: 1.0,
            TargetVulnerability.IDEOLOGY: 0.9,
            TargetVulnerability.COERCION: 0.8,
            TargetVulnerability.EGO: 0.95,
            TargetVulnerability.REVENGE: 0.85,
            TargetVulnerability.ROMANCE: 0.7,
            TargetVulnerability.EXCITEMENT: 0.6,
        }
    
    def assess_vulnerability(
        self,
        indicators: Dict[str, Any]
    ) -> Dict[TargetVulnerability, float]:
        """
        Assess target vulnerabilities from indicators.
        
        Args:
            indicators: Dict of observed behaviors/situations
        """
        scores = {}
        
        # Money indicators
        money_score = 0.0
        if indicators.get("financial_stress", False):
            money_score += 0.3
        if indicators.get("expensive_lifestyle", False):
            money_score += 0.2
        if indicators.get("debt_mentioned", False):
            money_score += 0.3
        if indicators.get("money_complaints", False):
            money_score += 0.2
        scores[TargetVulnerability.MONEY] = min(1.0, money_score)
        
        # Ideology indicators
        ideology_score = 0.0
        if indicators.get("strong_political_views", False):
            ideology_score += 0.3
        if indicators.get("disillusionment", False):
            ideology_score += 0.3
        if indicators.get("moral_flexibility", False):
            ideology_score += 0.2
        if indicators.get("ideological_alignment", False):
            ideology_score += 0.2
        scores[TargetVulnerability.IDEOLOGY] = min(1.0, ideology_score)
        
        # Coercion indicators
        coercion_score = 0.0
        if indicators.get("compromising_information", False):
            coercion_score += 0.4
        if indicators.get("family_vulnerability", False):
            coercion_score += 0.3
        if indicators.get("legal_issues", False):
            coercion_score += 0.3
        scores[TargetVulnerability.COERCION] = min(1.0, coercion_score)
        
        # Ego indicators
        ego_score = 0.0
        if indicators.get("underappreciated", False):
            ego_score += 0.3
        if indicators.get("status_seeking", False):
            ego_score += 0.2
        if indicators.get("expertise_pride", False):
            ego_score += 0.2
        if indicators.get("recognition_seeking", False):
            ego_score += 0.3
        scores[TargetVulnerability.EGO] = min(1.0, ego_score)
        
        # Revenge indicators
        revenge_score = 0.0
        if indicators.get("grudges_expressed", False):
            revenge_score += 0.3
        if indicators.get("unfair_treatment_perception", False):
            revenge_score += 0.3
        if indicators.get("passed_over_promotion", False):
            revenge_score += 0.4
        scores[TargetVulnerability.REVENGE] = min(1.0, revenge_score)
        
        # Romance indicators
        romance_score = 0.0
        if indicators.get("lonely", False):
            romance_score += 0.3
        if indicators.get("relationship_problems", False):
            romance_score += 0.3
        if indicators.get("susceptible_to_flattery", False):
            romance_score += 0.4
        scores[TargetVulnerability.ROMANCE] = min(1.0, romance_score)
        
        # Excitement indicators
        excitement_score = 0.0
        if indicators.get("bored_with_routine", False):
            excitement_score += 0.3
        if indicators.get("risk_seeking_behavior", False):
            excitement_score += 0.4
        if indicators.get("adventure_seeking", False):
            excitement_score += 0.3
        scores[TargetVulnerability.EXCITEMENT] = min(1.0, excitement_score)
        
        return scores
    
    def recommend_approach(
        self,
        vulnerability_scores: Dict[TargetVulnerability, float]
    ) -> List[Tuple[TargetVulnerability, str]]:
        """Recommend approach vectors based on vulnerabilities."""
        recommendations = []
        
        # Sort by score
        sorted_vulns = sorted(
            vulnerability_scores.items(),
            key=lambda x: x[1] * self.weight_factors.get(x[0], 0.5),
            reverse=True
        )
        
        approaches = {
            TargetVulnerability.MONEY: "Offer financial incentives or solutions to financial problems",
            TargetVulnerability.IDEOLOGY: "Appeal to shared beliefs or offer platform for their ideology",
            TargetVulnerability.COERCION: "Last resort - use only if other approaches fail",
            TargetVulnerability.EGO: "Provide recognition, importance, exclusive access",
            TargetVulnerability.REVENGE: "Offer means to address perceived wrongs",
            TargetVulnerability.ROMANCE: "Build personal relationship and emotional connection",
            TargetVulnerability.EXCITEMENT: "Offer adventure, secrecy, sense of importance",
        }
        
        for vuln, score in sorted_vulns[:3]:  # Top 3
            if score > 0.3:
                recommendations.append((vuln, approaches.get(vuln, "Standard approach")))
        
        return recommendations
    
    def calculate_overall_risk(
        self,
        vulnerability_scores: Dict[TargetVulnerability, float]
    ) -> float:
        """Calculate overall recruitment potential."""
        if not vulnerability_scores:
            return 0.0
        
        weighted_sum = sum(
            score * self.weight_factors.get(vuln, 0.5)
            for vuln, score in vulnerability_scores.items()
        )
        
        max_possible = sum(self.weight_factors.values())
        return weighted_sum / max_possible


# =============================================================================
# SOCIAL ENGINEERING OPERATIONS
# =============================================================================

class SocialEngineeringPipeline:
    """
    Social Engineering Operation Pipeline.
    
    Implements the full lifecycle of a social engineering operation
    from reconnaissance to extraction.
    """
    
    def __init__(self):
        self.operations: Dict[str, OperationalPlan] = {}
        self.mice_analyzer = MICEAnalyzer()
    
    def create_target_profile(
        self,
        identifier: str,
        osint_data: Dict[str, Any]
    ) -> TargetProfile:
        """
        Create target profile from OSINT data.
        
        Args:
            identifier: Unique identifier for target
            osint_data: Open source intelligence gathered
        """
        # Extract key information
        profile = TargetProfile(
            identifier=identifier,
            role=osint_data.get("job_title", "Unknown"),
            organization=osint_data.get("organization", "Unknown"),
            access_level=osint_data.get("access_level", "standard"),
            digital_footprint=self._calculate_digital_footprint(osint_data)
        )
        
        # Assess vulnerabilities
        indicators = osint_data.get("behavioral_indicators", {})
        profile.vulnerability_scores = {
            v.value: s 
            for v, s in self.mice_analyzer.assess_vulnerability(indicators).items()
        }
        profile.vulnerabilities = [
            v for v, s in self.mice_analyzer.assess_vulnerability(indicators).items()
            if s > 0.4
        ]
        
        # Calculate overall risk score
        vuln_dict = {
            TargetVulnerability(k): v 
            for k, v in profile.vulnerability_scores.items()
        }
        profile.risk_score = self.mice_analyzer.calculate_overall_risk(vuln_dict)
        
        return profile
    
    def _calculate_digital_footprint(self, osint_data: Dict[str, Any]) -> float:
        """Calculate digital exposure level."""
        score = 0.0
        
        if osint_data.get("social_media_profiles", []):
            score += 0.2 * len(osint_data["social_media_profiles"])
        if osint_data.get("personal_blog", False):
            score += 0.15
        if osint_data.get("public_records", False):
            score += 0.1
        if osint_data.get("leaked_data", False):
            score += 0.3
        if osint_data.get("photos_geotagged", False):
            score += 0.2
        
        return min(1.0, score)
    
    def plan_operation(
        self,
        target: TargetProfile,
        objectives: List[str]
    ) -> OperationalPlan:
        """Plan a social engineering operation."""
        # Determine approach vector
        vuln_dict = {
            TargetVulnerability(k): v 
            for k, v in target.vulnerability_scores.items()
        }
        approaches = self.mice_analyzer.recommend_approach(vuln_dict)
        
        primary_approach = approaches[0] if approaches else (
            TargetVulnerability.EGO, "Standard ego-based approach"
        )
        
        # Assess risk
        risk = self._assess_operational_risk(target)
        
        # Generate cover story
        cover_story = self._generate_cover_story(target, primary_approach[0])
        
        plan = OperationalPlan(
            target=target,
            phase=OperationalPhase.SPOTTING,
            approach_vector=primary_approach[1],
            cover_story=cover_story,
            objectives=objectives,
            risk_assessment=risk,
            contingencies=[
                "If approach fails, disengage gracefully",
                "Maintain plausible deniability",
                "Have extraction plan ready"
            ]
        )
        
        self.operations[target.identifier] = plan
        return plan
    
    def _assess_operational_risk(self, target: TargetProfile) -> RiskLevel:
        """Assess risk level of operation."""
        risk_score = 0.0
        
        # High access = high risk
        if target.access_level in ["high", "critical", "executive"]:
            risk_score += 0.3
        
        # Low digital footprint = harder to approach
        if target.digital_footprint < 0.3:
            risk_score += 0.2
        
        # Coercion vulnerability = high blowback risk
        if target.vulnerability_scores.get("coercion", 0) > 0.5:
            risk_score += 0.3
        
        # Low overall vulnerability = low success chance
        if target.risk_score < 0.3:
            risk_score += 0.2
        
        if risk_score < 0.2:
            return RiskLevel.MINIMAL
        elif risk_score < 0.4:
            return RiskLevel.LOW
        elif risk_score < 0.6:
            return RiskLevel.MODERATE
        elif risk_score < 0.8:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _generate_cover_story(
        self,
        target: TargetProfile,
        approach: TargetVulnerability
    ) -> str:
        """Generate appropriate cover story."""
        covers = {
            TargetVulnerability.MONEY: "Investment advisor / Business opportunity",
            TargetVulnerability.IDEOLOGY: "Think tank researcher / Journalist",
            TargetVulnerability.EGO: "Author writing book / Conference organizer",
            TargetVulnerability.REVENGE: "HR consultant / Whistleblower advocate",
            TargetVulnerability.ROMANCE: "Professional in same field / Conference attendee",
            TargetVulnerability.EXCITEMENT: "Adventurer / Documentary filmmaker",
            TargetVulnerability.COERCION: "No cover - direct approach",
        }
        return covers.get(approach, "Business professional")
    
    def advance_phase(self, target_id: str) -> Optional[OperationalPhase]:
        """Advance operation to next phase."""
        if target_id not in self.operations:
            return None
        
        plan = self.operations[target_id]
        phase_order = list(OperationalPhase)
        current_idx = phase_order.index(plan.phase)
        
        if current_idx < len(phase_order) - 1:
            plan.phase = phase_order[current_idx + 1]
        
        return plan.phase


# =============================================================================
# OSINT EXPLOITATION
# =============================================================================

class OSINTCollector:
    """
    Open Source Intelligence Collection Framework.
    
    Systematically gathers publicly available information.
    """
    
    def __init__(self):
        self.collection_log: List[Dict[str, Any]] = []
    
    def collect_digital_presence(
        self,
        target_name: str,
        known_handles: List[str] = None
    ) -> Dict[str, Any]:
        """
        Collect digital presence information.
        
        Note: This is a framework - actual collection requires
        integration with OSINT tools.
        """
        collection = {
            "target": target_name,
            "handles": known_handles or [],
            "platforms_to_check": [
                "LinkedIn", "Twitter/X", "Facebook", "Instagram",
                "GitHub", "Reddit", "Quora", "Personal blogs"
            ],
            "data_points_to_gather": [
                "Employment history",
                "Education",
                "Location history",
                "Connections/network",
                "Posted content themes",
                "Engagement patterns",
                "Technical interests",
                "Personal beliefs expressed"
            ],
            "metadata_sources": [
                "EXIF data in photos",
                "Posting times (timezone)",
                "Device information",
                "Cross-platform correlations"
            ]
        }
        
        self.collection_log.append({
            "timestamp": datetime.now().isoformat(),
            "target": target_name,
            "type": "digital_presence"
        })
        
        return collection
    
    def analyze_patterns(
        self,
        collected_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze patterns in collected data."""
        analysis = {
            "behavioral_patterns": [],
            "schedule_indicators": [],
            "vulnerability_indicators": [],
            "network_analysis": [],
            "recommended_approach_times": []
        }
        
        # Framework for pattern analysis
        analysis["analysis_framework"] = {
            "posting_frequency": "Analyze when target is most active",
            "content_sentiment": "Track emotional patterns over time",
            "network_strength": "Identify key relationships",
            "opinion_evolution": "Track belief changes",
            "life_events": "Identify potential vulnerabilities"
        }
        
        return analysis


# =============================================================================
# COUNTER-INTELLIGENCE
# =============================================================================

class CounterSocialEngineering:
    """
    Counter-Social Engineering Detection and Prevention.
    
    Helps identify when you're being targeted.
    """
    
    def __init__(self):
        self.red_flags = [
            "Unsolicited contact with specific interest in your work",
            "Quick escalation of friendship/relationship",
            "Requests for non-public information",
            "Offers that seem too good to be true",
            "Excessive flattery or ego stroking",
            "Unusual interest in organizational details",
            "Attempts to create obligation through gifts",
            "Persistent contact despite deflection",
            "Questions about security procedures",
            "Attempts to meet outside normal channels"
        ]
    
    def assess_interaction(
        self,
        interaction_details: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Assess if an interaction shows SE indicators."""
        red_flag_count = 0
        detected_flags = []
        
        if interaction_details.get("unsolicited", False):
            red_flag_count += 1
            detected_flags.append("Unsolicited contact")
        
        if interaction_details.get("rapid_intimacy", False):
            red_flag_count += 1
            detected_flags.append("Rapid relationship escalation")
        
        if interaction_details.get("information_requests", False):
            red_flag_count += 1
            detected_flags.append("Probing for information")
        
        if interaction_details.get("excessive_flattery", False):
            red_flag_count += 1
            detected_flags.append("Ego manipulation")
        
        if interaction_details.get("gift_giving", False):
            red_flag_count += 1
            detected_flags.append("Reciprocity setup")
        
        risk = red_flag_count / 5.0
        
        return {
            "risk_score": min(1.0, risk),
            "detected_indicators": detected_flags,
            "recommendation": self._get_recommendation(risk),
            "defensive_actions": self._get_defensive_actions(detected_flags)
        }
    
    def _get_recommendation(self, risk: float) -> str:
        """Get recommendation based on risk level."""
        if risk < 0.2:
            return "Normal interaction - remain aware"
        elif risk < 0.4:
            return "Slight concern - verify identity and intentions"
        elif risk < 0.6:
            return "Elevated risk - limit information sharing"
        elif risk < 0.8:
            return "High risk - disengage and report"
        else:
            return "Critical - likely active operation, report immediately"
    
    def _get_defensive_actions(self, flags: List[str]) -> List[str]:
        """Get specific defensive actions."""
        actions = ["Document all interactions"]
        
        if "Unsolicited contact" in flags:
            actions.append("Verify identity through independent channels")
        if "Probing for information" in flags:
            actions.append("Deflect questions, provide only public information")
        if "Ego manipulation" in flags:
            actions.append("Recognize flattery as potential manipulation")
        if "Reciprocity setup" in flags:
            actions.append("Decline gifts or return them")
        
        return actions
