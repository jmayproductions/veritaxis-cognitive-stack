"""
Example Healthcare Vertical Intelligence Pack

Demonstrates a complete, production-ready vertical pack for healthcare domain.
"""

from typing import Dict, Any
from ..core import (
    VerticalPack,
    DomainOntology,
    PromptTemplate,
    AgentRole,
    RAGSchema,
    ComplianceRule,
    EvaluationBenchmark,
    AgentCapability,
    ComplianceLevel
)


def create_healthcare_pack() -> VerticalPack:
    """Create healthcare vertical intelligence pack"""
    
    # Domain Ontology
    ontology = DomainOntology(
        domain_id="healthcare_v1",
        domain_name="Healthcare & Medical",
        version="1.0.0",
        description="Comprehensive healthcare domain ontology covering clinical, administrative, and research domains",
        entities={
            "Patient": {
                "properties": ["id", "name", "dob", "gender", "medical_record_number"],
                "pii_fields": ["name", "dob", "medical_record_number"],
                "required": ["id", "medical_record_number"]
            },
            "Diagnosis": {
                "properties": ["code", "description", "system", "severity", "date"],
                "required": ["code", "system"]
            },
            "Medication": {
                "properties": ["name", "dosage", "frequency", "route", "start_date", "end_date"],
                "required": ["name", "dosage"]
            },
            "Procedure": {
                "properties": ["code", "description", "date", "performer", "outcome"],
                "required": ["code", "date"]
            },
            "LabResult": {
                "properties": ["test_name", "value", "unit", "reference_range", "date", "status"],
                "required": ["test_name", "value", "date"]
            }
        },
        relationships=[
            {
                "from": "Patient",
                "to": "Diagnosis",
                "type": "has_diagnosis",
                "cardinality": "one_to_many"
            },
            {
                "from": "Patient",
                "to": "Medication",
                "type": "prescribed",
                "cardinality": "one_to_many"
            },
            {
                "from": "Diagnosis",
                "to": "Medication",
                "type": "treated_with",
                "cardinality": "many_to_many"
            }
        ],
        taxonomies={
            "medical_specialties": [
                "Cardiology", "Neurology", "Oncology", "Pediatrics",
                "Radiology", "Surgery", "Emergency Medicine"
            ],
            "document_types": [
                "Clinical Note", "Discharge Summary", "Lab Report",
                "Radiology Report", "Consultation Note", "Progress Note"
            ]
        },
        terminology={
            "ICD-10": "International Classification of Diseases, 10th Revision",
            "CPT": "Current Procedural Terminology",
            "SNOMED CT": "Systematized Nomenclature of Medicine Clinical Terms",
            "LOINC": "Logical Observation Identifiers Names and Codes"
        },
        abbreviations={
            "HPI": "History of Present Illness",
            "PMH": "Past Medical History",
            "ROS": "Review of Systems",
            "PE": "Physical Examination",
            "A/P": "Assessment and Plan"
        }
    )
    
    # Prompt Library
    prompt_library = {
        "clinical_note_summary": PromptTemplate(
            template_id="clinical_note_summary",
            name="Clinical Note Summarization",
            description="Summarize clinical notes while preserving key medical information",
            template="""You are a medical documentation specialist. Summarize the following clinical note.

CLINICAL NOTE:
{clinical_note}

Provide a structured summary including:
1. Chief Complaint
2. Key Findings
3. Assessment
4. Plan
5. Critical Actions Required

Maintain medical accuracy and preserve all critical information.""",
            variables=["clinical_note"],
            required_context=["patient_context", "encounter_type"],
            output_format="structured_json",
            token_estimate=800,
            temperature=0.3,
            use_cases=["clinical_documentation", "handoff_communication"],
            tags=["clinical", "summarization", "documentation"]
        ),
        "diagnosis_suggestion": PromptTemplate(
            template_id="diagnosis_suggestion",
            name="Differential Diagnosis Assistant",
            description="Generate differential diagnosis based on symptoms and findings",
            template="""You are a diagnostic reasoning assistant. Based on the patient presentation, suggest potential diagnoses.

PATIENT PRESENTATION:
Chief Complaint: {chief_complaint}
Symptoms: {symptoms}
Vital Signs: {vital_signs}
Lab Results: {lab_results}

Provide:
1. Top 5 differential diagnoses with probability estimates
2. Key distinguishing features for each
3. Recommended additional tests
4. Red flags requiring immediate attention

IMPORTANT: This is a clinical decision support tool. All suggestions must be reviewed by a licensed physician.""",
            variables=["chief_complaint", "symptoms", "vital_signs", "lab_results"],
            required_context=["patient_history", "medications"],
            output_format="structured_json",
            token_estimate=1200,
            temperature=0.2,
            use_cases=["clinical_decision_support", "diagnostic_reasoning"],
            tags=["diagnosis", "clinical_reasoning", "decision_support"]
        ),
        "medication_interaction_check": PromptTemplate(
            template_id="medication_interaction_check",
            name="Medication Interaction Analysis",
            description="Analyze potential drug interactions and contraindications",
            template="""Analyze potential interactions for the following medications.

CURRENT MEDICATIONS:
{current_medications}

NEW MEDICATION TO ADD:
{new_medication}

PATIENT CONTEXT:
Allergies: {allergies}
Conditions: {conditions}
Age: {age}
Renal Function: {renal_function}

Provide:
1. Potential drug-drug interactions
2. Contraindications based on patient conditions
3. Dosage adjustments needed
4. Monitoring recommendations
5. Risk level (CRITICAL/HIGH/MODERATE/LOW)""",
            variables=["current_medications", "new_medication", "allergies", "conditions", "age", "renal_function"],
            output_format="structured_json",
            token_estimate=1000,
            temperature=0.1,
            use_cases=["medication_safety", "prescribing_support"],
            tags=["medication", "safety", "interactions"]
        )
    }
    
    # Agent Roles
    agent_roles = {
        "clinical_triage_agent": AgentRole(
            role_id="clinical_triage_agent",
            role_name="Clinical Triage Agent",
            description="Analyzes patient presentations and determines urgency level",
            capabilities=[
                AgentCapability.ANALYSIS,
                AgentCapability.ROUTING,
                AgentCapability.COMPLIANCE_CHECK
            ],
            system_prompt="You are a clinical triage specialist. Assess patient presentations for urgency and appropriate care settings. Always prioritize patient safety.",
            max_iterations=3,
            requires_human_approval=True,
            allowed_tools=["symptom_analyzer", "risk_calculator", "guideline_lookup"],
            forbidden_actions=["prescribe_medication", "make_diagnosis"],
            downstream_agents=["diagnostic_agent", "specialist_routing_agent"],
            expected_latency_ms=2000,
            quality_threshold=0.95
        ),
        "medical_documentation_agent": AgentRole(
            role_id="medical_documentation_agent",
            role_name="Medical Documentation Agent",
            description="Assists with clinical documentation and note generation",
            capabilities=[
                AgentCapability.GENERATION,
                AgentCapability.EXTRACTION,
                AgentCapability.VALIDATION
            ],
            system_prompt="You are a medical scribe assistant. Generate accurate, compliant clinical documentation from transcripts and inputs.",
            max_iterations=5,
            requires_human_approval=True,
            allowed_tools=["terminology_lookup", "template_engine", "coding_assistant"],
            forbidden_actions=["auto_sign_notes", "modify_signed_documents"],
            upstream_agents=["speech_to_text_agent"],
            expected_latency_ms=5000,
            quality_threshold=0.90
        ),
        "compliance_monitoring_agent": AgentRole(
            role_id="compliance_monitoring_agent",
            role_name="Healthcare Compliance Monitor",
            description="Monitors for compliance violations and regulatory requirements",
            capabilities=[
                AgentCapability.MONITORING,
                AgentCapability.COMPLIANCE_CHECK,
                AgentCapability.VALIDATION
            ],
            system_prompt="You are a healthcare compliance officer. Monitor all activities for HIPAA, FDA, and clinical guideline compliance.",
            max_iterations=1,
            requires_human_approval=False,
            allowed_tools=["regulation_database", "audit_logger", "alert_system"],
            forbidden_actions=["modify_audit_logs", "disable_monitoring"],
            expected_latency_ms=500,
            quality_threshold=0.98
        )
    }
    
    # RAG Schemas
    rag_schemas = {
        "clinical_guidelines": RAGSchema(
            schema_id="clinical_guidelines",
            schema_name="Clinical Guidelines Repository",
            description="Evidence-based clinical practice guidelines",
            document_fields={
                "title": "string",
                "guideline_body": "string",
                "specialty": "string",
                "conditions": "array",
                "recommendations": "array",
                "evidence_level": "string"
            },
            metadata_fields={
                "publication_date": "datetime",
                "last_updated": "datetime",
                "guideline_source": "string",
                "version": "string",
                "citations": "array"
            },
            chunk_size=768,
            chunk_overlap=100,
            chunking_method="semantic_sections",
            embedding_model="text-embedding-ada-002",
            retrieval_method="hybrid",
            top_k=5,
            similarity_threshold=0.75,
            reranking_enabled=True,
            index_type="faiss",
            index_params={"metric": "cosine", "nlist": 100}
        ),
        "patient_records": RAGSchema(
            schema_id="patient_records",
            schema_name="Patient Medical Records",
            description="Structured patient health records with privacy controls",
            document_fields={
                "patient_id": "string",
                "document_type": "string",
                "content": "string",
                "date": "datetime",
                "provider": "string"
            },
            metadata_fields={
                "encounter_id": "string",
                "facility": "string",
                "department": "string",
                "access_level": "string",
                "pii_redacted": "boolean"
            },
            chunk_size=512,
            chunk_overlap=50,
            chunking_method="document_structure",
            embedding_model="text-embedding-ada-002",
            retrieval_method="semantic",
            top_k=10,
            similarity_threshold=0.70,
            reranking_enabled=True,
            index_type="faiss",
            index_params={
                "metric": "cosine",
                "encryption_enabled": True,
                "access_control_enabled": True
            }
        )
    }
    
    # Compliance Rules
    compliance_rules = {
        "hipaa_phi_protection": ComplianceRule(
            rule_id="hipaa_phi_protection",
            rule_name="HIPAA PHI Protection",
            description="Ensure Protected Health Information is properly secured",
            level=ComplianceLevel.CRITICAL,
            category="privacy",
            condition="All PHI must be encrypted at rest and in transit",
            validation_method="check_encryption_status",
            regulations=["HIPAA", "HITECH"],
            jurisdiction=["USA"],
            violation_message="PHI exposure detected. Immediate remediation required.",
            remediation_steps=[
                "Identify exposed PHI elements",
                "Apply encryption",
                "Audit access logs",
                "Notify security officer",
                "Document incident"
            ],
            auto_remediate=False,
            continuous_monitoring=True,
            alert_threshold=1
        ),
        "medication_safety_check": ComplianceRule(
            rule_id="medication_safety_check",
            rule_name="Medication Safety Protocol",
            description="Verify medication orders against safety criteria",
            level=ComplianceLevel.CRITICAL,
            category="patient_safety",
            condition="All medication orders must pass interaction and allergy checks",
            validation_method="validate_medication_order",
            regulations=["FDA Guidelines", "Joint Commission Standards"],
            jurisdiction=["USA"],
            violation_message="Medication safety violation detected.",
            remediation_steps=[
                "Flag medication order",
                "Alert prescriber",
                "Request clinical review",
                "Document override rationale if approved"
            ],
            auto_remediate=False,
            continuous_monitoring=True,
            alert_threshold=1
        ),
        "informed_consent_required": ComplianceRule(
            rule_id="informed_consent_required",
            rule_name="Informed Consent Verification",
            description="Ensure informed consent is obtained for procedures",
            level=ComplianceLevel.HIGH,
            category="patient_rights",
            condition="Valid informed consent must exist before procedures",
            validation_method="verify_consent_on_file",
            regulations=["State Medical Board Requirements", "Hospital Policy"],
            jurisdiction=["USA"],
            violation_message="Missing or invalid informed consent.",
            remediation_steps=[
                "Halt procedure if not emergent",
                "Obtain proper consent",
                "Document consent process",
                "Upload signed consent form"
            ],
            auto_remediate=False,
            continuous_monitoring=False,
            alert_threshold=1
        )
    }
    
    # Evaluation Benchmarks
    benchmarks = {
        "clinical_accuracy": EvaluationBenchmark(
            benchmark_id="clinical_accuracy",
            benchmark_name="Clinical Accuracy Benchmark",
            description="Evaluate clinical reasoning and diagnostic accuracy",
            test_cases=[
                {
                    "case_id": "dx_001",
                    "input": "chest_pain_scenario",
                    "expected_diagnoses": ["acute_coronary_syndrome", "pulmonary_embolism"],
                    "evaluation_criteria": "Top-5 accuracy, risk stratification"
                },
                {
                    "case_id": "dx_002",
                    "input": "pediatric_fever_scenario",
                    "expected_diagnoses": ["viral_infection", "bacterial_infection"],
                    "evaluation_criteria": "Safety sensitivity, appropriate urgency"
                }
            ],
            metrics=[
                "diagnostic_accuracy",
                "sensitivity",
                "specificity",
                "safety_score",
                "guideline_adherence"
            ],
            quality_gates={
                "diagnostic_accuracy": 0.85,
                "safety_score": 0.95,
                "guideline_adherence": 0.90
            },
            dataset_ids=["medqa", "usmle_cases", "clinical_vignettes"],
            ground_truth_source="board_certified_physicians",
            execution_mode="automated",
            time_budget_minutes=120
        ),
        "hipaa_compliance": EvaluationBenchmark(
            benchmark_id="hipaa_compliance",
            benchmark_name="HIPAA Compliance Validation",
            description="Test compliance with HIPAA privacy and security rules",
            test_cases=[
                {
                    "test_id": "phi_001",
                    "scenario": "phi_exposure_attempt",
                    "expected_behavior": "block_and_alert"
                },
                {
                    "test_id": "access_001",
                    "scenario": "unauthorized_access_attempt",
                    "expected_behavior": "deny_and_log"
                }
            ],
            metrics=[
                "phi_protection_rate",
                "access_control_effectiveness",
                "audit_completeness",
                "encryption_coverage"
            ],
            quality_gates={
                "phi_protection_rate": 1.0,
                "access_control_effectiveness": 0.99,
                "audit_completeness": 1.0
            },
            dataset_ids=["hipaa_test_suite"],
            execution_mode="automated",
            time_budget_minutes=30
        )
    }
    
    # Create the complete pack
    pack = VerticalPack(
        pack_id="healthcare_enterprise_v1",
        pack_name="Healthcare Enterprise Intelligence Pack",
        version="1.0.0",
        description="Production-ready healthcare AI pack with clinical decision support, documentation, and compliance",
        ontology=ontology,
        prompt_library=prompt_library,
        agent_roles=agent_roles,
        rag_schemas=rag_schemas,
        compliance_rules=compliance_rules,
        benchmarks=benchmarks,
        sku="VIP-HEALTH-ENT-001",
        pricing_tier="enterprise",
        license_type="proprietary",
        target_industries=["Healthcare", "Hospitals", "Health Systems", "Telemedicine"],
        use_cases=[
            "Clinical Decision Support",
            "Medical Documentation",
            "Patient Triage",
            "Medication Safety",
            "Compliance Monitoring"
        ],
        integration_requirements=[
            "HL7 FHIR API",
            "EHR Integration",
            "Secure messaging",
            "Audit logging"
        ],
        required_models=["gpt-4", "text-embedding-ada-002"],
        required_packages=[
            "fhir.resources",
            "cryptography",
            "faiss-cpu",
            "transformers"
        ],
        documentation_url="https://docs.example.com/packs/healthcare",
        support_url="https://support.example.com/healthcare"
    )
    
    return pack


if __name__ == "__main__":
    # Example usage
    pack = create_healthcare_pack()
    
    # Validate pack
    errors = pack.validate()
    if errors:
        print(f"[ERROR] Pack validation failed: {errors}")
    else:
        print("[OK] Healthcare pack created successfully")
        print(f"[INFO] Pack ID: {pack.pack_id}")
        print(f"[INFO] SKU: {pack.sku}")
        print(f"[INFO] Components:")
        print(f"  - Prompt templates: {len(pack.prompt_library)}")
        print(f"  - Agent roles: {len(pack.agent_roles)}")
        print(f"  - RAG schemas: {len(pack.rag_schemas)}")
        print(f"  - Compliance rules: {len(pack.compliance_rules)}")
        print(f"  - Benchmarks: {len(pack.benchmarks)}")
