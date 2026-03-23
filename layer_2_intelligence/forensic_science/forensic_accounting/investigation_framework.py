"""
Investigation Framework Module
===============================

Core framework for managing financial investigations and forensic accounting cases.
Provides case management, workflow automation, hypothesis testing, and findings documentation.

Classes:
--------
- Investigation: Main investigation entity
- CaseManager: Manage multiple investigations
- InvestigationWorkflow: Workflow automation
- Hypothesis: Investigation hypotheses
- Finding: Investigation findings

Author: Veritaxis Framework
Date: November 2, 2025
"""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Callable
from uuid import uuid4


class InvestigationType(Enum):
    """Types of financial investigations"""
    FRAUD = "fraud"
    AML = "anti_money_laundering"
    ASSET_MISAPPROPRIATION = "asset_misappropriation"
    CORRUPTION = "corruption"
    FINANCIAL_STATEMENT_FRAUD = "financial_statement_fraud"
    INSIDER_TRADING = "insider_trading"
    TAX_EVASION = "tax_evasion"
    EMBEZZLEMENT = "embezzlement"
    BRIBERY = "bribery"
    PROCUREMENT_FRAUD = "procurement_fraud"
    SECURITIES_FRAUD = "securities_fraud"
    BANKRUPTCY_FRAUD = "bankruptcy_fraud"


class InvestigationStatus(Enum):
    """Investigation lifecycle statuses"""
    INITIATED = "initiated"
    PLANNING = "planning"
    DATA_COLLECTION = "data_collection"
    ANALYSIS = "analysis"
    HYPOTHESIS_TESTING = "hypothesis_testing"
    EVIDENCE_GATHERING = "evidence_gathering"
    REPORT_DRAFTING = "report_drafting"
    REVIEW = "review"
    COMPLETED = "completed"
    CLOSED = "closed"
    SUSPENDED = "suspended"


class PriorityLevel(Enum):
    """Investigation priority levels"""
    CRITICAL = 5
    HIGH = 4
    MEDIUM = 3
    LOW = 2
    ROUTINE = 1


class HypothesisStatus(Enum):
    """Status of investigation hypothesis"""
    FORMULATED = "formulated"
    TESTING = "testing"
    SUPPORTED = "supported"
    REFUTED = "refuted"
    INCONCLUSIVE = "inconclusive"


class FindingSeverity(Enum):
    """Severity of investigation findings"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


@dataclass
class Hypothesis:
    """Investigation hypothesis to test"""
    id: str = field(default_factory=lambda: str(uuid4()))
    description: str = ""
    status: HypothesisStatus = HypothesisStatus.FORMULATED
    evidence_supporting: List[str] = field(default_factory=list)
    evidence_refuting: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    tested_at: Optional[datetime] = None
    conclusion: str = ""
    confidence_score: float = 0.0  # 0.0 to 1.0
    
    def add_supporting_evidence(self, evidence_id: str) -> None:
        """Add supporting evidence"""
        if evidence_id not in self.evidence_supporting:
            self.evidence_supporting.append(evidence_id)
            self._update_confidence()
    
    def add_refuting_evidence(self, evidence_id: str) -> None:
        """Add refuting evidence"""
        if evidence_id not in self.evidence_refuting:
            self.evidence_refuting.append(evidence_id)
            self._update_confidence()
    
    def _update_confidence(self) -> None:
        """Calculate confidence score based on evidence"""
        total_evidence = len(self.evidence_supporting) + len(self.evidence_refuting)
        if total_evidence == 0:
            self.confidence_score = 0.0
        else:
            self.confidence_score = len(self.evidence_supporting) / total_evidence
    
    def mark_tested(self, conclusion: str, status: HypothesisStatus) -> None:
        """Mark hypothesis as tested"""
        self.tested_at = datetime.now()
        self.conclusion = conclusion
        self.status = status


@dataclass
class Finding:
    """Investigation finding"""
    id: str = field(default_factory=lambda: str(uuid4()))
    title: str = ""
    description: str = ""
    severity: FindingSeverity = FindingSeverity.INFORMATIONAL
    evidence_ids: List[str] = field(default_factory=list)
    related_entities: List[str] = field(default_factory=list)
    financial_impact: float = 0.0
    date_identified: datetime = field(default_factory=datetime.now)
    recommendations: List[str] = field(default_factory=list)
    remediation_status: str = "open"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_evidence(self, evidence_id: str) -> None:
        """Link evidence to finding"""
        if evidence_id not in self.evidence_ids:
            self.evidence_ids.append(evidence_id)
    
    def add_recommendation(self, recommendation: str) -> None:
        """Add recommendation"""
        self.recommendations.append(recommendation)
    
    def calculate_risk_score(self) -> float:
        """Calculate risk score (0-100)"""
        severity_weights = {
            FindingSeverity.CRITICAL: 100,
            FindingSeverity.HIGH: 75,
            FindingSeverity.MEDIUM: 50,
            FindingSeverity.LOW: 25,
            FindingSeverity.INFORMATIONAL: 10
        }
        
        base_score = severity_weights.get(self.severity, 10)
        
        # Adjust for financial impact
        if self.financial_impact > 1000000:
            base_score *= 1.5
        elif self.financial_impact > 100000:
            base_score *= 1.25
        
        # Adjust for evidence quantity
        evidence_multiplier = 1 + (len(self.evidence_ids) * 0.05)
        
        return min(100.0, base_score * evidence_multiplier)


@dataclass
class Investigation:
    """Main investigation case entity"""
    id: str = field(default_factory=lambda: str(uuid4()))
    case_number: str = ""
    title: str = ""
    investigation_type: InvestigationType = InvestigationType.FRAUD
    status: InvestigationStatus = InvestigationStatus.INITIATED
    priority: PriorityLevel = PriorityLevel.MEDIUM
    
    # Parties involved
    lead_investigator: str = ""
    team_members: List[str] = field(default_factory=list)
    subjects: List[str] = field(default_factory=list)
    entities_involved: List[str] = field(default_factory=list)
    
    # Timeline
    opened_date: datetime = field(default_factory=datetime.now)
    target_completion: Optional[datetime] = None
    closed_date: Optional[datetime] = None
    
    # Investigation components
    hypotheses: List[Hypothesis] = field(default_factory=list)
    findings: List[Finding] = field(default_factory=list)
    evidence_ids: List[str] = field(default_factory=list)
    
    # Scope and objectives
    scope_description: str = ""
    objectives: List[str] = field(default_factory=list)
    data_sources: List[str] = field(default_factory=list)
    
    # Financials
    estimated_loss: float = 0.0
    recovered_amount: float = 0.0
    investigation_costs: float = 0.0
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: Set[str] = field(default_factory=set)
    
    def add_hypothesis(self, description: str) -> Hypothesis:
        """Add investigation hypothesis"""
        hypothesis = Hypothesis(description=description)
        self.hypotheses.append(hypothesis)
        return hypothesis
    
    def add_finding(self, title: str, description: str, 
                   severity: FindingSeverity = FindingSeverity.INFORMATIONAL) -> Finding:
        """Add investigation finding"""
        finding = Finding(title=title, description=description, severity=severity)
        self.findings.append(finding)
        return finding
    
    def add_team_member(self, member: str) -> None:
        """Add team member"""
        if member not in self.team_members:
            self.team_members.append(member)
    
    def add_subject(self, subject: str) -> None:
        """Add investigation subject"""
        if subject not in self.subjects:
            self.subjects.append(subject)
    
    def add_entity(self, entity: str) -> None:
        """Add involved entity"""
        if entity not in self.entities_involved:
            self.entities_involved.append(entity)
    
    def add_evidence(self, evidence_id: str) -> None:
        """Link evidence to investigation"""
        if evidence_id not in self.evidence_ids:
            self.evidence_ids.append(evidence_id)
    
    def update_status(self, new_status: InvestigationStatus) -> None:
        """Update investigation status"""
        self.status = new_status
        if new_status == InvestigationStatus.COMPLETED:
            self.closed_date = datetime.now()
    
    def calculate_completion_percentage(self) -> float:
        """Calculate investigation completion percentage"""
        total_steps = len(InvestigationStatus)
        current_step = list(InvestigationStatus).index(self.status) + 1
        return (current_step / total_steps) * 100
    
    def get_active_hypotheses(self) -> List[Hypothesis]:
        """Get hypotheses still being tested"""
        return [h for h in self.hypotheses 
                if h.status in [HypothesisStatus.FORMULATED, HypothesisStatus.TESTING]]
    
    def get_critical_findings(self) -> List[Finding]:
        """Get critical and high severity findings"""
        return [f for f in self.findings 
                if f.severity in [FindingSeverity.CRITICAL, FindingSeverity.HIGH]]
    
    def calculate_total_financial_impact(self) -> float:
        """Calculate total financial impact of findings"""
        return sum(f.financial_impact for f in self.findings)
    
    def generate_summary(self) -> Dict[str, Any]:
        """Generate investigation summary"""
        return {
            "case_number": self.case_number,
            "title": self.title,
            "type": self.investigation_type.value,
            "status": self.status.value,
            "priority": self.priority.value,
            "completion_pct": self.calculate_completion_percentage(),
            "days_open": (datetime.now() - self.opened_date).days,
            "team_size": len(self.team_members) + 1,  # +1 for lead
            "subjects_count": len(self.subjects),
            "entities_count": len(self.entities_involved),
            "hypotheses": {
                "total": len(self.hypotheses),
                "active": len(self.get_active_hypotheses()),
                "supported": len([h for h in self.hypotheses if h.status == HypothesisStatus.SUPPORTED]),
                "refuted": len([h for h in self.hypotheses if h.status == HypothesisStatus.REFUTED])
            },
            "findings": {
                "total": len(self.findings),
                "critical": len([f for f in self.findings if f.severity == FindingSeverity.CRITICAL]),
                "high": len([f for f in self.findings if f.severity == FindingSeverity.HIGH]),
                "total_financial_impact": self.calculate_total_financial_impact()
            },
            "evidence_items": len(self.evidence_ids),
            "estimated_loss": self.estimated_loss,
            "recovered_amount": self.recovered_amount,
            "recovery_rate": (self.recovered_amount / self.estimated_loss * 100) if self.estimated_loss > 0 else 0
        }


class CaseManager:
    """Manage multiple investigations"""
    
    def __init__(self):
        self.investigations: Dict[str, Investigation] = {}
        self.case_number_sequence = 1
        
    def create_investigation(
        self,
        title: str,
        investigation_type: InvestigationType,
        lead_investigator: str,
        priority: PriorityLevel = PriorityLevel.MEDIUM,
        scope_description: str = "",
        target_days: int = 90
    ) -> Investigation:
        """Create new investigation"""
        case_number = f"INV-{datetime.now().year}-{self.case_number_sequence:04d}"
        self.case_number_sequence += 1
        
        investigation = Investigation(
            case_number=case_number,
            title=title,
            investigation_type=investigation_type,
            lead_investigator=lead_investigator,
            priority=priority,
            scope_description=scope_description,
            target_completion=datetime.now() + timedelta(days=target_days)
        )
        
        self.investigations[investigation.id] = investigation
        return investigation
    
    def get_investigation(self, investigation_id: str) -> Optional[Investigation]:
        """Retrieve investigation by ID"""
        return self.investigations.get(investigation_id)
    
    def get_by_case_number(self, case_number: str) -> Optional[Investigation]:
        """Retrieve investigation by case number"""
        for inv in self.investigations.values():
            if inv.case_number == case_number:
                return inv
        return None
    
    def list_active_investigations(self) -> List[Investigation]:
        """List all active investigations"""
        return [
            inv for inv in self.investigations.values()
            if inv.status not in [InvestigationStatus.COMPLETED, InvestigationStatus.CLOSED]
        ]
    
    def list_by_priority(self, priority: PriorityLevel) -> List[Investigation]:
        """List investigations by priority"""
        return [
            inv for inv in self.investigations.values()
            if inv.priority == priority
        ]
    
    def list_by_investigator(self, investigator: str) -> List[Investigation]:
        """List investigations by lead investigator"""
        return [
            inv for inv in self.investigations.values()
            if inv.lead_investigator == investigator
        ]
    
    def get_overdue_investigations(self) -> List[Investigation]:
        """Get investigations past target completion date"""
        now = datetime.now()
        return [
            inv for inv in self.investigations.values()
            if inv.target_completion and inv.target_completion < now
            and inv.status not in [InvestigationStatus.COMPLETED, InvestigationStatus.CLOSED]
        ]
    
    def generate_dashboard(self) -> Dict[str, Any]:
        """Generate management dashboard data"""
        active_invs = self.list_active_investigations()
        
        return {
            "total_investigations": len(self.investigations),
            "active_investigations": len(active_invs),
            "completed_investigations": len([
                inv for inv in self.investigations.values()
                if inv.status == InvestigationStatus.COMPLETED
            ]),
            "by_type": {
                inv_type.value: len([
                    inv for inv in active_invs
                    if inv.investigation_type == inv_type
                ])
                for inv_type in InvestigationType
            },
            "by_priority": {
                priority.name: len([
                    inv for inv in active_invs
                    if inv.priority == priority
                ])
                for priority in PriorityLevel
            },
            "overdue_count": len(self.get_overdue_investigations()),
            "total_estimated_losses": sum(inv.estimated_loss for inv in active_invs),
            "total_recovered": sum(inv.recovered_amount for inv in active_invs),
            "critical_findings": sum(
                len(inv.get_critical_findings()) for inv in active_invs
            )
        }


class InvestigationWorkflow:
    """Workflow automation for investigations"""
    
    def __init__(self, investigation: Investigation):
        self.investigation = investigation
        self.workflow_steps: List[Callable] = []
        self.current_step = 0
        
    def add_step(self, step_func: Callable) -> None:
        """Add workflow step"""
        self.workflow_steps.append(step_func)
    
    async def execute_next_step(self) -> bool:
        """Execute next workflow step"""
        if self.current_step >= len(self.workflow_steps):
            return False
        
        step_func = self.workflow_steps[self.current_step]
        await step_func(self.investigation)
        self.current_step += 1
        return True
    
    async def execute_all(self) -> None:
        """Execute all workflow steps"""
        while await self.execute_next_step():
            pass
    
    def reset(self) -> None:
        """Reset workflow to beginning"""
        self.current_step = 0


# Pre-built workflow templates
async def planning_phase(investigation: Investigation) -> None:
    """Planning phase workflow"""
    investigation.update_status(InvestigationStatus.PLANNING)
    # Add default objectives
    if not investigation.objectives:
        investigation.objectives = [
            "Identify scope of potential fraud",
            "Gather preliminary evidence",
            "Identify key subjects and entities",
            "Estimate financial impact"
        ]


async def data_collection_phase(investigation: Investigation) -> None:
    """Data collection phase workflow"""
    investigation.update_status(InvestigationStatus.DATA_COLLECTION)
    # Default data sources
    if not investigation.data_sources:
        investigation.data_sources = [
            "General Ledger",
            "Bank Statements",
            "Email Communications",
            "Contracts and Agreements"
        ]


async def analysis_phase(investigation: Investigation) -> None:
    """Analysis phase workflow"""
    investigation.update_status(InvestigationStatus.ANALYSIS)


async def reporting_phase(investigation: Investigation) -> None:
    """Reporting phase workflow"""
    investigation.update_status(InvestigationStatus.REPORT_DRAFTING)


def create_fraud_investigation(
    title: str,
    lead_investigator: str,
    case_manager: Optional[CaseManager] = None
) -> Investigation:
    """Create a fraud investigation with default workflow"""
    if case_manager is None:
        case_manager = CaseManager()
    
    investigation = case_manager.create_investigation(
        title=title,
        investigation_type=InvestigationType.FRAUD,
        lead_investigator=lead_investigator,
        priority=PriorityLevel.HIGH
    )
    
    # Add default objectives
    investigation.objectives = [
        "Identify fraudulent transactions",
        "Quantify financial losses",
        "Identify perpetrators",
        "Document evidence for prosecution",
        "Recommend controls to prevent recurrence"
    ]
    
    return investigation


def create_aml_investigation(
    title: str,
    lead_investigator: str,
    case_manager: Optional[CaseManager] = None
) -> Investigation:
    """Create an AML investigation with default workflow"""
    if case_manager is None:
        case_manager = CaseManager()
    
    investigation = case_manager.create_investigation(
        title=title,
        investigation_type=InvestigationType.AML,
        lead_investigator=lead_investigator,
        priority=PriorityLevel.CRITICAL
    )
    
    # Add default objectives
    investigation.objectives = [
        "Identify suspicious transaction patterns",
        "Trace fund flows",
        "Identify beneficial owners",
        "Assess regulatory reporting requirements",
        "Document for SAR filing if required"
    ]
    
    return investigation
