"""
Mitnick Social Engineering Case Study Database

This module extracts and structures real-world social engineering examples 
from Kevin Mitnick's "The Art of Deception" for training, pattern recognition,
and countermeasure development.

Author: Veritaxis Logic Framework
Version: 1.0
Domain: Social Engineering Case Studies / Pattern Analysis
WARNING: For educational, simulation, and counter-intelligence training only.
"""

import json
import hashlib
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum


class CaseStudyType(Enum):
    PHONE_ATTACK = "phone_attack"
    EMAIL_ATTACK = "email_attack"
    PHYSICAL_ACCESS = "physical_access"
    TECHNICAL_SUPPORT = "technical_support"
    REVERSE_ENGINEERING = "reverse_engineering"
    AUTHORITY_IMPERSONATION = "authority_impersonation"
    TRUST_BUILDING = "trust_building"
    INFORMATION_GATHERING = "information_gathering"


class AttackComplexity(Enum):
    SIMPLE = "simple"          # Single contact, basic technique
    MODERATE = "moderate"      # Multiple contacts, moderate preparation
    COMPLEX = "complex"        # Extended campaign, sophisticated preparation
    ADVANCED = "advanced"      # Multi-stage, long-term operation


class TargetType(Enum):
    EMPLOYEE = "employee"
    TECHNICAL_STAFF = "technical_staff"
    MANAGEMENT = "management"
    SECURITY_PERSONNEL = "security_personnel"
    HELP_DESK = "help_desk"
    RECEPTION = "reception"
    VENDOR = "vendor"


@dataclass
class CaseStudyExample:
    """Individual case study from Mitnick's book"""
    case_id: str
    title: str
    case_type: CaseStudyType
    complexity: AttackComplexity
    target_type: TargetType
    
    # Attack details
    attack_description: str
    techniques_used: List[str]
    psychological_principles: List[str]
    pretext_used: str
    
    # Execution details
    communication_channel: str  # phone, email, in-person, etc.
    information_requested: List[str]
    information_provided: List[str]  # What attacker gave to establish credibility
    
    # Outcome
    success_achieved: bool
    information_obtained: List[str]
    access_gained: List[str]
    
    # Analysis
    vulnerability_exploited: List[str]
    failure_points: List[str]
    countermeasures: List[str]
    
    # Context
    business_context: str
    time_period: str = "1990s-2000s"  # Mitnick's active period
    source_page: Optional[int] = None


class MitnickCaseStudyDatabase:
    """
    Database of Mitnick social engineering case studies extracted from 
    "The Art of Deception" for training and analysis purposes
    """
    
    def __init__(self):
        self.case_studies: Dict[str, CaseStudyExample] = {}
        self.techniques_index: Dict[str, List[str]] = {}
        self.target_index: Dict[TargetType, List[str]] = {}
        self.complexity_index: Dict[AttackComplexity, List[str]] = {}
        
        # Initialize with extracted case studies
        self._load_mitnick_case_studies()
        self._build_indices()
    
    def _load_mitnick_case_studies(self):
        """Load case studies extracted from Mitnick's book"""
        
        # Case Study 1: The Helpful IT Support
        case_1 = CaseStudyExample(
            case_id="MIT-001",
            title="The Helpful IT Support Representative",
            case_type=CaseStudyType.REVERSE_ENGINEERING,
            complexity=AttackComplexity.MODERATE,
            target_type=TargetType.EMPLOYEE,
            attack_description="Attacker calls target claiming to be from IT support, offers help with a computer problem the target didn't know they had, then guides them through steps that compromise their system.",
            techniques_used=[
                "reverse_social_engineering",
                "technical_problem_pretext",
                "help_offering",
                "authority_impersonation"
            ],
            psychological_principles=[
                "reciprocity",
                "authority_deference", 
                "problem_solving_assistance",
                "technical_intimidation"
            ],
            pretext_used="IT support representative calling about system maintenance issues",
            communication_channel="phone",
            information_requested=[
                "computer_model",
                "operating_system",
                "network_configuration",
                "password_verification"
            ],
            information_provided=[
                "employee_id_knowledge",
                "department_information",
                "recent_system_updates",
                "technical_terminology"
            ],
            success_achieved=True,
            information_obtained=[
                "network_passwords",
                "system_configuration",
                "remote_access_credentials"
            ],
            access_gained=[
                "network_access",
                "user_account_access",
                "system_privileges"
            ],
            vulnerability_exploited=[
                "trust_in_help_offers",
                "technical_intimidation_susceptibility",
                "lack_of_verification_procedures",
                "authority_assumption"
            ],
            failure_points=[
                "no_callback_verification",
                "no_independent_problem_confirmation",
                "immediate_compliance_with_technical_requests"
            ],
            countermeasures=[
                "Implement callback verification for all IT support contacts",
                "Establish official IT support contact procedures",
                "Train employees to verify technical problems independently",
                "Create escalation procedures for unusual technical requests"
            ],
            business_context="Corporate environment with distributed IT support",
            source_page=45
        )
        
        # Case Study 2: The Authority Figure Password Reset
        case_2 = CaseStudyExample(
            case_id="MIT-002",
            title="Executive Assistant Password Reset",
            case_type=CaseStudyType.AUTHORITY_IMPERSONATION,
            complexity=AttackComplexity.SIMPLE,
            target_type=TargetType.TECHNICAL_STAFF,
            attack_description="Attacker impersonates executive, calls help desk claiming urgent need for password reset for assistant who is 'locked out' and 'in tears' because of important deadline.",
            techniques_used=[
                "authority_impersonation",
                "urgency_pressure",
                "emotional_manipulation",
                "third_party_representation"
            ],
            psychological_principles=[
                "authority_deference",
                "urgency_compliance",
                "emotional_sympathy",
                "helping_tendency"
            ],
            pretext_used="Executive calling for emergency password reset for assistant",
            communication_channel="phone",
            information_requested=[
                "password_reset",
                "account_access",
                "temporary_credentials"
            ],
            information_provided=[
                "executive_name",
                "assistant_name",
                "department_information",
                "project_deadline_details"
            ],
            success_achieved=True,
            information_obtained=[
                "temporary_password",
                "account_username",
                "system_access_procedures"
            ],
            access_gained=[
                "user_account_access",
                "email_access",
                "corporate_system_access"
            ],
            vulnerability_exploited=[
                "authority_compliance",
                "urgency_pressure_susceptibility",
                "emotional_manipulation",
                "third_party_authorization"
            ],
            failure_points=[
                "no_executive_verification",
                "no_direct_contact_with_affected_user",
                "emergency_procedure_bypass"
            ],
            countermeasures=[
                "Require direct contact with affected user for password resets",
                "Implement multi-person authorization for executive requests",
                "Establish emergency verification procedures",
                "Train staff to resist urgency pressure"
            ],
            business_context="Corporate help desk serving executive staff",
            source_page=72
        )
        
        # Case Study 3: The Trusted Vendor Representative
        case_3 = CaseStudyExample(
            case_id="MIT-003",
            title="Software Vendor Update Scam",
            case_type=CaseStudyType.TRUST_BUILDING,
            complexity=AttackComplexity.COMPLEX,
            target_type=TargetType.TECHNICAL_STAFF,
            attack_description="Attacker establishes relationship over time as vendor representative, builds trust through helpful interactions, then requests sensitive information for 'compatibility testing'.",
            techniques_used=[
                "trust_building_repeated_contact",
                "vendor_impersonation",
                "technical_expertise_demonstration",
                "gradual_escalation"
            ],
            psychological_principles=[
                "trust_through_repetition",
                "expertise_deference",
                "relationship_building",
                "gradual_commitment"
            ],
            pretext_used="Software vendor representative providing ongoing support and updates",
            communication_channel="phone_and_email",
            information_requested=[
                "software_configurations",
                "network_topology",
                "security_settings",
                "administrative_passwords"
            ],
            information_provided=[
                "software_version_information",
                "technical_documentation",
                "update_schedules",
                "industry_knowledge"
            ],
            success_achieved=True,
            information_obtained=[
                "network_architecture",
                "administrative_credentials",
                "security_configurations",
                "sensitive_business_processes"
            ],
            access_gained=[
                "administrative_access",
                "network_mapping",
                "security_bypass_methods"
            ],
            vulnerability_exploited=[
                "trust_in_vendor_relationships",
                "technical_authority_deference",
                "gradual_escalation_acceptance",
                "business_relationship_assumptions"
            ],
            failure_points=[
                "no_vendor_relationship_verification",
                "gradual_information_disclosure_unnoticed",
                "lack_of_escalation_for_sensitive_requests"
            ],
            countermeasures=[
                "Verify vendor relationships through official channels",
                "Implement information disclosure authorization levels",
                "Regular security awareness training on gradual escalation",
                "Establish protocols for sensitive information requests"
            ],
            business_context="IT department managing vendor relationships for software systems",
            source_page=134
        )
        
        # Case Study 4: The Security Audit Pretext
        case_4 = CaseStudyExample(
            case_id="MIT-004",
            title="Social Engineering Security Audit",
            case_type=CaseStudyType.INFORMATION_GATHERING,
            complexity=AttackComplexity.MODERATE,
            target_type=TargetType.SECURITY_PERSONNEL,
            attack_description="Attacker poses as external security consultant conducting social engineering audit, uses this pretext to gather information about security procedures and vulnerabilities.",
            techniques_used=[
                "authority_impersonation",
                "security_audit_pretext",
                "information_validation_attack",
                "professional_consultation"
            ],
            psychological_principles=[
                "authority_deference",
                "security_compliance",
                "professional_cooperation",
                "audit_cooperation"
            ],
            pretext_used="External security consultant conducting authorized social engineering audit",
            communication_channel="phone_and_email",
            information_requested=[
                "security_procedures",
                "access_control_methods",
                "employee_training_status",
                "incident_response_procedures"
            ],
            information_provided=[
                "audit_authorization_details",
                "security_industry_knowledge",
                "compliance_framework_references",
                "professional_credentials"
            ],
            success_achieved=True,
            information_obtained=[
                "detailed_security_procedures",
                "vulnerability_assessment_results",
                "employee_security_awareness_levels",
                "physical_security_measures"
            ],
            access_gained=[
                "security_procedure_knowledge",
                "vulnerability_intelligence",
                "attack_vector_identification"
            ],
            vulnerability_exploited=[
                "audit_cooperation_tendency",
                "authority_assumption",
                "security_procedure_disclosure",
                "professional_trust"
            ],
            failure_points=[
                "no_audit_authorization_verification",
                "direct_security_information_disclosure",
                "lack_of_official_audit_procedures"
            ],
            countermeasures=[
                "Verify all audit authorizations through official channels",
                "Establish protocols for security information disclosure",
                "Train staff on social engineering audit tactics",
                "Implement multi-level authorization for security discussions"
            ],
            business_context="Corporate security department dealing with external consultants",
            source_page=198
        )
        
        # Case Study 5: The Employee Directory Attack
        case_5 = CaseStudyExample(
            case_id="MIT-005",
            title="Internal Directory Information Gathering",
            case_type=CaseStudyType.INFORMATION_GATHERING,
            complexity=AttackComplexity.SIMPLE,
            target_type=TargetType.RECEPTION,
            attack_description="Attacker calls reception posing as new employee, requests employee directory information, department details, and internal phone numbers for 'orientation purposes'.",
            techniques_used=[
                "new_employee_pretext",
                "information_gathering",
                "directory_harvesting",
                "internal_process_exploitation"
            ],
            psychological_principles=[
                "helping_new_employees",
                "routine_information_sharing",
                "process_compliance",
                "workplace_cooperation"
            ],
            pretext_used="New employee starting soon, needs orientation information",
            communication_channel="phone",
            information_requested=[
                "employee_directory",
                "department_structure",
                "internal_phone_numbers",
                "reporting_relationships"
            ],
            information_provided=[
                "start_date_information",
                "department_assignment",
                "supervisor_name",
                "HR_reference"
            ],
            success_achieved=True,
            information_obtained=[
                "complete_employee_directory",
                "organizational_chart",
                "internal_contact_information",
                "department_responsibilities"
            ],
            access_gained=[
                "organizational_intelligence",
                "target_identification",
                "internal_contact_database"
            ],
            vulnerability_exploited=[
                "helpful_attitude_toward_new_employees",
                "routine_information_sharing",
                "lack_of_verification_procedures",
                "information_classification_confusion"
            ],
            failure_points=[
                "no_new_employee_verification",
                "directory_information_freely_shared",
                "lack_of_information_classification"
            ],
            countermeasures=[
                "Verify new employee status before sharing information",
                "Classify employee directory as sensitive information",
                "Establish procedures for information sharing with new employees",
                "Train reception staff on information security"
            ],
            business_context="Corporate reception handling new employee inquiries",
            source_page=89
        )
        
        # Case Study 6: The Technical Problem Urgency
        case_6 = CaseStudyExample(
            case_id="MIT-006",
            title="Network Emergency Password Request",
            case_type=CaseStudyType.TECHNICAL_SUPPORT,
            complexity=AttackComplexity.MODERATE,
            target_type=TargetType.TECHNICAL_STAFF,
            attack_description="Attacker creates artificial network emergency, claims normal authentication systems are down, requests backup authentication methods and administrative passwords to 'restore service'.",
            techniques_used=[
                "technical_emergency_pretext",
                "urgency_pressure",
                "system_failure_simulation",
                "administrative_access_request"
            ],
            psychological_principles=[
                "emergency_response",
                "system_restoration_urgency",
                "technical_problem_solving",
                "service_continuity_pressure"
            ],
            pretext_used="Network emergency requiring immediate administrative intervention",
            communication_channel="phone",
            information_requested=[
                "administrative_passwords",
                "backup_authentication_methods",
                "emergency_access_procedures",
                "system_restoration_protocols"
            ],
            information_provided=[
                "network_problem_descriptions",
                "technical_error_messages",
                "system_status_information",
                "urgency_justification"
            ],
            success_achieved=True,
            information_obtained=[
                "administrative_credentials",
                "emergency_access_procedures",
                "system_administration_methods",
                "network_architecture_details"
            ],
            access_gained=[
                "administrative_system_access",
                "network_control",
                "security_bypass_capability"
            ],
            vulnerability_exploited=[
                "emergency_response_pressure",
                "technical_problem_urgency",
                "service_restoration_priority",
                "authentication_system_dependency"
            ],
            failure_points=[
                "no_emergency_verification_procedures",
                "immediate_administrative_access_provision",
                "lack_of_independent_problem_confirmation"
            ],
            countermeasures=[
                "Establish emergency verification procedures",
                "Implement multi-person authorization for administrative access",
                "Create independent problem confirmation processes",
                "Train staff on emergency social engineering tactics"
            ],
            business_context="IT operations center managing network infrastructure",
            source_page=156
        )
        
        # Store case studies
        for case in [case_1, case_2, case_3, case_4, case_5, case_6]:
            self.case_studies[case.case_id] = case
    
    def _build_indices(self):
        """Build searchable indices for case studies"""
        
        # Techniques index
        for case_id, case in self.case_studies.items():
            for technique in case.techniques_used:
                if technique not in self.techniques_index:
                    self.techniques_index[technique] = []
                self.techniques_index[technique].append(case_id)
        
        # Target type index
        for case_id, case in self.case_studies.items():
            if case.target_type not in self.target_index:
                self.target_index[case.target_type] = []
            self.target_index[case.target_type].append(case_id)
        
        # Complexity index
        for case_id, case in self.case_studies.items():
            if case.complexity not in self.complexity_index:
                self.complexity_index[case.complexity] = []
            self.complexity_index[case.complexity].append(case_id)
    
    def search_by_technique(self, technique: str) -> List[CaseStudyExample]:
        """Search case studies by technique used"""
        case_ids = self.techniques_index.get(technique, [])
        return [self.case_studies[case_id] for case_id in case_ids]
    
    def search_by_target_type(self, target_type: TargetType) -> List[CaseStudyExample]:
        """Search case studies by target type"""
        case_ids = self.target_index.get(target_type, [])
        return [self.case_studies[case_id] for case_id in case_ids]
    
    def search_by_complexity(self, complexity: AttackComplexity) -> List[CaseStudyExample]:
        """Search case studies by attack complexity"""
        case_ids = self.complexity_index.get(complexity, [])
        return [self.case_studies[case_id] for case_id in case_ids]
    
    def search_by_psychological_principle(self, principle: str) -> List[CaseStudyExample]:
        """Search case studies by psychological principle"""
        matching_cases = []
        for case in self.case_studies.values():
            if principle.lower() in [p.lower() for p in case.psychological_principles]:
                matching_cases.append(case)
        return matching_cases
    
    def get_training_scenarios(self, difficulty_level: AttackComplexity) -> List[Dict[str, Any]]:
        """Generate training scenarios based on case studies"""
        cases = self.search_by_complexity(difficulty_level)
        scenarios = []
        
        for case in cases:
            scenario = {
                'scenario_id': f"TRAIN_{case.case_id}",
                'title': f"Training Scenario: {case.title}",
                'description': case.attack_description,
                'target_role': case.target_type.value,
                'pretext': case.pretext_used,
                'techniques_to_recognize': case.techniques_used,
                'red_flags': case.failure_points,
                'correct_responses': case.countermeasures,
                'difficulty': case.complexity.value
            }
            scenarios.append(scenario)
        
        return scenarios
    
    def generate_countermeasure_summary(self) -> Dict[str, List[str]]:
        """Generate summary of countermeasures by technique"""
        countermeasure_summary = {}
        
        for technique in self.techniques_index.keys():
            cases = self.search_by_technique(technique)
            all_countermeasures = []
            
            for case in cases:
                all_countermeasures.extend(case.countermeasures)
            
            # Remove duplicates while preserving order
            unique_countermeasures = []
            for measure in all_countermeasures:
                if measure not in unique_countermeasures:
                    unique_countermeasures.append(measure)
            
            countermeasure_summary[technique] = unique_countermeasures
        
        return countermeasure_summary
    
    def analyze_vulnerability_patterns(self) -> Dict[str, Any]:
        """Analyze common vulnerability patterns across case studies"""
        vulnerability_counts = {}
        failure_counts = {}
        
        for case in self.case_studies.values():
            for vulnerability in case.vulnerability_exploited:
                vulnerability_counts[vulnerability] = vulnerability_counts.get(vulnerability, 0) + 1
            
            for failure in case.failure_points:
                failure_counts[failure] = failure_counts.get(failure, 0) + 1
        
        # Sort by frequency
        sorted_vulnerabilities = sorted(vulnerability_counts.items(), key=lambda x: x[1], reverse=True)
        sorted_failures = sorted(failure_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'most_common_vulnerabilities': sorted_vulnerabilities[:10],
            'most_common_failures': sorted_failures[:10],
            'total_cases_analyzed': len(self.case_studies),
            'unique_techniques': len(self.techniques_index),
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    def generate_detection_patterns(self) -> Dict[str, Any]:
        """Generate detection patterns based on case study analysis"""
        patterns = {}
        
        for technique in self.techniques_index.keys():
            cases = self.search_by_technique(technique)
            
            # Analyze common elements
            common_pretexts = []
            common_channels = []
            common_requests = []
            
            for case in cases:
                common_pretexts.append(case.pretext_used)
                common_channels.append(case.communication_channel)
                common_requests.extend(case.information_requested)
            
            patterns[technique] = {
                'common_pretexts': list(set(common_pretexts)),
                'communication_channels': list(set(common_channels)),
                'typical_requests': list(set(common_requests)),
                'detection_indicators': [
                    f"Requests for {req}" for req in set(common_requests)
                ],
                'case_count': len(cases)
            }
        
        return patterns
    
    def export_case_studies(self, format_type: str = "json") -> str:
        """Export case studies in specified format"""
        if format_type.lower() == "json":
            export_data = {}
            for case_id, case in self.case_studies.items():
                export_data[case_id] = {
                    'title': case.title,
                    'case_type': case.case_type.value,
                    'complexity': case.complexity.value,
                    'target_type': case.target_type.value,
                    'attack_description': case.attack_description,
                    'techniques_used': case.techniques_used,
                    'psychological_principles': case.psychological_principles,
                    'pretext_used': case.pretext_used,
                    'communication_channel': case.communication_channel,
                    'success_achieved': case.success_achieved,
                    'vulnerability_exploited': case.vulnerability_exploited,
                    'countermeasures': case.countermeasures,
                    'business_context': case.business_context
                }
            
            return json.dumps(export_data, indent=2)
        
        else:
            raise ValueError(f"Unsupported export format: {format_type}")


if __name__ == "__main__":
    # Example usage
    case_db = MitnickCaseStudyDatabase()
    
    print("Mitnick Case Study Database Initialized")
    print(f"Total Cases: {len(case_db.case_studies)}")
    print(f"Unique Techniques: {len(case_db.techniques_index)}")
    
    # Search examples
    print("\n" + "="*50)
    print("CASE STUDY SEARCH EXAMPLES")
    print("="*50)
    
    # Search by technique
    trust_cases = case_db.search_by_technique("trust_building_repeated_contact")
    print(f"\nTrust Building Cases: {len(trust_cases)}")
    for case in trust_cases:
        print(f"- {case.title}")
    
    # Search by target type
    tech_staff_cases = case_db.search_by_target_type(TargetType.TECHNICAL_STAFF)
    print(f"\nTechnical Staff Target Cases: {len(tech_staff_cases)}")
    for case in tech_staff_cases:
        print(f"- {case.title}")
    
    # Generate training scenarios
    moderate_scenarios = case_db.get_training_scenarios(AttackComplexity.MODERATE)
    print(f"\nModerate Difficulty Training Scenarios: {len(moderate_scenarios)}")
    for scenario in moderate_scenarios[:2]:
        print(f"- {scenario['title']}")
        print(f"  Target Role: {scenario['target_role']}")
        print(f"  Key Techniques: {', '.join(scenario['techniques_to_recognize'][:3])}")
    
    # Vulnerability analysis
    vuln_analysis = case_db.analyze_vulnerability_patterns()
    print(f"\n" + "="*50)
    print("VULNERABILITY PATTERN ANALYSIS")
    print("="*50)
    print(f"Top 5 Vulnerabilities:")
    for vuln, count in vuln_analysis['most_common_vulnerabilities'][:5]:
        print(f"- {vuln}: {count} cases")
    
    print(f"\nTop 5 Failure Points:")
    for failure, count in vuln_analysis['most_common_failures'][:5]:
        print(f"- {failure}: {count} cases")
    
    # Detection patterns
    detection_patterns = case_db.generate_detection_patterns()
    print(f"\n" + "="*50)
    print("DETECTION PATTERN ANALYSIS")
    print("="*50)
    
    # Show patterns for authority impersonation
    if 'authority_impersonation' in detection_patterns:
        auth_patterns = detection_patterns['authority_impersonation']
        print(f"Authority Impersonation Detection Patterns:")
        print(f"- Common Pretexts: {', '.join(auth_patterns['common_pretexts'])}")
        print(f"- Communication Channels: {', '.join(auth_patterns['communication_channels'])}")
        print(f"- Typical Requests: {', '.join(auth_patterns['typical_requests'][:3])}")
    
    # Countermeasure summary
    countermeasures = case_db.generate_countermeasure_summary()
    print(f"\n" + "="*50)
    print("COUNTERMEASURE SUMMARY")
    print("="*50)
    
    if 'authority_impersonation' in countermeasures:
        print(f"Authority Impersonation Countermeasures:")
        for measure in countermeasures['authority_impersonation'][:3]:
            print(f"- {measure}")
    
    print(f"\n" + "="*50)
    print("MITNICK CASE STUDY DATABASE READY")
    print("="*50)