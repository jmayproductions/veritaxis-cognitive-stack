"""
Counterintelligence & Mole Hunting
===================================

Detect and neutralize penetrations of intelligence services and organizations.
Includes mole hunting, leak detection, and double agent operations.

Based on CI tradecraft from CIA, FBI, MI5, and historical CI cases.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import uuid4


class CompromiseIndicator(Enum):
    """Indicators of potential compromise"""
    UNEXPLAINED_WEALTH = "unexplained_wealth"
    UNAUTHORIZED_CONTACTS = "unauthorized_contacts"
    FOREIGN_TRAVEL = "suspicious_foreign_travel"
    ACCESS_VIOLATIONS = "unusual_access_patterns"
    INFORMATION_LEAKS = "correlation_with_leaks"
    BEHAVIORAL_CHANGES = "behavioral_anomalies"
    TECHNICAL_INDICATORS = "technical_compromise_signs"
    LIFESTYLE_CHANGES = "lifestyle_inconsistencies"


class InvestigationPhase(Enum):
    """Counterintelligence investigation phases"""
    PRELIMINARY = "preliminary"  # Initial indicators
    ACTIVE = "active"  # Full investigation
    SURVEILLANCE = "surveillance"  # Physical/technical surveillance
    INTERVIEW = "interview"  # Interrogation phase
    PROSECUTION = "prosecution"  # Legal action
    CLOSED = "closed"  # Case closed


class AccessLevel(Enum):
    """Security clearance/access levels"""
    TOP_SECRET_SCI = "top_secret_sci"
    TOP_SECRET = "top_secret"
    SECRET = "secret"
    CONFIDENTIAL = "confidential"
    UNCLASSIFIED = "unclassified"


@dataclass
class SuspectProfile:
    """Profile of potential mole/insider threat"""
    suspect_id: str = field(default_factory=lambda: str(uuid4()))
    name: str = ""
    position: str = ""
    employer: str = ""
    
    # Access
    clearance_level: AccessLevel = AccessLevel.CONFIDENTIAL
    compartments_access: List[str] = field(default_factory=list)
    systems_access: List[str] = field(default_factory=list)
    
    # Background
    years_employed: int = 0
    previous_employers: List[str] = field(default_factory=list)
    foreign_contacts: List[str] = field(default_factory=list)
    foreign_travel_history: List[str] = field(default_factory=list)
    
    # Financial
    declared_income: float = 0.0
    observed_lifestyle: str = ""
    unexplained_wealth_indicators: List[str] = field(default_factory=list)
    financial_pressures: List[str] = field(default_factory=list)
    
    # Behavioral
    behavioral_anomalies: List[str] = field(default_factory=list)
    access_pattern_anomalies: List[str] = field(default_factory=list)
    social_anomalies: List[str] = field(default_factory=list)
    
    # Compromise indicators
    compromise_indicators: List[CompromiseIndicator] = field(default_factory=list)
    suspicion_score: float = 0.0  # 0.0-1.0
    
    # Investigation
    investigation_opened: Optional[datetime] = None
    investigation_phase: InvestigationPhase = InvestigationPhase.PRELIMINARY
    assigned_investigators: List[str] = field(default_factory=list)


@dataclass
class LeakAnalysis:
    """Analysis of information leak/compromise"""
    leak_id: str = field(default_factory=lambda: str(uuid4()))
    
    # Leak details
    leak_date: Optional[datetime] = None
    information_compromised: str = ""
    classification_level: AccessLevel = AccessLevel.CONFIDENTIAL
    damage_assessment: str = "moderate"  # minimal, moderate, severe, catastrophic
    
    # Source analysis
    origin_compartment: str = ""
    origin_system: str = ""
    access_required: List[str] = field(default_factory=list)
    
    # Suspects
    personnel_with_access: List[str] = field(default_factory=list)
    prime_suspects: List[str] = field(default_factory=list)
    
    # Timeline correlation
    access_timeline: List[Dict[str, Any]] = field(default_factory=list)
    suspect_activity_correlation: Dict[str, float] = field(default_factory=dict)
    
    # Methods
    likely_exfiltration_method: str = ""
    technical_indicators: List[str] = field(default_factory=list)


@dataclass
class DoubleAgentOperation:
    """Double agent (dangle/controlled agent) operation"""
    operation_id: str = field(default_factory=lambda: str(uuid4()))
    operation_cryptonym: str = ""
    
    # Agent details
    double_agent_id: str = ""
    recruited_by: str = ""  # Foreign service name
    actually_controlled_by: str = ""  # Own service
    
    # Operational parameters
    start_date: Optional[datetime] = None
    status: str = "active"  # active, suspended, terminated, compromised
    
    # Deception plan
    information_to_provide: List[str] = field(default_factory=list)  # Controlled disclosure
    disinformation_objectives: List[str] = field(default_factory=list)
    intelligence_to_protect: List[str] = field(default_factory=list)
    
    # Adversary analysis
    adversary_service: str = ""
    adversary_handler: str = ""
    adversary_objectives: List[str] = field(default_factory=list)
    adversary_assessment_of_agent: str = ""
    
    # Intelligence gain
    adversary_techniques_revealed: List[str] = field(default_factory=list)
    adversary_priorities_identified: List[str] = field(default_factory=list)
    adversary_agents_identified: List[str] = field(default_factory=list)
    
    # Risk
    compromise_risk: float = 0.3
    continuation_recommendation: bool = True


class MoleHunter:
    """Mole hunting and insider threat detection"""
    
    def __init__(self, organization: str):
        self.organization = organization
        self.suspects: Dict[str, SuspectProfile] = {}
        self.leak_analyses: Dict[str, LeakAnalysis] = {}
        self.investigations: List[Dict[str, Any]] = []
    
    def identify_suspect(
        self,
        name: str,
        position: str,
        clearance_level: AccessLevel,
        compromise_indicators: List[CompromiseIndicator]
    ) -> SuspectProfile:
        """Identify person as potential insider threat"""
        suspect = SuspectProfile(
            name=name,
            position=position,
            employer=self.organization,
            clearance_level=clearance_level,
            compromise_indicators=compromise_indicators,
            investigation_opened=datetime.now()
        )
        
        # Calculate initial suspicion score
        indicator_weights = {
            CompromiseIndicator.UNEXPLAINED_WEALTH: 0.25,
            CompromiseIndicator.UNAUTHORIZED_CONTACTS: 0.20,
            CompromiseIndicator.INFORMATION_LEAKS: 0.30,
            CompromiseIndicator.ACCESS_VIOLATIONS: 0.15,
            CompromiseIndicator.BEHAVIORAL_CHANGES: 0.10,
            CompromiseIndicator.FOREIGN_TRAVEL: 0.15,
            CompromiseIndicator.TECHNICAL_INDICATORS: 0.20,
            CompromiseIndicator.LIFESTYLE_CHANGES: 0.15
        }
        
        suspect.suspicion_score = min(1.0, sum(
            indicator_weights.get(indicator, 0.1)
            for indicator in compromise_indicators
        ))
        
        # Set investigation phase based on score
        if suspect.suspicion_score > 0.7:
            suspect.investigation_phase = InvestigationPhase.ACTIVE
        else:
            suspect.investigation_phase = InvestigationPhase.PRELIMINARY
        
        self.suspects[suspect.suspect_id] = suspect
        return suspect
    
    def analyze_leak(
        self,
        information_compromised: str,
        classification_level: AccessLevel,
        origin_compartment: str
    ) -> LeakAnalysis:
        """Analyze information leak to identify potential source"""
        leak = LeakAnalysis(
            leak_date=datetime.now(),
            information_compromised=information_compromised,
            classification_level=classification_level,
            origin_compartment=origin_compartment
        )
        
        # Identify personnel with access to this compartment
        leak.personnel_with_access = [
            suspect.suspect_id
            for suspect in self.suspects.values()
            if origin_compartment in suspect.compartments_access
        ]
        
        # Correlate with existing suspects
        for suspect_id in leak.personnel_with_access:
            if suspect_id in self.suspects:
                suspect = self.suspects[suspect_id]
                
                # Calculate correlation score
                correlation = 0.5  # Base correlation (they have access)
                
                # Increase if they have other indicators
                if CompromiseIndicator.INFORMATION_LEAKS in suspect.compromise_indicators:
                    correlation += 0.2
                if CompromiseIndicator.ACCESS_VIOLATIONS in suspect.compromise_indicators:
                    correlation += 0.15
                if suspect.suspicion_score > 0.5:
                    correlation += 0.15
                
                leak.suspect_activity_correlation[suspect_id] = min(1.0, correlation)
                
                # If high correlation, add to prime suspects
                if correlation > 0.6:
                    leak.prime_suspects.append(suspect_id)
        
        self.leak_analyses[leak.leak_id] = leak
        return leak
    
    def cross_reference_leaks(self) -> Dict[str, Any]:
        """Cross-reference multiple leaks to identify patterns"""
        # Find suspects appearing in multiple leaks
        suspect_leak_count: Dict[str, int] = {}
        suspect_total_correlation: Dict[str, float] = {}
        
        for leak in self.leak_analyses.values():
            for suspect_id, correlation in leak.suspect_activity_correlation.items():
                suspect_leak_count[suspect_id] = suspect_leak_count.get(suspect_id, 0) + 1
                suspect_total_correlation[suspect_id] = suspect_total_correlation.get(suspect_id, 0.0) + correlation
        
        # Identify high-probability moles
        high_probability_moles = []
        for suspect_id, leak_count in suspect_leak_count.items():
            if leak_count > 2:  # Appears in 3+ leaks
                avg_correlation = suspect_total_correlation[suspect_id] / leak_count
                if avg_correlation > 0.6:
                    high_probability_moles.append({
                        "suspect_id": suspect_id,
                        "name": self.suspects[suspect_id].name,
                        "leak_count": leak_count,
                        "avg_correlation": avg_correlation,
                        "suspicion_score": self.suspects[suspect_id].suspicion_score
                    })
        
        # Sort by probability
        high_probability_moles.sort(key=lambda x: x["avg_correlation"] * x["leak_count"], reverse=True)
        
        return {
            "total_leaks_analyzed": len(self.leak_analyses),
            "total_suspects": len(self.suspects),
            "suspects_in_multiple_leaks": len(suspect_leak_count),
            "high_probability_moles": high_probability_moles,
            "recommendation": "Focus investigation on top suspects" if high_probability_moles else "Continue monitoring"
        }
    
    def monitor_behavioral_anomalies(
        self,
        suspect_id: str,
        anomalies: List[str]
    ) -> Dict[str, Any]:
        """Monitor and record behavioral anomalies"""
        if suspect_id not in self.suspects:
            return {"error": "Suspect not found"}
        
        suspect = self.suspects[suspect_id]
        suspect.behavioral_anomalies.extend(anomalies)
        
        # Recalculate suspicion score
        anomaly_impact = min(0.3, len(suspect.behavioral_anomalies) * 0.05)
        suspect.suspicion_score = min(1.0, suspect.suspicion_score + anomaly_impact)
        
        # Escalate investigation if warranted
        if suspect.suspicion_score > 0.7 and suspect.investigation_phase == InvestigationPhase.PRELIMINARY:
            suspect.investigation_phase = InvestigationPhase.ACTIVE
            recommendation = "ESCALATE to active investigation"
        elif suspect.suspicion_score > 0.85:
            suspect.investigation_phase = InvestigationPhase.SURVEILLANCE
            recommendation = "ESCALATE to surveillance phase"
        else:
            recommendation = "Continue monitoring"
        
        return {
            "suspect_id": suspect_id,
            "name": suspect.name,
            "new_anomalies": len(anomalies),
            "total_anomalies": len(suspect.behavioral_anomalies),
            "suspicion_score": suspect.suspicion_score,
            "investigation_phase": suspect.investigation_phase.value,
            "recommendation": recommendation
        }
    
    def generate_mole_hunting_report(self) -> Dict[str, Any]:
        """Generate comprehensive mole hunting report"""
        # Categorize suspects by phase
        by_phase = {
            phase: [s for s in self.suspects.values() if s.investigation_phase == phase]
            for phase in InvestigationPhase
        }
        
        # Identify high-risk suspects
        high_risk = [
            s for s in self.suspects.values()
            if s.suspicion_score > 0.7
        ]
        
        # Critical cases (active investigation + high suspicion)
        critical = [
            s for s in self.suspects.values()
            if s.investigation_phase in [InvestigationPhase.ACTIVE, InvestigationPhase.SURVEILLANCE]
            and s.suspicion_score > 0.7
        ]
        
        return {
            "organization": self.organization,
            "total_suspects": len(self.suspects),
            "total_leaks_investigated": len(self.leak_analyses),
            "by_investigation_phase": {
                phase.value: len(suspects)
                for phase, suspects in by_phase.items()
            },
            "high_risk_suspects": len(high_risk),
            "critical_cases": len(critical),
            "critical_case_details": [
                {
                    "name": s.name,
                    "position": s.position,
                    "suspicion_score": s.suspicion_score,
                    "investigation_phase": s.investigation_phase.value,
                    "key_indicators": [ind.value for ind in s.compromise_indicators]
                }
                for s in critical
            ],
            "recommendations": self._generate_ci_recommendations(critical, high_risk)
        }
    
    def _generate_ci_recommendations(
        self,
        critical: List[SuspectProfile],
        high_risk: List[SuspectProfile]
    ) -> List[str]:
        """Generate counterintelligence recommendations"""
        recommendations = []
        
        if critical:
            recommendations.append(
                f"URGENT: {len(critical)} critical cases require immediate action"
            )
            for suspect in critical[:3]:  # Top 3
                recommendations.append(
                    f"  - {suspect.name}: Escalate to surveillance/interrogation"
                )
        
        if len(high_risk) > len(critical):
            recommendations.append(
                f"{len(high_risk) - len(critical)} additional high-risk suspects - expand monitoring"
            )
        
        if not critical and not high_risk:
            recommendations.append("No critical threats identified - continue routine monitoring")
        
        return recommendations


class CounterIntelligenceUnit:
    """Counterintelligence operations management"""
    
    def __init__(self, organization: str):
        self.organization = organization
        self.mole_hunter = MoleHunter(organization)
        self.double_agent_ops: Dict[str, DoubleAgentOperation] = {}
    
    def initiate_mole_hunt(
        self,
        name: str,
        position: str,
        clearance_level: AccessLevel,
        indicators: List[CompromiseIndicator]
    ) -> SuspectProfile:
        """Initiate mole hunting investigation"""
        return self.mole_hunter.identify_suspect(
            name, position, clearance_level, indicators
        )
    
    def investigate_leak(
        self,
        information_compromised: str,
        classification_level: AccessLevel,
        origin_compartment: str
    ) -> LeakAnalysis:
        """Investigate information leak"""
        return self.mole_hunter.analyze_leak(
            information_compromised,
            classification_level,
            origin_compartment
        )
    
    def run_double_agent_operation(
        self,
        operation_cryptonym: str,
        agent_id: str,
        adversary_service: str
    ) -> DoubleAgentOperation:
        """Run double agent operation"""
        operation = DoubleAgentOperation(
            operation_cryptonym=operation_cryptonym,
            double_agent_id=agent_id,
            recruited_by=adversary_service,
            actually_controlled_by=self.organization,
            start_date=datetime.now()
        )
        
        self.double_agent_ops[operation.operation_id] = operation
        return operation
    
    def assess_counterintelligence_posture(self) -> Dict[str, Any]:
        """Assess overall counterintelligence posture"""
        mole_hunt_report = self.mole_hunter.generate_mole_hunting_report()
        
        # Double agent operations
        active_double_ops = len([
            op for op in self.double_agent_ops.values()
            if op.status == "active"
        ])
        
        # Overall threat level
        critical_cases = mole_hunt_report["critical_cases"]
        if critical_cases > 0:
            threat_level = "CRITICAL"
        elif mole_hunt_report["high_risk_suspects"] > 2:
            threat_level = "HIGH"
        elif mole_hunt_report["total_suspects"] > 5:
            threat_level = "MODERATE"
        else:
            threat_level = "LOW"
        
        return {
            "organization": self.organization,
            "overall_threat_level": threat_level,
            "mole_hunting": mole_hunt_report,
            "double_agent_operations": {
                "total": len(self.double_agent_ops),
                "active": active_double_ops
            },
            "posture_assessment": self._assess_posture(threat_level, critical_cases)
        }
    
    def _assess_posture(self, threat_level: str, critical_cases: int) -> str:
        """Assess CI posture"""
        if threat_level == "CRITICAL":
            return "DEFENSIVE - Active penetration suspected, lock down operations"
        elif threat_level == "HIGH":
            return "ALERT - Increased monitoring, restrict sensitive access"
        elif threat_level == "MODERATE":
            return "VIGILANT - Routine monitoring with enhanced awareness"
        else:
            return "NORMAL - Standard counterintelligence procedures"
