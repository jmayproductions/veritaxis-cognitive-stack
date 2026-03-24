"""
Example Financial Services Vertical Intelligence Pack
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


def create_financial_services_pack() -> VerticalPack:
    """Create financial services vertical intelligence pack"""
    
    ontology = DomainOntology(
        domain_id="financial_services_v1",
        domain_name="Financial Services & Banking",
        version="1.0.0",
        description="Comprehensive financial services domain covering banking, investments, risk, and compliance",
        entities={
            "Transaction": {
                "properties": ["id", "amount", "currency", "timestamp", "type", "status"],
                "required": ["id", "amount", "timestamp"]
            },
            "Account": {
                "properties": ["account_number", "type", "balance", "currency", "owner"],
                "pii_fields": ["account_number", "owner"],
                "required": ["account_number", "type"]
            },
            "Customer": {
                "properties": ["id", "name", "kyc_status", "risk_score", "segment"],
                "pii_fields": ["id", "name"],
                "required": ["id", "kyc_status"]
            }
        },
        relationships=[
            {"from": "Customer", "to": "Account", "type": "owns", "cardinality": "one_to_many"},
            {"from": "Account", "to": "Transaction", "type": "executes", "cardinality": "one_to_many"}
        ],
        taxonomies={
            "transaction_types": ["deposit", "withdrawal", "transfer", "payment", "investment"],
            "account_types": ["checking", "savings", "investment", "credit", "loan"]
        },
        terminology={
            "AML": "Anti-Money Laundering",
            "KYC": "Know Your Customer",
            "CTF": "Counter-Terrorism Financing",
            "BSA": "Bank Secrecy Act"
        }
    )
    
    prompt_library = {
        "fraud_detection": PromptTemplate(
            template_id="fraud_detection",
            name="Fraud Pattern Analysis",
            description="Analyze transaction patterns for potential fraud",
            template="""Analyze the following transaction for fraud indicators.

TRANSACTION:
{transaction_data}

CUSTOMER PROFILE:
{customer_profile}

HISTORICAL PATTERNS:
{historical_patterns}

Provide:
1. Fraud risk score (0-100)
2. Specific red flags identified
3. Recommended action
4. Confidence level""",
            variables=["transaction_data", "customer_profile", "historical_patterns"],
            output_format="structured_json",
            temperature=0.1,
            use_cases=["fraud_detection", "risk_assessment"],
            tags=["fraud", "risk", "security"]
        )
    }
    
    agent_roles = {
        "fraud_analyst": AgentRole(
            role_id="fraud_analyst",
            role_name="Fraud Detection Agent",
            description="Real-time fraud pattern detection and analysis",
            capabilities=[AgentCapability.ANALYSIS, AgentCapability.MONITORING],
            system_prompt="You are a fraud detection specialist. Analyze transactions for suspicious patterns.",
            requires_human_approval=True,
            expected_latency_ms=100
        )
    }
    
    rag_schemas = {
        "regulatory_documents": RAGSchema(
            schema_id="regulatory_docs",
            schema_name="Financial Regulations Repository",
            description="Banking and financial regulations database",
            document_fields={
                "regulation": "string",
                "section": "string",
                "content": "string",
                "jurisdiction": "string"
            },
            chunk_size=512,
            retrieval_method="hybrid",
            top_k=5
        )
    }
    
    compliance_rules = {
        "aml_screening": ComplianceRule(
            rule_id="aml_screening",
            rule_name="AML Transaction Screening",
            description="Screen transactions against AML watchlists",
            level=ComplianceLevel.CRITICAL,
            category="aml",
            regulations=["BSA", "USA PATRIOT Act"],
            jurisdiction=["USA"],
            continuous_monitoring=True
        ),
        "kyc_verification": ComplianceRule(
            rule_id="kyc_verification",
            rule_name="KYC Customer Verification",
            description="Verify customer identity and background",
            level=ComplianceLevel.CRITICAL,
            category="kyc",
            regulations=["BSA", "FINRA Rules"],
            jurisdiction=["USA"]
        )
    }
    
    benchmarks = {
        "fraud_detection_accuracy": EvaluationBenchmark(
            benchmark_id="fraud_accuracy",
            benchmark_name="Fraud Detection Accuracy",
            description="Evaluate fraud detection model performance",
            metrics=["precision", "recall", "f1_score", "false_positive_rate"],
            quality_gates={"precision": 0.90, "recall": 0.85}
        )
    }
    
    pack = VerticalPack(
        pack_id="financial_services_enterprise_v1",
        pack_name="Financial Services Enterprise Pack",
        version="1.0.0",
        description="Banking and financial services AI pack with fraud detection, compliance, and risk management",
        ontology=ontology,
        prompt_library=prompt_library,
        agent_roles=agent_roles,
        rag_schemas=rag_schemas,
        compliance_rules=compliance_rules,
        benchmarks=benchmarks,
        sku="VIP-FIN-ENT-001",
        pricing_tier="enterprise",
        license_type="proprietary",
        target_industries=["Banking", "Investment", "Insurance", "Fintech"],
        use_cases=["Fraud Detection", "AML Compliance", "Risk Assessment", "Customer Service"],
        required_models=["gpt-4", "text-embedding-ada-002"]
    )
    
    return pack
