# Vertical Intelligence Packs

## Overview

Vertical Intelligence Packs (VIPs) are production-ready, SKU-ready templates for building domain-specific AI applications. Each pack contains a complete set of components needed to deploy enterprise-grade AI solutions for specific industries.

## Architecture

### Core Components

1. **Domain Ontology**: Structured knowledge representation including entities, relationships, taxonomies, and domain terminology
2. **Prompt Library**: Pre-built, tested prompt templates with variable substitution and quality controls
3. **Agent Roles**: Defined AI agent personas with capabilities, constraints, and integration points
4. **RAG Schemas**: Retrieval-augmented generation configurations for document processing and knowledge retrieval
5. **Compliance Rules**: Regulatory requirements and validation logic for industry-specific compliance
6. **Evaluation Benchmarks**: Testing frameworks with metrics, quality gates, and validation datasets

## SKU Configuration

Each pack includes:
- **Unique SKU**: Product identifier for licensing and deployment
- **Pricing Tier**: free | starter | professional | enterprise
- **License Type**: proprietary | open-source | commercial
- **Target Industries**: Specific verticals and use cases
- **Integration Requirements**: Technical dependencies and prerequisites

## Available Packs

### Healthcare Enterprise Pack
- **SKU**: VIP-HEALTH-ENT-001
- **Industries**: Healthcare, Hospitals, Health Systems, Telemedicine
- **Use Cases**: Clinical decision support, medical documentation, patient triage, medication safety
- **Compliance**: HIPAA, HITECH, FDA Guidelines

### Financial Services Enterprise Pack
- **SKU**: VIP-FIN-ENT-001
- **Industries**: Banking, Investment, Insurance, Fintech
- **Use Cases**: Fraud detection, AML compliance, risk assessment
- **Compliance**: BSA, USA PATRIOT Act, FINRA

### Legal Services Enterprise Pack
- **SKU**: VIP-LEGAL-ENT-001
- **Industries**: Law Firms, Corporate Legal, Legal Tech
- **Use Cases**: Contract review, legal research, due diligence
- **Compliance**: Attorney-client privilege, Model Rules of Professional Conduct

## Installation

```bash
pip install -e .
```

## Usage

### Python API

```python
from vertical_intelligence_packs import load_pack, list_available_packs

# List available packs
packs = list_available_packs()
print(f"Available packs: {packs}")

# Load a specific pack
pack = load_pack("healthcare_enterprise_v1")

# Access components
print(f"Prompt templates: {len(pack.prompt_library)}")
print(f"Agent roles: {len(pack.agent_roles)}")
print(f"Compliance rules: {len(pack.compliance_rules)}")

# Use a prompt template
prompt = pack.prompt_library["clinical_note_summary"]
rendered = prompt.render(
    clinical_note="Patient presents with chest pain...",
    patient_context="65yo male with CAD history",
    encounter_type="Emergency Department"
)

# Validate pack
errors = pack.validate()
if errors:
    print(f"Validation errors: {errors}")
```

### CLI

```bash
# List all available packs
python -m vertical_intelligence_packs.cli list

# Create example packs
python -m vertical_intelligence_packs.cli create all
python -m vertical_intelligence_packs.cli create healthcare

# Validate a pack
python -m vertical_intelligence_packs.cli validate healthcare_enterprise_v1

# Display detailed pack information
python -m vertical_intelligence_packs.cli info healthcare_enterprise_v1

# Export pack to JSON
python -m vertical_intelligence_packs.cli export healthcare_enterprise_v1 -o healthcare.json
```

## Creating Custom Packs

```python
from vertical_intelligence_packs.core import (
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

# Define domain ontology
ontology = DomainOntology(
    domain_id="retail_v1",
    domain_name="Retail & E-commerce",
    version="1.0.0",
    description="Retail domain intelligence",
    entities={
        "Product": {
            "properties": ["sku", "name", "price", "category"],
            "required": ["sku", "name"]
        },
        "Customer": {
            "properties": ["id", "segment", "lifetime_value"],
            "required": ["id"]
        }
    }
)

# Create prompt templates
prompt_library = {
    "product_recommendation": PromptTemplate(
        template_id="product_rec",
        name="Product Recommendation",
        description="Generate personalized product recommendations",
        template="Based on customer {customer_id} with interests {interests}, recommend products.",
        variables=["customer_id", "interests"],
        temperature=0.7
    )
}

# Define agent roles
agent_roles = {
    "recommendation_agent": AgentRole(
        role_id="rec_agent",
        role_name="Recommendation Agent",
        description="Personalized product recommendations",
        capabilities=[AgentCapability.ANALYSIS, AgentCapability.GENERATION]
    )
}

# Create the pack
pack = VerticalPack(
    pack_id="retail_enterprise_v1",
    pack_name="Retail Enterprise Pack",
    version="1.0.0",
    description="E-commerce and retail AI pack",
    ontology=ontology,
    prompt_library=prompt_library,
    agent_roles=agent_roles,
    rag_schemas={},
    compliance_rules={},
    benchmarks={},
    sku="VIP-RETAIL-ENT-001",
    pricing_tier="enterprise",
    target_industries=["Retail", "E-commerce"],
    use_cases=["Product Recommendations", "Customer Service"]
)

# Save the pack
pack.save("packs/retail_enterprise_v1/pack.json")
```

## Pack Structure

```
packs/
├── healthcare_enterprise_v1/
│   └── pack.json
├── financial_services_enterprise_v1/
│   └── pack.json
└── legal_services_enterprise_v1/
    └── pack.json
```

## Integration with LLM Framework

Vertical Intelligence Packs integrate seamlessly with the main LLM framework:

```python
from llm_framework import LLMOrchestrator
from vertical_intelligence_packs import load_pack

# Load vertical pack
pack = load_pack("healthcare_enterprise_v1")

# Initialize orchestrator with pack
orchestrator = LLMOrchestrator(
    vertical_pack=pack,
    compliance_enabled=True
)

# Use pack components
prompt = pack.prompt_library["clinical_note_summary"]
response = orchestrator.generate(
    prompt=prompt.render(**context),
    agent_role=pack.agent_roles["medical_documentation_agent"]
)

# Validate compliance
compliance_results = orchestrator.validate_compliance(
    response=response,
    rules=pack.compliance_rules
)
```

## Deployment

### Production Checklist

- [ ] Pack validation passes without errors
- [ ] All compliance rules implemented and tested
- [ ] Evaluation benchmarks meet quality gates
- [ ] Documentation complete and reviewed
- [ ] SKU and pricing configured
- [ ] License terms finalized
- [ ] Integration requirements documented
- [ ] Support channels established

### Distribution

Packs can be distributed as:
1. **JSON Files**: Serialized pack.json for direct loading
2. **Python Packages**: Installable via pip
3. **Docker Images**: Containerized with all dependencies
4. **API Endpoints**: Served via REST API

## Testing

```bash
# Run pack validation
pytest tests/test_vertical_packs.py

# Run compliance tests
pytest tests/test_compliance.py

# Run benchmark evaluations
python -m vertical_intelligence_packs.cli validate healthcare_enterprise_v1
```

## Compliance & Security

### Data Protection
- All PII fields identified in ontology
- Encryption at rest and in transit
- Access control enforcement
- Audit logging enabled

### Regulatory Compliance
- Industry-specific regulations mapped
- Continuous monitoring configured
- Violation detection and alerting
- Remediation workflows defined

## Pricing & Licensing

| Tier | Features | Use Cases |
|------|----------|-----------|
| Free | Basic pack, limited prompts | Development, testing |
| Starter | Full pack, community support | Small businesses |
| Professional | Full pack, email support, SLA | Growing businesses |
| Enterprise | Full pack, dedicated support, customization | Large organizations |

## Support

- **Documentation**: https://docs.example.com/vertical-packs
- **Community**: https://community.example.com
- **Enterprise Support**: support@example.com

## Roadmap

- [ ] Additional vertical packs (Manufacturing, Education, Energy)
- [ ] Multi-language support
- [ ] Advanced customization tools
- [ ] Marketplace for third-party packs
- [ ] Automated pack generation from domain specs

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on creating custom packs.

## License

See LICENSE file for licensing details.
