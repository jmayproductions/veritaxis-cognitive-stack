"""
Legal Compliance Module

Chain of custody, legal documentation, and court-ready evidence preparation
for CSI OSINT operations. Ensures all evidence collection and analysis
meets legal standards and admissibility requirements.

Based on legal standards, court precedents, and forensic best practices.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set, Tuple, Union
from enum import Enum, auto
from datetime import datetime, timedelta
import json
import uuid
import hashlib
from pathlib import Path


class EvidenceState(Enum):
    """Evidence states in chain of custody"""
    COLLECTED = "collected"
    TRANSPORTED = "transported"
    STORED = "stored"
    ANALYZED = "analyzed"
    DUPLICATED = "duplicated"
    RETURNED = "returned"
    DESTROYED = "destroyed"
    ARCHIVED = "archived"


class LegalStandard(Enum):
    """Legal standards and frameworks"""
    FEDERAL_RULES_EVIDENCE = "federal_rules_evidence"
    DAUBERT_STANDARD = "daubert_standard"
    FRYE_STANDARD = "frye_standard"
    BEST_EVIDENCE_RULE = "best_evidence_rule"
    HEARSAY_RULE = "hearsay_rule"
    FOURTH_AMENDMENT = "fourth_amendment"
    MIRANDA_RIGHTS = "miranda_rights"
    CHAIN_OF_CUSTODY = "chain_of_custody"


class AdmissibilityFactor(Enum):
    """Factors affecting evidence admissibility"""
    RELEVANCE = "relevance"
    RELIABILITY = "reliability"
    AUTHENTICITY = "authenticity"
    CHAIN_OF_CUSTODY = "chain_of_custody"
    BEST_EVIDENCE = "best_evidence"
    HEARSAY_EXCEPTION = "hearsay_exception"
    EXPERT_QUALIFICATION = "expert_qualification"
    SCIENTIFIC_RELIABILITY = "scientific_reliability"


class ComplianceStatus(Enum):
    """Compliance verification status"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    UNDER_REVIEW = "under_review"
    PENDING_VERIFICATION = "pending_verification"
    CONDITIONALLY_COMPLIANT = "conditionally_compliant"


class CourtReadiness(Enum):
    """Court readiness levels"""
    NOT_READY = "not_ready"
    PARTIALLY_READY = "partially_ready"
    READY = "ready"
    FULLY_PREPARED = "fully_prepared"


class LegalJurisdiction(Enum):
    """Legal jurisdictions"""
    FEDERAL = "federal"
    STATE = "state"
    LOCAL = "local"
    INTERNATIONAL = "international"
    MILITARY = "military"


@dataclass
class ChainOfCustodyEntry:
    """Individual chain of custody entry"""
    entry_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    evidence_id: str = ""
    custodian_name: str = ""
    custodian_badge: str = ""
    custodian_signature: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    action_taken: str = ""
    evidence_state: EvidenceState = EvidenceState.COLLECTED
    location: str = ""
    witness_name: Optional[str] = None
    witness_signature: Optional[str] = None
    seal_number: Optional[str] = None
    condition_notes: str = ""
    transfer_reason: str = ""
    
    def validate_entry(self) -> bool:
        """Validate chain of custody entry"""
        required_fields = [
            self.evidence_id,
            self.custodian_name,
            self.custodian_badge,
            self.action_taken
        ]
        
        return all(field for field in required_fields)
    
    def generate_entry_hash(self) -> str:
        """Generate hash for entry integrity"""
        entry_data = f"{self.evidence_id}{self.custodian_name}{self.timestamp.isoformat()}{self.action_taken}"
        return hashlib.sha256(entry_data.encode()).hexdigest()


@dataclass
class ChainOfCustody:
    """Complete chain of custody record"""
    custody_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    evidence_id: str = ""
    case_number: str = ""
    initial_collector: str = ""
    collection_date: datetime = field(default_factory=datetime.now)
    custody_entries: List[ChainOfCustodyEntry] = field(default_factory=list)
    current_custodian: str = ""
    current_location: str = ""
    integrity_verified: bool = False
    custody_violations: List[str] = field(default_factory=list)
    
    def add_custody_entry(self, entry: ChainOfCustodyEntry) -> bool:
        """Add new custody entry"""
        if entry.validate_entry():
            self.custody_entries.append(entry)
            self.current_custodian = entry.custodian_name
            self.current_location = entry.location
            return True
        return False
    
    def verify_chain_integrity(self) -> bool:
        """Verify integrity of custody chain"""
        if not self.custody_entries:
            return False
        
        violations = []
        
        # Check for gaps in timeline
        for i in range(1, len(self.custody_entries)):
            current_entry = self.custody_entries[i]
            previous_entry = self.custody_entries[i-1]
            
            time_gap = (current_entry.timestamp - previous_entry.timestamp).total_seconds()
            
            # Flag gaps longer than 24 hours without documentation
            if time_gap > 86400 and not self.has_gap_documentation(previous_entry, current_entry):
                violations.append(f"Undocumented gap in custody from {previous_entry.timestamp} to {current_entry.timestamp}")
        
        # Check for required signatures
        for entry in self.custody_entries:
            if not entry.custodian_signature:
                violations.append(f"Missing custodian signature for entry {entry.entry_id}")
        
        # Check for state transitions
        if not self.verify_state_transitions():
            violations.append("Invalid evidence state transitions detected")
        
        self.custody_violations = violations
        self.integrity_verified = len(violations) == 0
        
        return self.integrity_verified
    
    def has_gap_documentation(self, previous: ChainOfCustodyEntry, current: ChainOfCustodyEntry) -> bool:
        """Check if gap between entries is documented"""
        # This would check for documentation explaining gaps
        return current.transfer_reason != ""
    
    def verify_state_transitions(self) -> bool:
        """Verify evidence state transitions are valid"""
        valid_transitions = {
            EvidenceState.COLLECTED: [EvidenceState.TRANSPORTED, EvidenceState.STORED, EvidenceState.ANALYZED],
            EvidenceState.TRANSPORTED: [EvidenceState.STORED, EvidenceState.ANALYZED],
            EvidenceState.STORED: [EvidenceState.ANALYZED, EvidenceState.DUPLICATED, EvidenceState.TRANSPORTED],
            EvidenceState.ANALYZED: [EvidenceState.STORED, EvidenceState.DUPLICATED, EvidenceState.RETURNED],
            EvidenceState.DUPLICATED: [EvidenceState.STORED, EvidenceState.ANALYZED],
            EvidenceState.RETURNED: [EvidenceState.ARCHIVED],
            EvidenceState.DESTROYED: [],
            EvidenceState.ARCHIVED: []
        }
        
        for i in range(1, len(self.custody_entries)):
            previous_state = self.custody_entries[i-1].evidence_state
            current_state = self.custody_entries[i].evidence_state
            
            if current_state not in valid_transitions.get(previous_state, []):
                return False
        
        return True
    
    def generate_custody_report(self) -> Dict[str, Any]:
        """Generate chain of custody report"""
        return {
            "custody_id": self.custody_id,
            "evidence_id": self.evidence_id,
            "case_number": self.case_number,
            "collection_date": self.collection_date.isoformat(),
            "total_entries": len(self.custody_entries),
            "current_custodian": self.current_custodian,
            "current_location": self.current_location,
            "integrity_verified": self.integrity_verified,
            "violations_count": len(self.custody_violations),
            "violations": self.custody_violations,
            "custody_timeline": [
                {
                    "timestamp": entry.timestamp.isoformat(),
                    "custodian": entry.custodian_name,
                    "action": entry.action_taken,
                    "state": entry.evidence_state.value,
                    "location": entry.location
                }
                for entry in self.custody_entries
            ]
        }


@dataclass
class LegalDocumentation:
    """Legal documentation and compliance tracking"""
    document_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    document_type: str = ""
    created_by: str = ""
    creation_date: datetime = field(default_factory=datetime.now)
    legal_standard: LegalStandard = LegalStandard.FEDERAL_RULES_EVIDENCE
    jurisdiction: LegalJurisdiction = LegalJurisdiction.FEDERAL
    compliance_checklist: Dict[str, bool] = field(default_factory=dict)
    admissibility_analysis: Dict[AdmissibilityFactor, Dict[str, Any]] = field(default_factory=dict)
    court_readiness: CourtReadiness = CourtReadiness.NOT_READY
    legal_requirements: List[str] = field(default_factory=list)
    compliance_notes: str = ""
    
    def assess_admissibility(self, evidence: Dict[str, Any]) -> Dict[AdmissibilityFactor, float]:
        """Assess evidence admissibility factors"""
        admissibility_scores = {}
        
        # Assess each admissibility factor
        for factor in AdmissibilityFactor:
            score = self.evaluate_admissibility_factor(factor, evidence)
            admissibility_scores[factor] = score
            
            # Store detailed analysis
            self.admissibility_analysis[factor] = {
                "score": score,
                "evaluation_notes": self.get_factor_evaluation_notes(factor, evidence),
                "improvement_recommendations": self.get_improvement_recommendations(factor, score)
            }
        
        return admissibility_scores
    
    def evaluate_admissibility_factor(self, factor: AdmissibilityFactor, evidence: Dict[str, Any]) -> float:
        """Evaluate specific admissibility factor"""
        if factor == AdmissibilityFactor.RELEVANCE:
            return self.assess_relevance(evidence)
        elif factor == AdmissibilityFactor.RELIABILITY:
            return self.assess_reliability(evidence)
        elif factor == AdmissibilityFactor.AUTHENTICITY:
            return self.assess_authenticity(evidence)
        elif factor == AdmissibilityFactor.CHAIN_OF_CUSTODY:
            return self.assess_chain_of_custody_compliance(evidence)
        elif factor == AdmissibilityFactor.BEST_EVIDENCE:
            return self.assess_best_evidence_compliance(evidence)
        elif factor == AdmissibilityFactor.HEARSAY_EXCEPTION:
            return self.assess_hearsay_compliance(evidence)
        elif factor == AdmissibilityFactor.EXPERT_QUALIFICATION:
            return self.assess_expert_qualification(evidence)
        elif factor == AdmissibilityFactor.SCIENTIFIC_RELIABILITY:
            return self.assess_scientific_reliability(evidence)
        else:
            return 0.5  # Default neutral score
    
    def assess_relevance(self, evidence: Dict[str, Any]) -> float:
        """Assess evidence relevance"""
        relevance_indicators = [
            evidence.get("relates_to_elements", False),
            evidence.get("probative_value", 0) > 0.5,
            evidence.get("unfair_prejudice", 0) < 0.3,
            evidence.get("materiality", 0) > 0.6
        ]
        
        return sum(relevance_indicators) / len(relevance_indicators)
    
    def assess_reliability(self, evidence: Dict[str, Any]) -> float:
        """Assess evidence reliability"""
        reliability_factors = [
            evidence.get("source_credibility", 0),
            evidence.get("collection_methodology_score", 0),
            evidence.get("verification_level", 0),
            evidence.get("corroboration_level", 0)
        ]
        
        return sum(reliability_factors) / len(reliability_factors)
    
    def assess_authenticity(self, evidence: Dict[str, Any]) -> float:
        """Assess evidence authenticity"""
        authenticity_factors = [
            evidence.get("hash_verified", False),
            evidence.get("digital_signature_valid", False),
            evidence.get("metadata_intact", False),
            evidence.get("tamper_evidence", True)  # True means no tampering
        ]
        
        return sum(authenticity_factors) / len(authenticity_factors)
    
    def assess_chain_of_custody_compliance(self, evidence: Dict[str, Any]) -> float:
        """Assess chain of custody compliance"""
        custody_factors = [
            evidence.get("chain_documented", False),
            evidence.get("chain_unbroken", False),
            evidence.get("custodian_signatures", False),
            evidence.get("transfer_documented", False)
        ]
        
        return sum(custody_factors) / len(custody_factors)
    
    def assess_best_evidence_compliance(self, evidence: Dict[str, Any]) -> float:
        """Assess best evidence rule compliance"""
        # Best evidence rule - original documents preferred
        if evidence.get("is_original", False):
            return 1.0
        elif evidence.get("original_unavailable_excuse", False):
            return 0.8
        elif evidence.get("is_duplicate", False):
            return 0.6
        else:
            return 0.3
    
    def assess_hearsay_compliance(self, evidence: Dict[str, Any]) -> float:
        """Assess hearsay rule compliance"""
        if not evidence.get("contains_hearsay", False):
            return 1.0
        elif evidence.get("hearsay_exception_applies", False):
            return 0.8
        else:
            return 0.2
    
    def assess_expert_qualification(self, evidence: Dict[str, Any]) -> float:
        """Assess expert qualification for scientific evidence"""
        if not evidence.get("requires_expert_testimony", False):
            return 1.0
        
        qualification_factors = [
            evidence.get("expert_education", False),
            evidence.get("expert_experience", False),
            evidence.get("expert_publications", False),
            evidence.get("expert_certification", False)
        ]
        
        return sum(qualification_factors) / len(qualification_factors)
    
    def assess_scientific_reliability(self, evidence: Dict[str, Any]) -> float:
        """Assess scientific reliability (Daubert factors)"""
        if not evidence.get("scientific_evidence", False):
            return 1.0
        
        daubert_factors = [
            evidence.get("peer_reviewed", False),
            evidence.get("known_error_rate", 0) < 0.05,
            evidence.get("general_acceptance", False),
            evidence.get("testable_hypothesis", False)
        ]
        
        return sum(daubert_factors) / len(daubert_factors)
    
    def get_factor_evaluation_notes(self, factor: AdmissibilityFactor, evidence: Dict[str, Any]) -> str:
        """Get evaluation notes for admissibility factor"""
        notes_map = {
            AdmissibilityFactor.RELEVANCE: "Evidence relevance assessed based on materiality and probative value",
            AdmissibilityFactor.RELIABILITY: "Reliability evaluated through source credibility and methodology",
            AdmissibilityFactor.AUTHENTICITY: "Authenticity verified through technical validation",
            AdmissibilityFactor.CHAIN_OF_CUSTODY: "Chain of custody documentation reviewed",
            AdmissibilityFactor.BEST_EVIDENCE: "Best evidence rule compliance evaluated",
            AdmissibilityFactor.HEARSAY_EXCEPTION: "Hearsay analysis and exception applicability reviewed",
            AdmissibilityFactor.EXPERT_QUALIFICATION: "Expert qualifications assessed for testimony",
            AdmissibilityFactor.SCIENTIFIC_RELIABILITY: "Scientific reliability evaluated using Daubert standard"
        }
        
        return notes_map.get(factor, "Standard evaluation performed")
    
    def get_improvement_recommendations(self, factor: AdmissibilityFactor, score: float) -> List[str]:
        """Get recommendations for improving admissibility"""
        if score >= 0.8:
            return ["Factor meets high admissibility standards"]
        elif score >= 0.6:
            return ["Factor meets basic admissibility requirements"]
        else:
            recommendations_map = {
                AdmissibilityFactor.RELEVANCE: [
                    "Strengthen connection between evidence and case elements",
                    "Document probative value more clearly",
                    "Address potential unfair prejudice concerns"
                ],
                AdmissibilityFactor.RELIABILITY: [
                    "Enhance source verification",
                    "Improve collection methodology documentation",
                    "Seek additional corroborating evidence"
                ],
                AdmissibilityFactor.AUTHENTICITY: [
                    "Implement stronger authentication measures",
                    "Verify digital signatures and hashes",
                    "Document metadata integrity"
                ],
                AdmissibilityFactor.CHAIN_OF_CUSTODY: [
                    "Complete chain of custody documentation",
                    "Obtain missing custodian signatures",
                    "Document all evidence transfers"
                ]
            }
            
            return recommendations_map.get(factor, ["Improve factor compliance"])
    
    def generate_admissibility_report(self) -> Dict[str, Any]:
        """Generate comprehensive admissibility report"""
        overall_score = 0.0
        if self.admissibility_analysis:
            scores = [analysis["score"] for analysis in self.admissibility_analysis.values()]
            overall_score = sum(scores) / len(scores)
        
        return {
            "document_id": self.document_id,
            "case_number": self.case_number,
            "legal_standard": self.legal_standard.value,
            "jurisdiction": self.jurisdiction.value,
            "overall_admissibility_score": overall_score,
            "court_readiness": self.court_readiness.value,
            "factor_analysis": {
                factor.value: {
                    "score": analysis["score"],
                    "notes": analysis["evaluation_notes"],
                    "recommendations": analysis["improvement_recommendations"]
                }
                for factor, analysis in self.admissibility_analysis.items()
            },
            "compliance_summary": self.compliance_checklist,
            "recommendations": self.generate_overall_recommendations(overall_score)
        }
    
    def generate_overall_recommendations(self, score: float) -> List[str]:
        """Generate overall recommendations based on admissibility score"""
        if score >= 0.9:
            return ["Evidence meets high admissibility standards", "Proceed with court presentation"]
        elif score >= 0.7:
            return ["Evidence meets basic admissibility requirements", "Minor improvements recommended"]
        elif score >= 0.5:
            return ["Evidence requires improvement before court presentation", "Address specific factor deficiencies"]
        else:
            return ["Evidence requires significant improvement", "Consider alternative evidence sources"]


@dataclass
class CourtPreparation:
    """Court preparation and presentation tools"""
    preparation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    evidence_items: List[str] = field(default_factory=list)
    expert_witnesses: List[Dict[str, Any]] = field(default_factory=list)
    demonstrative_aids: List[Dict[str, Any]] = field(default_factory=list)
    testimony_outlines: Dict[str, str] = field(default_factory=dict)
    anticipated_objections: List[Dict[str, Any]] = field(default_factory=list)
    foundation_requirements: Dict[str, List[str]] = field(default_factory=dict)
    presentation_order: List[str] = field(default_factory=list)
    backup_evidence: List[str] = field(default_factory=list)
    
    def prepare_evidence_presentation(self, evidence_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Prepare evidence for court presentation"""
        presentation_plan = {
            "evidence_order": self.determine_presentation_order(evidence_list),
            "foundation_scripts": self.generate_foundation_scripts(evidence_list),
            "demonstrative_aids": self.prepare_demonstrative_aids(evidence_list),
            "objection_responses": self.prepare_objection_responses(evidence_list),
            "backup_strategies": self.develop_backup_strategies(evidence_list)
        }
        
        return presentation_plan
    
    def determine_presentation_order(self, evidence_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Determine optimal order for evidence presentation"""
        # Sort by strength and logical flow
        sorted_evidence = sorted(evidence_list, key=lambda x: (
            x.get("strength_score", 0),
            x.get("chronological_order", 0),
            x.get("foundational_importance", 0)
        ), reverse=True)
        
        presentation_order = []
        for evidence in sorted_evidence:
            presentation_order.append({
                "evidence_id": evidence.get("id", ""),
                "presentation_priority": evidence.get("strength_score", 0),
                "estimated_time": evidence.get("presentation_time", 10),
                "foundation_requirements": evidence.get("foundation_requirements", []),
                "potential_objections": evidence.get("potential_objections", [])
            })
        
        return presentation_order
    
    def generate_foundation_scripts(self, evidence_list: List[Dict[str, Any]]) -> Dict[str, str]:
        """Generate foundation scripts for evidence"""
        scripts = {}
        
        for evidence in evidence_list:
            evidence_id = evidence.get("id", "")
            evidence_type = evidence.get("type", "")
            
            if evidence_type == "digital":
                scripts[evidence_id] = self.generate_digital_evidence_foundation(evidence)
            elif evidence_type == "physical":
                scripts[evidence_id] = self.generate_physical_evidence_foundation(evidence)
            elif evidence_type == "documentary":
                scripts[evidence_id] = self.generate_documentary_evidence_foundation(evidence)
            else:
                scripts[evidence_id] = self.generate_general_foundation(evidence)
        
        return scripts
    
    def generate_digital_evidence_foundation(self, evidence: Dict[str, Any]) -> str:
        """Generate foundation script for digital evidence"""
        script = f"""
Foundation for Digital Evidence - {evidence.get('description', 'Digital Item')}:

1. Identification and Collection:
   - "Officer, can you identify this exhibit?"
   - "How did you obtain this digital evidence?"
   - "What steps did you take to preserve the evidence?"

2. Chain of Custody:
   - "Has this evidence been in your custody since collection?"
   - "Can you describe the chain of custody?"
   - "Are there any gaps in the custody chain?"

3. Authentication:
   - "How can you verify this is the same evidence you collected?"
   - "What hash values or checksums were used?"
   - "Has the evidence been altered in any way?"

4. Technical Foundation:
   - "What tools were used to extract this evidence?"
   - "Are these tools generally accepted in the field?"
   - "What is your training and experience with these tools?"
"""
        return script
    
    def generate_physical_evidence_foundation(self, evidence: Dict[str, Any]) -> str:
        """Generate foundation script for physical evidence"""
        script = f"""
Foundation for Physical Evidence - {evidence.get('description', 'Physical Item')}:

1. Collection and Identification:
   - "Officer, where did you find this item?"
   - "Can you describe the condition when found?"
   - "What steps did you take to collect and preserve it?"

2. Chain of Custody:
   - "Has this item been in your custody since collection?"
   - "Who else has had access to this evidence?"
   - "Can you account for its whereabouts at all times?"

3. Authentication:
   - "How can you identify this as the same item you collected?"
   - "Are there any identifying marks or characteristics?"
   - "Has the item been altered since collection?"
"""
        return script
    
    def generate_documentary_evidence_foundation(self, evidence: Dict[str, Any]) -> str:
        """Generate foundation script for documentary evidence"""
        script = f"""
Foundation for Documentary Evidence - {evidence.get('description', 'Document')}:

1. Authentication:
   - "Can you identify this document?"
   - "How did you obtain this document?"
   - "Is this the original or a copy?"

2. Best Evidence Rule:
   - "Is the original document available?"
   - "If not, why is the original unavailable?"
   - "Is this a true and accurate copy?"

3. Relevance and Reliability:
   - "What does this document purport to be?"
   - "How does this document relate to the case?"
   - "Can you verify the authenticity of this document?"
"""
        return script
    
    def generate_general_foundation(self, evidence: Dict[str, Any]) -> str:
        """Generate general foundation script"""
        return f"General foundation for {evidence.get('description', 'evidence item')}"
    
    def prepare_demonstrative_aids(self, evidence_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prepare demonstrative aids for evidence presentation"""
        aids = []
        
        for evidence in evidence_list:
            if evidence.get("type") == "digital":
                aids.append({
                    "type": "digital_timeline",
                    "evidence_id": evidence.get("id"),
                    "description": "Timeline of digital activity",
                    "preparation_notes": "Create visual timeline showing sequence of digital events"
                })
            
            if evidence.get("location_data"):
                aids.append({
                    "type": "location_map",
                    "evidence_id": evidence.get("id"),
                    "description": "Geographic visualization",
                    "preparation_notes": "Prepare map showing evidence locations and movements"
                })
        
        return aids
    
    def prepare_objection_responses(self, evidence_list: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Prepare responses to anticipated objections"""
        responses = {}
        
        common_objections = {
            "relevance": [
                "Your Honor, this evidence directly relates to the elements of the offense",
                "The probative value outweighs any prejudicial effect",
                "This evidence helps establish the timeline of events"
            ],
            "hearsay": [
                "This falls under the business records exception",
                "This is not offered for the truth of the matter asserted",
                "This qualifies under the present sense impression exception"
            ],
            "authentication": [
                "The chain of custody has been properly established",
                "The witness has personal knowledge of the evidence",
                "Digital forensic tools have verified authenticity"
            ],
            "best_evidence": [
                "The original is unavailable through no fault of the proponent",
                "This is a duplicate made in the regular course of business",
                "The original has been lost or destroyed"
            ]
        }
        
        for evidence in evidence_list:
            evidence_id = evidence.get("id", "")
            responses[evidence_id] = []
            
            potential_objections = evidence.get("potential_objections", [])
            for objection in potential_objections:
                if objection in common_objections:
                    responses[evidence_id].extend(common_objections[objection])
        
        return responses
    
    def develop_backup_strategies(self, evidence_list: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Develop backup strategies for excluded evidence"""
        strategies = {}
        
        for evidence in evidence_list:
            evidence_id = evidence.get("id", "")
            backup_options = []
            
            # Alternative evidence sources
            if evidence.get("has_corroborating_evidence"):
                backup_options.append("Present corroborating evidence instead")
            
            # Modified presentation approach
            if evidence.get("can_be_presented_differently"):
                backup_options.append("Modify presentation approach to address objections")
            
            # Witness testimony alternative
            if evidence.get("witness_can_testify"):
                backup_options.append("Use witness testimony to introduce facts")
            
            strategies[evidence_id] = backup_options
        
        return strategies


@dataclass
class ComplianceMonitor:
    """Legal compliance monitoring and verification"""
    monitor_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    case_number: str = ""
    compliance_standards: List[LegalStandard] = field(default_factory=list)
    monitoring_checkpoints: List[str] = field(default_factory=list)
    compliance_status: Dict[str, ComplianceStatus] = field(default_factory=dict)
    violation_alerts: List[Dict[str, Any]] = field(default_factory=list)
    remediation_actions: List[Dict[str, Any]] = field(default_factory=list)
    audit_trail: List[Dict[str, Any]] = field(default_factory=list)
    
    def monitor_compliance(self, case_data: Dict[str, Any]) -> Dict[str, Any]:
        """Monitor ongoing compliance with legal standards"""
        compliance_report = {
            "overall_status": self.assess_overall_compliance(case_data),
            "standard_compliance": self.check_standard_compliance(case_data),
            "violations_detected": self.detect_violations(case_data),
            "recommendations": self.generate_compliance_recommendations(case_data)
        }
        
        # Update audit trail
        self.audit_trail.append({
            "timestamp": datetime.now().isoformat(),
            "assessment_type": "comprehensive_compliance_check",
            "results": compliance_report,
            "assessor": "automated_compliance_monitor"
        })
        
        return compliance_report
    
    def assess_overall_compliance(self, case_data: Dict[str, Any]) -> ComplianceStatus:
        """Assess overall compliance status"""
        compliance_scores = []
        
        for standard in self.compliance_standards:
            score = self.assess_standard_compliance(standard, case_data)
            compliance_scores.append(score)
        
        if not compliance_scores:
            return ComplianceStatus.UNDER_REVIEW
        
        average_score = sum(compliance_scores) / len(compliance_scores)
        
        if average_score >= 0.9:
            return ComplianceStatus.COMPLIANT
        elif average_score >= 0.7:
            return ComplianceStatus.CONDITIONALLY_COMPLIANT
        elif average_score >= 0.5:
            return ComplianceStatus.UNDER_REVIEW
        else:
            return ComplianceStatus.NON_COMPLIANT
    
    def check_standard_compliance(self, case_data: Dict[str, Any]) -> Dict[LegalStandard, float]:
        """Check compliance with specific legal standards"""
        compliance_scores = {}
        
        for standard in self.compliance_standards:
            score = self.assess_standard_compliance(standard, case_data)
            compliance_scores[standard] = score
            
            # Update compliance status
            if score >= 0.8:
                self.compliance_status[standard.value] = ComplianceStatus.COMPLIANT
            elif score >= 0.6:
                self.compliance_status[standard.value] = ComplianceStatus.CONDITIONALLY_COMPLIANT
            else:
                self.compliance_status[standard.value] = ComplianceStatus.NON_COMPLIANT
        
        return compliance_scores
    
    def assess_standard_compliance(self, standard: LegalStandard, case_data: Dict[str, Any]) -> float:
        """Assess compliance with specific legal standard"""
        if standard == LegalStandard.CHAIN_OF_CUSTODY:
            return self.assess_chain_of_custody_standard(case_data)
        elif standard == LegalStandard.FOURTH_AMENDMENT:
            return self.assess_fourth_amendment_compliance(case_data)
        elif standard == LegalStandard.FEDERAL_RULES_EVIDENCE:
            return self.assess_federal_rules_compliance(case_data)
        elif standard == LegalStandard.DAUBERT_STANDARD:
            return self.assess_daubert_compliance(case_data)
        else:
            return 0.7  # Default moderate compliance
    
    def assess_chain_of_custody_standard(self, case_data: Dict[str, Any]) -> float:
        """Assess chain of custody compliance"""
        evidence_items = case_data.get("evidence", [])
        
        if not evidence_items:
            return 1.0  # No evidence to evaluate
        
        compliant_items = 0
        
        for evidence in evidence_items:
            custody_data = evidence.get("chain_of_custody", {})
            
            if (custody_data.get("documented", False) and
                custody_data.get("unbroken", False) and
                custody_data.get("signed", False)):
                compliant_items += 1
        
        return compliant_items / len(evidence_items)
    
    def assess_fourth_amendment_compliance(self, case_data: Dict[str, Any]) -> float:
        """Assess Fourth Amendment compliance"""
        searches = case_data.get("searches_conducted", [])
        
        if not searches:
            return 1.0  # No searches to evaluate
        
        compliant_searches = 0
        
        for search in searches:
            if (search.get("warrant_obtained", False) or
                search.get("consent_given", False) or
                search.get("exigent_circumstances", False) or
                search.get("plain_view", False)):
                compliant_searches += 1
        
        return compliant_searches / len(searches)
    
    def assess_federal_rules_compliance(self, case_data: Dict[str, Any]) -> float:
        """Assess Federal Rules of Evidence compliance"""
        evidence_items = case_data.get("evidence", [])
        
        if not evidence_items:
            return 1.0
        
        compliant_items = 0
        
        for evidence in evidence_items:
            relevance_score = evidence.get("relevance_score", 0)
            reliability_score = evidence.get("reliability_score", 0)
            
            if relevance_score > 0.6 and reliability_score > 0.6:
                compliant_items += 1
        
        return compliant_items / len(evidence_items)
    
    def assess_daubert_compliance(self, case_data: Dict[str, Any]) -> float:
        """Assess Daubert standard compliance for scientific evidence"""
        scientific_evidence = [
            item for item in case_data.get("evidence", [])
            if item.get("type") == "scientific"
        ]
        
        if not scientific_evidence:
            return 1.0  # No scientific evidence to evaluate
        
        compliant_items = 0
        
        for evidence in scientific_evidence:
            daubert_factors = evidence.get("daubert_factors", {})
            
            factor_count = sum([
                daubert_factors.get("peer_reviewed", False),
                daubert_factors.get("testable", False),
                daubert_factors.get("low_error_rate", False),
                daubert_factors.get("generally_accepted", False)
            ])
            
            if factor_count >= 3:  # At least 3 out of 4 factors
                compliant_items += 1
        
        return compliant_items / len(scientific_evidence)
    
    def detect_violations(self, case_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect compliance violations"""
        violations = []
        
        # Check for chain of custody violations
        custody_violations = self.detect_custody_violations(case_data)
        violations.extend(custody_violations)
        
        # Check for search and seizure violations
        search_violations = self.detect_search_violations(case_data)
        violations.extend(search_violations)
        
        # Check for evidence admissibility issues
        admissibility_violations = self.detect_admissibility_violations(case_data)
        violations.extend(admissibility_violations)
        
        # Store violations for tracking
        self.violation_alerts.extend(violations)
        
        return violations
    
    def detect_custody_violations(self, case_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect chain of custody violations"""
        violations = []
        
        for evidence in case_data.get("evidence", []):
            custody_data = evidence.get("chain_of_custody", {})
            
            if not custody_data.get("documented", False):
                violations.append({
                    "type": "chain_of_custody_violation",
                    "evidence_id": evidence.get("id"),
                    "description": "Chain of custody not documented",
                    "severity": "high"
                })
            
            if custody_data.get("gaps_detected", False):
                violations.append({
                    "type": "chain_of_custody_violation",
                    "evidence_id": evidence.get("id"),
                    "description": "Gaps detected in chain of custody",
                    "severity": "medium"
                })
        
        return violations
    
    def detect_search_violations(self, case_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect search and seizure violations"""
        violations = []
        
        for search in case_data.get("searches_conducted", []):
            if (not search.get("warrant_obtained", False) and
                not search.get("consent_given", False) and
                not search.get("exigent_circumstances", False) and
                not search.get("exception_applies", False)):
                
                violations.append({
                    "type": "fourth_amendment_violation",
                    "search_id": search.get("id"),
                    "description": "Search conducted without warrant or applicable exception",
                    "severity": "critical"
                })
        
        return violations
    
    def detect_admissibility_violations(self, case_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect evidence admissibility violations"""
        violations = []
        
        for evidence in case_data.get("evidence", []):
            if evidence.get("relevance_score", 0) < 0.3:
                violations.append({
                    "type": "admissibility_violation",
                    "evidence_id": evidence.get("id"),
                    "description": "Evidence lacks sufficient relevance",
                    "severity": "medium"
                })
            
            if evidence.get("authenticity_verified", True) == False:
                violations.append({
                    "type": "admissibility_violation",
                    "evidence_id": evidence.get("id"),
                    "description": "Evidence authenticity not verified",
                    "severity": "high"
                })
        
        return violations
    
    def generate_compliance_recommendations(self, case_data: Dict[str, Any]) -> List[str]:
        """Generate compliance improvement recommendations"""
        recommendations = []
        
        # Analyze violations and suggest remediation
        violation_types = set(v["type"] for v in self.violation_alerts)
        
        if "chain_of_custody_violation" in violation_types:
            recommendations.append("Complete chain of custody documentation for all evidence")
            recommendations.append("Obtain missing custodian signatures")
        
        if "fourth_amendment_violation" in violation_types:
            recommendations.append("Review search procedures and warrant requirements")
            recommendations.append("Provide additional training on constitutional requirements")
        
        if "admissibility_violation" in violation_types:
            recommendations.append("Strengthen evidence authentication procedures")
            recommendations.append("Improve relevance documentation")
        
        # General recommendations based on compliance scores
        overall_compliance = self.assess_overall_compliance(case_data)
        
        if overall_compliance == ComplianceStatus.NON_COMPLIANT:
            recommendations.append("Conduct comprehensive case review")
            recommendations.append("Consider case restructuring or additional evidence collection")
        
        return recommendations


# Utility functions for legal compliance

def create_chain_of_custody(evidence_id: str, initial_collector: str, case_number: str) -> ChainOfCustody:
    """Create new chain of custody record"""
    custody = ChainOfCustody(
        evidence_id=evidence_id,
        case_number=case_number,
        initial_collector=initial_collector
    )
    
    # Add initial collection entry
    initial_entry = ChainOfCustodyEntry(
        evidence_id=evidence_id,
        custodian_name=initial_collector,
        action_taken="initial_collection",
        evidence_state=EvidenceState.COLLECTED
    )
    
    custody.add_custody_entry(initial_entry)
    return custody


def assess_evidence_admissibility(evidence: Dict[str, Any], 
                                legal_standard: LegalStandard = LegalStandard.FEDERAL_RULES_EVIDENCE) -> Dict[str, Any]:
    """Assess evidence admissibility under specified legal standard"""
    documentation = LegalDocumentation(legal_standard=legal_standard)
    admissibility_scores = documentation.assess_admissibility(evidence)
    
    return documentation.generate_admissibility_report()


def prepare_court_presentation(case_number: str, evidence_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Prepare comprehensive court presentation package"""
    preparation = CourtPreparation(case_number=case_number)
    presentation_plan = preparation.prepare_evidence_presentation(evidence_list)
    
    return presentation_plan


def monitor_case_compliance(case_number: str, case_data: Dict[str, Any], 
                          standards: List[LegalStandard] = None) -> Dict[str, Any]:
    """Monitor case compliance with legal standards"""
    if standards is None:
        standards = [
            LegalStandard.CHAIN_OF_CUSTODY,
            LegalStandard.FOURTH_AMENDMENT,
            LegalStandard.FEDERAL_RULES_EVIDENCE
        ]
    
    monitor = ComplianceMonitor(case_number=case_number, compliance_standards=standards)
    compliance_report = monitor.monitor_compliance(case_data)
    
    return compliance_report