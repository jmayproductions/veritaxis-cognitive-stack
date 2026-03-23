"""
Financial Intelligence Integration Layer
==========================================
Wansleben L. "The Rise of Central Banks" (2023)

Cross-integration bridge between:
- Financial intelligence modules (central banking, monetary policy, crisis forensics)
- Existing OSINT modules (investigation lifecycle, evidence chain, social network analysis)
- Forensic accounting modules (financial reporting, fraud detection)
- Timeline reconstruction (crisis chronologies)

Author: Veritaxis Framework
Date: November 4, 2025
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


@dataclass
class FinancialIntelligenceInvestigation:
    """
    Unified financial intelligence investigation
    
    Combines central bank analysis, crisis forensics, and
    institutional mapping for comprehensive financial OSINT.
    """
    investigation_id: str
    case_name: str
    investigation_type: str  # "regulatory_compliance", "crisis_analysis", "fraud_detection", etc.
    
    start_date: datetime
    lead_investigator: str
    
    # Investigation targets
    target_institutions: List[str] = field(default_factory=list)
    target_central_banks: List[str] = field(default_factory=list)
    target_individuals: List[str] = field(default_factory=list)
    
    # Analysis modules activated
    central_bank_analysis: bool = False
    monetary_policy_analysis: bool = False
    crisis_forensics: bool = False
    system_mapping: bool = False
    regulatory_analysis: bool = False
    
    # Evidence collection
    evidence_items: List[str] = field(default_factory=list)
    financial_documents: List[str] = field(default_factory=list)
    policy_documents: List[str] = field(default_factory=list)
    
    # Findings
    key_findings: List[str] = field(default_factory=list)
    risk_assessment: str = ""
    recommendations: List[str] = field(default_factory=list)
    
    timestamp: datetime = field(default_factory=datetime.now)


class FinancialIntelligenceIntegrator:
    """
    Master integrator for financial intelligence operations
    
    Orchestrates central bank intelligence, monetary policy forensics,
    system mapping, and crisis analysis with existing OSINT/forensic modules.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.investigations: Dict[str, FinancialIntelligenceInvestigation] = {}
        
        # Module references (lazy loaded)
        self._central_bank_analyzer = None
        self._monetary_policy_analyzer = None
        self._system_mapper = None
        self._crisis_analyzer = None
    
    @property
    def central_bank_analyzer(self):
        """Lazy load central bank analyzer"""
        if self._central_bank_analyzer is None:
            try:
                from .central_bank_intelligence import CentralBankAnalyzer
            except ImportError:
                from central_bank_intelligence import CentralBankAnalyzer
            self._central_bank_analyzer = CentralBankAnalyzer()
        return self._central_bank_analyzer
    
    @property
    def monetary_policy_analyzer(self):
        """Lazy load monetary policy analyzer"""
        if self._monetary_policy_analyzer is None:
            try:
                from .monetary_policy_forensics import MonetaryPolicyAnalyzer
            except ImportError:
                from monetary_policy_forensics import MonetaryPolicyAnalyzer
            self._monetary_policy_analyzer = MonetaryPolicyAnalyzer()
        return self._monetary_policy_analyzer
    
    @property
    def system_mapper(self):
        """Lazy load system mapper"""
        if self._system_mapper is None:
            try:
                from .financial_system_mapper import FinancialSystemMapper
            except ImportError:
                from financial_system_mapper import FinancialSystemMapper
            self._system_mapper = FinancialSystemMapper()
        return self._system_mapper
    
    @property
    def crisis_analyzer(self):
        """Lazy load crisis analyzer"""
        if self._crisis_analyzer is None:
            try:
                from .crisis_forensics import CrisisForensicAnalyzer
            except ImportError:
                from crisis_forensics import CrisisForensicAnalyzer
            self._crisis_analyzer = CrisisForensicAnalyzer()
        return self._crisis_analyzer
    
    def start_investigation(
        self,
        case_name: str,
        investigation_type: str,
        targets: Dict[str, List[str]],
        lead_investigator: str = "System"
    ) -> str:
        """Start new financial intelligence investigation"""
        
        investigation_id = f"finint_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        investigation = FinancialIntelligenceInvestigation(
            investigation_id=investigation_id,
            case_name=case_name,
            investigation_type=investigation_type,
            start_date=datetime.now(),
            lead_investigator=lead_investigator,
            target_institutions=targets.get("institutions", []),
            target_central_banks=targets.get("central_banks", []),
            target_individuals=targets.get("individuals", []),
        )
        
        self.investigations[investigation_id] = investigation
        self.logger.info(f"Started investigation: {case_name} ({investigation_id})")
        
        return investigation_id
    
    def analyze_central_bank_network(
        self,
        investigation_id: str,
        central_banks: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze central bank institutional network
        
        Integrates with: central_bank_intelligence module
        """
        if investigation_id not in self.investigations:
            return {"error": "Investigation not found"}
        
        investigation = self.investigations[investigation_id]
        investigation.central_bank_analysis = True
        
        results = {
            "investigation_id": investigation_id,
            "central_banks_analyzed": [],
            "institutional_network": None,
        }
        
        # Analyze each central bank
        for cb_key in central_banks:
            analysis = self.central_bank_analyzer.analyze_institution(cb_key)
            results["central_banks_analyzed"].append(analysis)
            
            investigation.key_findings.append(
                f"Central Bank Analysis: {analysis.get('institution', 'Unknown')} - "
                f"Independence Score: {analysis.get('independence_score', 0):.1f}/100"
            )
        
        # Get network map
        network = self.central_bank_analyzer.institutional_network_map()
        results["institutional_network"] = network
        
        return results
    
    def investigate_crisis(
        self,
        investigation_id: str,
        crisis_id: str,
        include_bailouts: bool = True
    ) -> Dict[str, Any]:
        """
        Comprehensive crisis investigation
        
        Integrates with:
        - crisis_forensics (crisis analysis)
        - monetary_policy_forensics (intervention analysis)
        - financial_system_mapper (contagion pathways)
        """
        if investigation_id not in self.investigations:
            return {"error": "Investigation not found"}
        
        investigation = self.investigations[investigation_id]
        investigation.crisis_forensics = True
        
        # Crisis analysis
        crisis_analysis = self.crisis_analyzer.analyze_crisis(crisis_id)
        
        if "error" in crisis_analysis:
            return crisis_analysis
        
        # Policy response analysis
        policy_response = self.monetary_policy_analyzer.analyze_crisis_response(
            crisis_analysis.get("crisis_name", "")
        )
        
        # Bailout analysis
        bailout_analyses = []
        if include_bailouts:
            crisis = self.crisis_analyzer.crises.get(crisis_id)
            if crisis:
                for bailout_id, bailout in self.crisis_analyzer.bailouts.items():
                    if bailout.crisis_context == crisis_id:
                        bailout_analyses.append(
                            self.crisis_analyzer.analyze_bailout(bailout_id)
                        )
        
        # Update investigation findings
        investigation.key_findings.append(
            f"Crisis Analysis: {crisis_analysis.get('crisis_name')} - "
            f"Bailout Cost: ${crisis_analysis.get('policy_response', {}).get('total_bailout_bn', 0)}B"
        )
        
        return {
            "investigation_id": investigation_id,
            "crisis_analysis": crisis_analysis,
            "policy_response": policy_response,
            "bailout_analyses": bailout_analyses,
        }
    
    def map_institutional_contagion(
        self,
        investigation_id: str,
        source_institution: str
    ) -> Dict[str, Any]:
        """
        Map contagion pathways from institution failure
        
        Integrates with: financial_system_mapper
        """
        if investigation_id not in self.investigations:
            return {"error": "Investigation not found"}
        
        investigation = self.investigations[investigation_id]
        investigation.system_mapping = True
        
        # Contagion analysis
        contagion = self.system_mapper.map_contagion_pathways(source_institution)
        
        if "error" not in contagion:
            investigation.key_findings.append(
                f"Contagion Analysis: {source_institution} - "
                f"Direct Exposure: {contagion.get('direct_exposure_count', 0)} institutions, "
                f"Risk Level: {contagion.get('contagion_risk', 'UNKNOWN')}"
            )
        
        return {
            "investigation_id": investigation_id,
            "contagion_analysis": contagion,
        }
    
    def generate_investigation_report(self, investigation_id: str) -> Dict[str, Any]:
        """Generate comprehensive investigation report"""
        if investigation_id not in self.investigations:
            return {"error": "Investigation not found"}
        
        investigation = self.investigations[investigation_id]
        
        return {
            "investigation_id": investigation_id,
            "case_name": investigation.case_name,
            "type": investigation.investigation_type,
            "start_date": investigation.start_date,
            "lead_investigator": investigation.lead_investigator,
            
            "scope": {
                "target_institutions": investigation.target_institutions,
                "target_central_banks": investigation.target_central_banks,
                "target_individuals": investigation.target_individuals,
            },
            
            "modules_activated": {
                "central_bank_analysis": investigation.central_bank_analysis,
                "monetary_policy_analysis": investigation.monetary_policy_analysis,
                "crisis_forensics": investigation.crisis_forensics,
                "system_mapping": investigation.system_mapping,
                "regulatory_analysis": investigation.regulatory_analysis,
            },
            
            "evidence_collected": {
                "total_items": len(investigation.evidence_items),
                "financial_documents": len(investigation.financial_documents),
                "policy_documents": len(investigation.policy_documents),
            },
            
            "findings": {
                "key_findings": investigation.key_findings,
                "risk_assessment": investigation.risk_assessment,
                "recommendations": investigation.recommendations,
            }
        }


class OSINTFinancialFusion:
    """
    Bridge to existing OSINT modules
    
    Integrates financial intelligence with:
    - modules/osint/investigation_lifecycle
    - modules/osint/evidence_chain
    - modules/osint/social_network_analysis
    - modules/timeline/timeline_reconstruction
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def create_financial_investigation(
        self,
        case_name: str,
        targets: Dict[str, List[str]]
    ) -> Dict[str, Any]:
        """
        Create investigation linking financial intelligence to OSINT lifecycle
        
        Integrates with: modules/osint/investigation_lifecycle
        """
        try:
            from core.intelligence.osint.investigation_lifecycle import (
                InvestigationOrchestrator,
                InvestigationPriority
            )
            
            orchestrator = InvestigationOrchestrator()
            
            # Create OSINT investigation
            osint_inv_id = orchestrator.create_investigation(
                title=f"Financial Intelligence: {case_name}",
                description=f"Central bank and financial system investigation targeting: {targets}",
                priority=InvestigationPriority.HIGH,
                assigned_to="Financial Intelligence Team"
            )
            
            # Create financial intelligence investigation
            integrator = FinancialIntelligenceIntegrator()
            finint_inv_id = integrator.start_investigation(
                case_name=case_name,
                investigation_type="financial_osint",
                targets=targets
            )
            
            return {
                "osint_investigation_id": osint_inv_id,
                "finint_investigation_id": finint_inv_id,
                "status": "Investigation created and linked",
            }
        
        except ImportError as e:
            self.logger.warning(f"OSINT module not available: {e}")
            return {
                "error": "OSINT lifecycle module not available",
                "fallback": "Use standalone FinancialIntelligenceIntegrator"
            }
    
    def add_financial_evidence(
        self,
        osint_investigation_id: str,
        evidence_type: str,
        description: str,
        source_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Add financial evidence to OSINT evidence chain
        
        Integrates with: modules/osint/evidence_chain
        """
        try:
            from core.intelligence.osint.evidence_chain import EvidenceChain, EvidenceType, SourceInfo
            
            # Map financial evidence types
            evidence_type_map = {
                "central_bank_analysis": EvidenceType.DOCUMENT,
                "monetary_policy": EvidenceType.DOCUMENT,
                "crisis_forensics": EvidenceType.DOCUMENT,
                "institutional_network": EvidenceType.NETWORK_DATA,
            }
            
            chain = EvidenceChain(investigation_id=osint_investigation_id)
            
            # Add evidence
            evidence_id = chain.add_evidence(
                evidence_type=evidence_type_map.get(evidence_type, EvidenceType.DOCUMENT),
                description=description,
                source_info=SourceInfo(
                    url="",
                    collection_method="Financial Intelligence Analysis",
                    source_reliability="HIGH"
                ),
                metadata=source_data
            )
            
            return {
                "evidence_id": evidence_id,
                "investigation_id": osint_investigation_id,
                "status": "Evidence added to chain",
            }
        
        except ImportError as e:
            self.logger.warning(f"Evidence chain module not available: {e}")
            return {"error": "Evidence chain module not available"}


class ForensicAccountingBridge:
    """
    Bridge to forensic accounting modules
    
    Integrates with:
    - modules/forensic_accounting/financial_reporting
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def analyze_institution_financials(
        self,
        institution_name: str,
        financial_data: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Analyze institution financial health
        
        Integrates with: modules/forensic_accounting/financial_reporting
        """
        try:
            from core.intelligence.forensic_accounting.financial_reporting import (
                EarningsQualityAnalyzer
            )
            
            analyzer = EarningsQualityAnalyzer()
            quality_analysis = analyzer.analyze(financial_data)
            
            return {
                "institution": institution_name,
                "earnings_quality": quality_analysis,
                "integration": "forensic_accounting",
            }
        
        except ImportError as e:
            self.logger.warning(f"Forensic accounting module not available: {e}")
            return {"error": "Forensic accounting module not available"}


# Demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("FINANCIAL INTELLIGENCE INTEGRATION")
    print("Cross-Integration with OSINT, Forensic Accounting, and Timeline Modules")
    print("=" * 80)
    
    # Create integrated investigation
    integrator = FinancialIntelligenceIntegrator()
    
    inv_id = integrator.start_investigation(
        case_name="2008 Financial Crisis Forensic Analysis",
        investigation_type="crisis_forensics",
        targets={
            "institutions": ["JPMorgan", "Bank of America", "AIG"],
            "central_banks": ["fed", "ecb"],
            "individuals": []
        },
        lead_investigator="Financial Intelligence Team"
    )
    
    print(f"\n✅ Investigation Created: {inv_id}")
    
    # Central bank analysis
    print("\n" + "=" * 80)
    print("CENTRAL BANK NETWORK ANALYSIS")
    print("=" * 80)
    cb_analysis = integrator.analyze_central_bank_network(inv_id, ["fed", "ecb"])
    print(f"Analyzed {len(cb_analysis.get('central_banks_analyzed', []))} central banks")
    
    # Crisis investigation
    print("\n" + "=" * 80)
    print("CRISIS INVESTIGATION")
    print("=" * 80)
    crisis_inv = integrator.investigate_crisis(inv_id, "2008_gfc", include_bailouts=True)
    print(f"Crisis: {crisis_inv.get('crisis_analysis', {}).get('crisis_name')}")
    print(f"Bailouts analyzed: {len(crisis_inv.get('bailout_analyses', []))}")
    
    # Contagion mapping
    print("\n" + "=" * 80)
    print("CONTAGION PATHWAY MAPPING")
    print("=" * 80)
    contagion = integrator.map_institutional_contagion(inv_id, "jpm")
    print(f"Contagion analysis: {contagion.get('contagion_analysis', {}).get('contagion_risk')}")
    
    # Generate report
    print("\n" + "=" * 80)
    print("INVESTIGATION REPORT")
    print("=" * 80)
    report = integrator.generate_investigation_report(inv_id)
    print(f"\nCase: {report.get('case_name')}")
    print(f"Type: {report.get('type')}")
    print(f"\nKey Findings:")
    for finding in report.get('findings', {}).get('key_findings', []):
        print(f"  - {finding}")
    
    # OSINT Fusion
    print("\n" + "=" * 80)
    print("OSINT INTEGRATION TEST")
    print("=" * 80)
    fusion = OSINTFinancialFusion()
    osint_inv = fusion.create_financial_investigation(
        case_name="Test Financial OSINT",
        targets={"institutions": ["test_bank"], "central_banks": ["fed"]}
    )
    print(f"OSINT Integration: {osint_inv.get('status', 'Module not available')}")
