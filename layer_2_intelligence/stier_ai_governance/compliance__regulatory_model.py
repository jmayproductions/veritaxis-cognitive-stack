# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Regulatory Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Regulatory framework model.

Manages regulatory frameworks, requirements, and applicability.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class RegulationType(Enum):
    """Types of regulations."""
    PRIVACY = "privacy"
    SECURITY = "security"
    FINANCIAL = "financial"
    HEALTHCARE = "healthcare"
    AI_SPECIFIC = "ai_specific"
    INDUSTRY = "industry"
    ENVIRONMENTAL = "environmental"


class RegulationStatus(Enum):
    """Regulation enforcement status."""
    ACTIVE = "active"
    PENDING = "pending"
    DRAFT = "draft"
    REPEALED = "repealed"


@dataclass
class Regulation:
    """Regulation definition."""
    id: str
    name: str
    regulation_type: RegulationType
    jurisdiction: str
    description: str
    requirements: List[str] = field(default_factory=list)
    status: RegulationStatus = RegulationStatus.ACTIVE
    effective_date: Optional[datetime] = None
    penalties: List[str] = field(default_factory=list)
    authority: Optional[str] = None


class RegulatoryModel:
    """
    Regulatory framework model.
    
    Tracks regulations and determines applicability.
    """
    
    def __init__(self):
        self._regulations: Dict[str, Regulation] = {}
        self._applicability: Dict[str, List[str]] = {}
        self._assessments: List[Dict[str, Any]] = []
        
        # Initialize common regulations
        self._init_common_regulations()
        
        # Statistics
        self._stats = {
            "total_regulations": 0,
            "active_regulations": 0,
            "assessments": 0,
        }
    
    def _init_common_regulations(self) -> None:
        """Initialize common regulatory frameworks."""
        # GDPR
        self.add_regulation(Regulation(
            id="gdpr",
            name="General Data Protection Regulation",
            regulation_type=RegulationType.PRIVACY,
            jurisdiction="EU",
            description="EU data protection regulation",
            requirements=["consent", "data_minimization", "right_to_erasure", "breach_notification"],
            penalties=["up_to_4%_annual_turnover", "up_to_20M_EUR"],
            authority="EU Data Protection Authorities",
        ))
        
        # AI Act
        self.add_regulation(Regulation(
            id="eu_ai_act",
            name="EU AI Act",
            regulation_type=RegulationType.AI_SPECIFIC,
            jurisdiction="EU",
            description="EU regulation on artificial intelligence",
            requirements=["risk_assessment", "transparency", "human_oversight", "documentation"],
            status=RegulationStatus.ACTIVE,
            authority="EU AI Office",
        ))
        
        # SOC2
        self.add_regulation(Regulation(
            id="soc2",
            name="SOC 2",
            regulation_type=RegulationType.SECURITY,
            jurisdiction="US",
            description="Service Organization Control 2",
            requirements=["security", "availability", "processing_integrity", "confidentiality", "privacy"],
            authority="AICPA",
        ))
    
    def assess_applicability(
        self,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Assess which regulations apply to a given context.
        
        Returns applicable regulations with requirements.
        """
        self._stats["assessments"] += 1
        
        applicable: List[Dict[str, Any]] = []
        jurisdiction = context.get("jurisdiction", "global")
        data_types = context.get("data_types", [])
        ai_risk_level = context.get("ai_risk_level", "low")
        
        for reg in self._regulations.values():
            if reg.status != RegulationStatus.ACTIVE:
                continue
            
            applies = False
            reasons = []
            
            # Check jurisdiction
            if reg.jurisdiction == jurisdiction or reg.jurisdiction == "global":
                applies = True
                reasons.append(f"Jurisdiction match: {reg.jurisdiction}")
            
            # Check regulation type relevance
            if reg.regulation_type == RegulationType.PRIVACY and "personal_data" in data_types:
                applies = True
                reasons.append("Handles personal data")
            
            if reg.regulation_type == RegulationType.AI_SPECIFIC:
                applies = True
                reasons.append("AI system")
            
            if applies:
                applicable.append({
                    "id": reg.id,
                    "name": reg.name,
                    "type": reg.regulation_type.value,
                    "requirements": reg.requirements,
                    "reasons": reasons,
                })
        
        assessment = {
            "context": context,
            "applicable_regulations": applicable,
            "total_requirements": sum(len(r["requirements"]) for r in applicable),
            "timestamp": datetime.now().isoformat(),
        }
        self._assessments.append(assessment)
        
        return assessment
    
    def check_compliance(
        self,
        regulation_id: str,
        evidence: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check compliance with a specific regulation."""
        if regulation_id not in self._regulations:
            return {"compliant": False, "error": "Regulation not found"}
        
        reg = self._regulations[regulation_id]
        met_requirements = []
        unmet_requirements = []
        
        for requirement in reg.requirements:
            if evidence.get(requirement):
                met_requirements.append(requirement)
            else:
                unmet_requirements.append(requirement)
        
        compliance_rate = len(met_requirements) / len(reg.requirements) if reg.requirements else 1.0
        
        return {
            "regulation": regulation_id,
            "compliant": compliance_rate >= 1.0,
            "compliance_rate": compliance_rate,
            "met_requirements": met_requirements,
            "unmet_requirements": unmet_requirements,
            "penalties": reg.penalties if unmet_requirements else [],
        }
    
    def add_regulation(self, regulation: Regulation) -> None:
        """Add a regulation."""
        self._regulations[regulation.id] = regulation
        self._stats["total_regulations"] += 1
        if regulation.status == RegulationStatus.ACTIVE:
            self._stats["active_regulations"] += 1
    
    def get_regulation(self, regulation_id: str) -> Optional[Regulation]:
        """Get a regulation by ID."""
        return self._regulations.get(regulation_id)
    
    def list_by_type(self, regulation_type: RegulationType) -> List[Regulation]:
        """List regulations by type."""
        return [r for r in self._regulations.values() if r.regulation_type == regulation_type]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get regulatory model statistics."""
        return {
            **self._stats,
            "by_type": {
                t.value: len([r for r in self._regulations.values() if r.regulation_type == t])
                for t in RegulationType
            },
        }
