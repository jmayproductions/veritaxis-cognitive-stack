# Vertical Intelligence Packs - Quick Start Guide

## 5-Minute Overview

Vertical Intelligence Packs are production-ready templates for building domain-specific AI applications. Each pack is **SKU-ready** and includes everything needed for enterprise deployment.

## What's Included

✅ **Domain Ontology** - Knowledge structure for your vertical  
✅ **Prompt Library** - Pre-built, tested prompts  
✅ **Agent Roles** - Defined AI agent personas  
✅ **RAG Schemas** - Document retrieval configurations  
✅ **Compliance Rules** - Regulatory requirements  
✅ **Evaluation Benchmarks** - Quality testing framework  

## Quick Install

```bash
# Navigate to framework directory
cd "S:/Stack Template/frameworks/llm_framework"

# Install in development mode
.\.venv\Scripts\Activate.ps1
pip install -e .
```

## Basic Usage

### Python API

```python
from vertical_intelligence_packs import load_pack

# Load a pack
pack = load_pack("healthcare_enterprise_v1")

# Use a prompt template
prompt = pack.prompt_library["clinical_note_summary"]
text = prompt.render(
    clinical_note="Patient presents with...",
    patient_context="65yo male",
    encounter_type="ED"
)

# Access agent roles
agent = pack.agent_roles["clinical_triage_agent"]
print(f"Capabilities: {agent.capabilities}")

# Check compliance
for rule_id, rule in pack.compliance_rules.items():
    print(f"{rule.rule_name}: {rule.level.value}")
```

### CLI Commands

```powershell
# Create example packs
python -m vertical_intelligence_packs.cli create all

# List available packs
python -m vertical_intelligence_packs.cli list

# View pack details
python -m vertical_intelligence_packs.cli info healthcare_enterprise_v1

# Validate a pack
python -m vertical_intelligence_packs.cli validate healthcare_enterprise_v1

# Export to JSON
python -m vertical_intelligence_packs.cli export healthcare_enterprise_v1 -o pack.json
```

## Available Packs

| Pack | SKU | Industries | Key Features |
|------|-----|------------|--------------|
| Healthcare Enterprise | VIP-HEALTH-ENT-001 | Healthcare, Hospitals | HIPAA compliance, clinical decision support |
| Financial Services | VIP-FIN-ENT-001 | Banking, Fintech | AML/KYC, fraud detection |
| Legal Services | VIP-LEGAL-ENT-001 | Law Firms, Legal Tech | Contract analysis, legal research |

## Create Your Own Pack

```python
from vertical_intelligence_packs.core import (
    VerticalPack, DomainOntology, PromptTemplate
)

# Define ontology
ontology = DomainOntology(
    domain_id="retail_v1",
    domain_name="Retail",
    version="1.0.0",
    description="E-commerce domain"
)

# Create pack
pack = VerticalPack(
    pack_id="retail_v1",
    pack_name="Retail Pack",
    version="1.0.0",
    description="Retail AI pack",
    ontology=ontology,
    sku="VIP-RETAIL-001",
    pricing_tier="enterprise",
    target_industries=["Retail", "E-commerce"],
    use_cases=["Product recommendations"]
)

# Validate
errors = pack.validate()
if not errors:
    pack.save("packs/retail_v1/pack.json")
```

## Testing

```powershell
# Run tests
pytest tests/test_vertical_packs.py -v

# Test specific pack
python -m vertical_intelligence_packs.cli validate healthcare_enterprise_v1
```

## File Structure

```
vertical_intelligence_packs/
├── __init__.py           # Main module
├── core.py               # Core data structures
├── loader.py             # Pack loading utilities
├── cli.py                # Command-line interface
├── README.md             # Full documentation
├── TEMPLATE_SPEC.yaml    # Template specification
├── examples/
│   ├── healthcare_pack.py
│   ├── financial_pack.py
│   └── legal_pack.py
└── tests/
    └── test_vertical_packs.py
```

## Integration with Framework

```python
# Use with existing LLM framework modules
from llm_framework import LLMOrchestrator
from vertical_intelligence_packs import load_pack

pack = load_pack("healthcare_enterprise_v1")
orchestrator = LLMOrchestrator(vertical_pack=pack)

# Compliance-aware generation
response = orchestrator.generate(
    prompt=pack.prompt_library["diagnosis_suggestion"].render(**inputs),
    compliance_rules=pack.compliance_rules
)
```

## Key Features

### 🎯 Domain-Specific
Each pack is tailored for specific industries with domain expertise built-in.

### 🔒 Compliance-Ready
Pre-configured compliance rules for regulations like HIPAA, GDPR, SOX.

### 📊 Evaluation Built-In
Benchmarks and quality gates ensure production-quality outputs.

### 🏢 Enterprise-Grade
SKU-ready with pricing tiers, licensing, and support channels.

### 🔧 Fully Customizable
Extend or modify any component to fit your needs.

### 📦 Easy Distribution
Export as JSON, Python packages, Docker images, or APIs.

## Production Checklist

- [ ] Pack validation passes
- [ ] All compliance rules tested
- [ ] Benchmarks meet quality gates
- [ ] Documentation complete
- [ ] SKU and pricing configured
- [ ] Integration requirements met
- [ ] Security review complete

## Support

- **Docs**: See [README.md](README.md) for detailed documentation
- **Template**: See [TEMPLATE_SPEC.yaml](TEMPLATE_SPEC.yaml) for schema
- **Examples**: Check `examples/` directory for working implementations
- **Tests**: Run `pytest tests/test_vertical_packs.py`

## Next Steps

1. **Explore Examples**: Run `python examples/healthcare_pack.py`
2. **Create Pack**: Use TEMPLATE_SPEC.yaml as blueprint
3. **Validate**: Run validation and benchmark tests
4. **Deploy**: Package and distribute your pack

---

**Ready to build vertical AI?** Start with `python -m vertical_intelligence_packs.cli create all`
