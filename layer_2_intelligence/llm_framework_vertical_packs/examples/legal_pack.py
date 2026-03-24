"""
Example Legal Services Vertical Intelligence Pack
"""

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


def create_legal_services_pack() -> VerticalPack:
    """Create legal services vertical intelligence pack"""
    
    ontology = DomainOntology(
        domain_id="legal_services_v1",
        domain_name="Legal Services & Law",
        version="1.0.0",
        description="Legal domain covering contracts, litigation, compliance, and legal research",
        entities={
            "Contract": {
                "properties": ["id", "parties", "effective_date", "terms", "status"],
                "required": ["id", "parties", "effective_date"]
            },
            "Case": {
                "properties": ["case_number", "jurisdiction", "parties", "status", "filing_date"],
                "required": ["case_number", "jurisdiction"]
            },
            "Statute": {
                "properties": ["citation", "title", "text", "jurisdiction", "effective_date"],
                "required": ["citation", "jurisdiction"]
            }
        },
        taxonomies={
            "practice_areas": ["Corporate", "Litigation", "IP", "Tax", "Real Estate", "Employment"],
            "document_types": ["Contract", "Brief", "Motion", "Opinion", "Statute"]
        },
        terminology={
            "MSJ": "Motion for Summary Judgment",
            "MTD": "Motion to Dismiss",
            "SOL": "Statute of Limitations"
        }
    )
    
    prompt_library = {
        "contract_analysis": PromptTemplate(
            template_id="contract_analysis",
            name="Contract Risk Analysis",
            description="Analyze contracts for risks and obligations",
            template="""Analyze the following contract for legal risks.

CONTRACT:
{contract_text}

Identify:
1. Key obligations for each party
2. Potential risks and liabilities
3. Unusual or concerning clauses
4. Compliance issues
5. Recommendations""",
            variables=["contract_text"],
            output_format="structured_json",
            temperature=0.2,
            use_cases=["contract_review", "due_diligence"],
            tags=["contract", "risk", "analysis"]
        )
    }
    
    agent_roles = {
        "contract_reviewer": AgentRole(
            role_id="contract_reviewer",
            role_name="Contract Review Agent",
            description="Automated contract analysis and review",
            capabilities=[AgentCapability.ANALYSIS, AgentCapability.EXTRACTION],
            system_prompt="You are a contract review specialist. Analyze agreements for risks and obligations.",
            requires_human_approval=True
        )
    }
    
    rag_schemas = {
        "case_law": RAGSchema(
            schema_id="case_law",
            schema_name="Case Law Database",
            description="Legal precedents and court decisions",
            document_fields={
                "case_name": "string",
                "citation": "string",
                "opinion": "string",
                "jurisdiction": "string"
            },
            chunk_size=768,
            retrieval_method="hybrid",
            top_k=10
        )
    }
    
    compliance_rules = {
        "privilege_protection": ComplianceRule(
            rule_id="privilege_protection",
            rule_name="Attorney-Client Privilege",
            description="Protect privileged communications",
            level=ComplianceLevel.CRITICAL,
            category="confidentiality",
            regulations=["Model Rules of Professional Conduct"],
            continuous_monitoring=True
        )
    }
    
    benchmarks = {
        "legal_accuracy": EvaluationBenchmark(
            benchmark_id="legal_accuracy",
            benchmark_name="Legal Analysis Accuracy",
            description="Evaluate legal reasoning and citation accuracy",
            metrics=["citation_accuracy", "reasoning_quality", "precedent_relevance"],
            quality_gates={"citation_accuracy": 0.95}
        )
    }
    
    pack = VerticalPack(
        pack_id="legal_services_enterprise_v1",
        pack_name="Legal Services Enterprise Pack",
        version="1.0.0",
        description="Legal AI pack with contract analysis, legal research, and compliance",
        ontology=ontology,
        prompt_library=prompt_library,
        agent_roles=agent_roles,
        rag_schemas=rag_schemas,
        compliance_rules=compliance_rules,
        benchmarks=benchmarks,
        sku="VIP-LEGAL-ENT-001",
        pricing_tier="enterprise",
        license_type="proprietary",
        target_industries=["Law Firms", "Corporate Legal", "Legal Tech"],
        use_cases=["Contract Review", "Legal Research", "Due Diligence", "Compliance"],
        required_models=["gpt-4", "text-embedding-ada-002"]
    )
    
    return pack
