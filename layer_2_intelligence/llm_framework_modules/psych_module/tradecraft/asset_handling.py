"""
Asset Cultivation and Handling Module.

Models the full lifecycle of human intelligence assets
from spotting through termination.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class AssetType(Enum):
    """Types of human assets."""
    UNWITTING = "unwitting"  # Doesn't know they're providing intel
    WITTING = "witting"  # Knows and cooperates
    DOUBLE = "double"  # Works for multiple services
    PROVOCATEUR = "provocateur"  # Inserted to provoke action
    ACCESS_AGENT = "access_agent"  # Provides access to target
    PRINCIPAL = "principal"  # Primary source of intelligence


class AssetStatus(Enum):
    """Current status of an asset."""
    POTENTIAL = "potential"
    DEVELOPING = "developing"
    ACTIVE = "active"
    DORMANT = "dormant"
    COMPROMISED = "compromised"
    TERMINATED = "terminated"


class LoyaltyLevel(Enum):
    """Asset loyalty assessment."""
    UNKNOWN = "unknown"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    ABSOLUTE = "absolute"


@dataclass
class Asset:
    """Represents a human intelligence asset."""
    codename: str
    real_identity: str
    asset_type: AssetType
    status: AssetStatus
    recruitment_date: Optional[str] = None
    motivation: str = ""
    access: List[str] = field(default_factory=list)
    loyalty: LoyaltyLevel = LoyaltyLevel.UNKNOWN
    intelligence_value: float = 0.0
    risk_level: float = 0.0
    handler: Optional[str] = None
    communications: List[Dict[str, Any]] = field(default_factory=list)
    product_count: int = 0
    last_contact: Optional[str] = None


@dataclass
class DefectionRisk:
    """Assessment of defection risk."""
    overall_risk: float
    indicators: List[str]
    countermeasures: List[str]
    recommended_action: str


class AssetCultivationLifecycle:
    """
    Manages the full lifecycle of human assets.
    
    Implements HUMINT doctrine for asset development.
    """
    
    def __init__(self):
        self.assets: Dict[str, Asset] = {}
        self.lifecycle_stages = [
            "spotting", "assessment", "development",
            "recruitment", "handling", "termination"
        ]
    
    def spot_potential(
        self,
        candidate_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Evaluate potential asset candidate.
        
        Spotting stage: Identify individuals with access and motivation.
        """
        evaluation = {
            "access_score": 0.0,
            "motivation_potential": 0.0,
            "approachability": 0.0,
            "risk_factors": [],
            "recommendation": ""
        }
        
        # Access evaluation
        if candidate_info.get("has_target_access", False):
            evaluation["access_score"] += 0.5
        if candidate_info.get("access_level", "") in ["high", "executive"]:
            evaluation["access_score"] += 0.3
        if candidate_info.get("unique_access", False):
            evaluation["access_score"] += 0.2
        
        # Motivation evaluation
        motivation_indicators = candidate_info.get("motivation_indicators", {})
        if motivation_indicators.get("financial_pressure", False):
            evaluation["motivation_potential"] += 0.25
        if motivation_indicators.get("ideological_alignment", False):
            evaluation["motivation_potential"] += 0.25
        if motivation_indicators.get("disgruntled", False):
            evaluation["motivation_potential"] += 0.25
        if motivation_indicators.get("ego_vulnerability", False):
            evaluation["motivation_potential"] += 0.25
        
        # Approachability
        if candidate_info.get("social_presence", False):
            evaluation["approachability"] += 0.3
        if candidate_info.get("attends_conferences", False):
            evaluation["approachability"] += 0.3
        if candidate_info.get("travel_patterns", False):
            evaluation["approachability"] += 0.2
        if candidate_info.get("open_to_meetings", False):
            evaluation["approachability"] += 0.2
        
        # Risk factors
        if candidate_info.get("security_awareness", False):
            evaluation["risk_factors"].append("High security awareness")
        if candidate_info.get("polygraph_requirement", False):
            evaluation["risk_factors"].append("Subject to polygraph")
        if candidate_info.get("counterintel_training", False):
            evaluation["risk_factors"].append("CI training")
        
        # Overall recommendation
        overall = (
            evaluation["access_score"] * 0.4 +
            evaluation["motivation_potential"] * 0.35 +
            evaluation["approachability"] * 0.25
        )
        
        if overall > 0.7:
            evaluation["recommendation"] = "High priority - proceed to assessment"
        elif overall > 0.5:
            evaluation["recommendation"] = "Moderate potential - gather more information"
        elif overall > 0.3:
            evaluation["recommendation"] = "Low potential - monitor only"
        else:
            evaluation["recommendation"] = "Not viable - do not pursue"
        
        return evaluation
    
    def assess_candidate(
        self,
        codename: str,
        assessment_data: Dict[str, Any]
    ) -> Asset:
        """
        Create detailed assessment of candidate.
        
        Assessment stage: Deep dive into candidate's background and motivations.
        """
        asset = Asset(
            codename=codename,
            real_identity=assessment_data.get("identity", "Unknown"),
            asset_type=AssetType.POTENTIAL,
            status=AssetStatus.DEVELOPING,
            motivation=assessment_data.get("primary_motivation", ""),
            access=assessment_data.get("access_list", []),
            loyalty=LoyaltyLevel.UNKNOWN,
            intelligence_value=assessment_data.get("intel_value", 0.5),
            risk_level=assessment_data.get("risk", 0.5)
        )
        
        self.assets[codename] = asset
        return asset
    
    def develop_relationship(
        self,
        codename: str,
        development_actions: List[str]
    ) -> Dict[str, Any]:
        """
        Track relationship development.
        
        Development stage: Build rapport and trust before pitch.
        """
        if codename not in self.assets:
            return {"error": "Asset not found"}
        
        asset = self.assets[codename]
        
        # Track development progress
        progress = {
            "rapport_level": 0.0,
            "trust_level": 0.0,
            "dependency_created": False,
            "ready_for_pitch": False
        }
        
        rapport_actions = [
            "shared_meals", "common_interests", "personal_disclosures",
            "favors_done", "regular_contact"
        ]
        
        trust_actions = [
            "kept_confidences", "followed_through", "showed_reliability",
            "provided_value", "demonstrated_understanding"
        ]
        
        for action in development_actions:
            if action in rapport_actions:
                progress["rapport_level"] += 0.1
            if action in trust_actions:
                progress["trust_level"] += 0.1
            if action == "created_obligation":
                progress["dependency_created"] = True
        
        progress["rapport_level"] = min(1.0, progress["rapport_level"])
        progress["trust_level"] = min(1.0, progress["trust_level"])
        
        if progress["rapport_level"] > 0.6 and progress["trust_level"] > 0.6:
            progress["ready_for_pitch"] = True
        
        return progress
    
    def recruit(
        self,
        codename: str,
        pitch_approach: str,
        outcome: bool
    ) -> Dict[str, Any]:
        """
        Record recruitment attempt.
        
        Recruitment stage: The formal or informal pitch.
        """
        if codename not in self.assets:
            return {"error": "Asset not found"}
        
        asset = self.assets[codename]
        
        if outcome:
            asset.status = AssetStatus.ACTIVE
            asset.asset_type = AssetType.WITTING
            asset.recruitment_date = datetime.now().isoformat()
            
            return {
                "success": True,
                "message": f"Asset {codename} successfully recruited",
                "next_steps": [
                    "Establish secure communications",
                    "Set meeting schedule",
                    "Define initial tasking",
                    "Establish emergency protocols"
                ]
            }
        else:
            return {
                "success": False,
                "message": "Recruitment attempt failed",
                "options": [
                    "Abort and break contact",
                    "Continue development, try again later",
                    "Assess for damage control"
                ]
            }
    
    def handle_asset(
        self,
        codename: str,
        tasking: List[str],
        payment: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Handle active asset.
        
        Handling stage: Ongoing management and tasking.
        """
        if codename not in self.assets:
            return {"error": "Asset not found"}
        
        asset = self.assets[codename]
        
        if asset.status != AssetStatus.ACTIVE:
            return {"error": "Asset not active"}
        
        handling_record = {
            "codename": codename,
            "timestamp": datetime.now().isoformat(),
            "tasking_given": tasking,
            "payment_provided": payment,
            "handler": asset.handler
        }
        
        asset.communications.append(handling_record)
        asset.last_contact = datetime.now().isoformat()
        
        return {
            "status": "tasking_delivered",
            "record": handling_record,
            "reminders": [
                "Verify secure comms before contact",
                "Assess asset state of mind",
                "Check for surveillance indicators",
                "Review security protocols"
            ]
        }
    
    def assess_defection_risk(self, codename: str) -> DefectionRisk:
        """Assess risk of asset defecting or being turned."""
        if codename not in self.assets:
            return DefectionRisk(0.0, [], [], "Asset not found")
        
        asset = self.assets[codename]
        risk_score = 0.0
        indicators = []
        
        # Check loyalty
        if asset.loyalty == LoyaltyLevel.LOW:
            risk_score += 0.3
            indicators.append("Low loyalty assessment")
        elif asset.loyalty == LoyaltyLevel.UNKNOWN:
            risk_score += 0.2
            indicators.append("Loyalty not established")
        
        # Check for warning signs
        if asset.product_count == 0 and asset.status == AssetStatus.ACTIVE:
            risk_score += 0.2
            indicators.append("No product delivered")
        
        if asset.risk_level > 0.7:
            risk_score += 0.2
            indicators.append("High operational risk environment")
        
        # Countermeasures
        countermeasures = []
        if risk_score > 0.3:
            countermeasures.append("Increase contact frequency")
            countermeasures.append("Assess motivation changes")
        if risk_score > 0.5:
            countermeasures.append("Consider compartmentalization")
            countermeasures.append("Prepare extraction contingency")
        if risk_score > 0.7:
            countermeasures.append("Consider termination of relationship")
            countermeasures.append("Damage assessment preparation")
        
        # Recommendation
        if risk_score < 0.3:
            recommendation = "Continue normal handling"
        elif risk_score < 0.5:
            recommendation = "Increase vigilance, assess loyalty"
        elif risk_score < 0.7:
            recommendation = "High alert - consider extraction"
        else:
            recommendation = "Critical - immediate action required"
        
        return DefectionRisk(
            overall_risk=min(1.0, risk_score),
            indicators=indicators,
            countermeasures=countermeasures,
            recommended_action=recommendation
        )
    
    def terminate_relationship(
        self,
        codename: str,
        reason: str,
        method: str = "gradual"
    ) -> Dict[str, Any]:
        """
        Terminate asset relationship.
        
        Termination stage: End relationship safely.
        """
        if codename not in self.assets:
            return {"error": "Asset not found"}
        
        asset = self.assets[codename]
        
        termination_methods = {
            "gradual": {
                "steps": [
                    "Reduce contact frequency",
                    "Phase out tasking",
                    "Final meeting with cover story",
                    "Clean break"
                ],
                "timeline": "3-6 months"
            },
            "immediate": {
                "steps": [
                    "Final meeting",
                    "Severance payment if applicable",
                    "Security reminders",
                    "No further contact"
                ],
                "timeline": "Immediate"
            },
            "emergency": {
                "steps": [
                    "Extract if possible",
                    "Destroy evidence of relationship",
                    "Damage control",
                    "Monitor for compromise"
                ],
                "timeline": "Immediate"
            }
        }
        
        asset.status = AssetStatus.TERMINATED
        
        return {
            "codename": codename,
            "reason": reason,
            "method": method,
            "procedure": termination_methods.get(method, termination_methods["gradual"]),
            "security_considerations": [
                "Ensure asset cannot identify handlers",
                "Remove any compromising materials",
                "Monitor for hostile approaches to former asset",
                "Document relationship for lessons learned"
            ]
        }
