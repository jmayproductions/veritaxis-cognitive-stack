"""
Contract Exporter (PROMPT 6).
JSON Schema generation and drop-in package specifications.
"""

import json
from pathlib import Path
from typing import Dict

from contract import SystemContract
from contract_ledger import ContractLedger


class ContractExporter:
    """Export contract in various formats."""
    
    @staticmethod
    def to_json(contract: SystemContract) -> str:
        """Export contract as JSON."""
        return contract.to_json()
    
    @staticmethod
    def to_human_readable(contract: SystemContract) -> str:
        """Export contract as human-readable spec."""
        return contract.to_human_readable()
    
    @staticmethod
    def export_all(contract: SystemContract, output_dir: Path) -> Dict[str, Path]:
        """
        Export contract in all formats.
        
        Args:
            contract: Contract to export
            output_dir: Output directory
        
        Returns:
            Dict mapping format name to output path
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        paths = {}
        
        # JSON export
        json_path = output_dir / f"{contract.contract_id}.json"
        json_path.write_text(ContractExporter.to_json(contract))
        paths['json'] = json_path
        
        # Human-readable export
        spec_path = output_dir / f"{contract.contract_id}_spec.md"
        spec_path.write_text(ContractExporter.to_human_readable(contract))
        paths['spec'] = spec_path
        
        # JSON Schema
        schema_path = output_dir / f"{contract.contract_id}_schema.json"
        schema = JSONSchemaGenerator.generate_schema()
        schema_path.write_text(json.dumps(schema, indent=2))
        paths['schema'] = schema_path
        
        # Package specification
        package_path = output_dir / f"{contract.contract_id}_package.md"
        package_spec = PackageSpecGenerator.generate_spec(contract)
        package_path.write_text(package_spec)
        paths['package'] = package_path
        
        return paths


class JSONSchemaGenerator:
    """Generate strict JSON Schema for system contracts."""
    
    @staticmethod
    def generate_schema() -> Dict:
        """
        Generate JSON Schema (draft-07) for SystemContract.
        
        This schema enforces:
        - Required fields
        - Enum constraints
        - ID consistency patterns
        - No additional properties (strict)
        
        Returns:
            JSON Schema as dict
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "$id": "https://assumption-to-system.com/schemas/system-contract.json",
            "title": "System Contract",
            "description": "Canonical system contract from AST Framework",
            "type": "object",
            "required": ["contract_id", "metadata", "assumptions", "logic_blocks", "failure_policies"],
            "additionalProperties": False,
            "properties": {
                "contract_id": {
                    "type": "string",
                    "pattern": "^CONTRACT_[0-9]{8}_[0-9]{6}$",
                    "description": "Unique contract identifier"
                },
                "metadata": {
                    "type": "object",
                    "required": ["system_name", "version", "purpose", "owner", "last_compiled_date"],
                    "additionalProperties": False,
                    "properties": {
                        "system_name": {"type": "string", "minLength": 1},
                        "version": {"type": "string", "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"},
                        "purpose": {"type": "string", "minLength": 1},
                        "owner": {"type": "string", "minLength": 1},
                        "last_compiled_date": {"type": "string", "format": "date-time"},
                        "assumptions_count": {"type": "integer", "minimum": 0},
                        "logic_blocks_count": {"type": "integer", "minimum": 0},
                        "failure_policies_count": {"type": "integer", "minimum": 0},
                        "degraded_modes_count": {"type": "integer", "minimum": 0},
                        "telemetry_signals_count": {"type": "integer", "minimum": 0},
                        "telemetry_events_count": {"type": "integer", "minimum": 0},
                        "telemetry_metrics_count": {"type": "integer", "minimum": 0}
                    }
                },
                "assumptions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["assumption_id", "statement", "type", "severity", "clarity", "why_exists", "what_breaks"],
                        "additionalProperties": False,
                        "properties": {
                            "assumption_id": {"type": "string", "pattern": "^A[0-9]+$"},
                            "statement": {"type": "string", "minLength": 1},
                            "type": {
                                "type": "string",
                                "enum": ["User Behavior", "Technical", "Business", "Data", "Legal", "Operational"]
                            },
                            "severity": {
                                "type": "string",
                                "enum": ["Low", "Medium", "High", "Existential"]
                            },
                            "clarity": {
                                "type": "string",
                                "enum": ["Explicit", "Implied"]
                            },
                            "why_exists": {"type": "string"},
                            "what_breaks": {"type": "string"}
                        }
                    }
                },
                "inputs": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["input_id", "name", "data_type", "source", "required"],
                        "additionalProperties": False,
                        "properties": {
                            "input_id": {"type": "string", "pattern": "^IN[0-9]{3}$"},
                            "name": {"type": "string", "minLength": 1},
                            "data_type": {"type": "string"},
                            "source": {"type": "string"},
                            "required": {"type": "boolean"},
                            "validation_rules": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "originating_assumption_id": {
                                "oneOf": [
                                    {"type": "string", "pattern": "^A[0-9]+$"},
                                    {"type": "null"}
                                ]
                            }
                        }
                    }
                },
                "logic_blocks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["logic_id", "description", "originating_assumption_ids", "inputs", "conditions", "decision_rules", "outputs", "failure_cases", "confidence_level"],
                        "additionalProperties": False,
                        "properties": {
                            "logic_id": {"type": "string", "pattern": "^L[0-9]+$"},
                            "description": {"type": "string", "minLength": 1},
                            "originating_assumption_ids": {
                                "type": "array",
                                "items": {"type": "string", "pattern": "^A[0-9]+$"}
                            },
                            "inputs": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "conditions": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "decision_rules": {"type": "string"},
                            "outputs": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "failure_cases": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "confidence_level": {
                                "type": "string",
                                "enum": ["Low", "Medium", "High"]
                            }
                        }
                    }
                },
                "failure_policies": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["failure_case_id", "failure_class", "severity", "is_acceptable", "detection_method", "time_to_detection", "blast_radius", "immediate_action"],
                        "additionalProperties": False,
                        "properties": {
                            "failure_case_id": {"type": "string", "pattern": "^F[0-9]+$"},
                            "failure_class": {
                                "type": "string",
                                "enum": ["Input Validation Failure", "Logic Error", "Data Integrity Corruption", "Dependency Failure", "Performance Degradation", "Security Breach", "User Harm", "Business/Legal Violation", "Unknown"]
                            },
                            "severity": {
                                "type": "string",
                                "enum": ["Low", "Medium", "High", "Critical", "Existential"]
                            },
                            "is_acceptable": {"type": "boolean"},
                            "detection_method": {"type": "string"},
                            "time_to_detection": {
                                "type": "string",
                                "enum": ["Immediate", "Delayed", "Silent"]
                            },
                            "blast_radius": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                    "enum": ["Local", "System-Wide", "External Users", "Legal/Reputational"]
                                }
                            },
                            "immediate_action": {"type": "string"},
                            "degraded_mode_id": {
                                "oneOf": [
                                    {"type": "string", "pattern": "^D[0-9]+$"},
                                    {"type": "null"}
                                ]
                            },
                            "hard_stop_condition": {
                                "oneOf": [
                                    {"type": "string"},
                                    {"type": "null"}
                                ]
                            },
                            "automatic_recovery": {"type": "boolean"},
                            "manual_recovery_required": {"type": "boolean"},
                            "data_repair_required": {"type": "boolean"},
                            "originating_logic_id": {
                                "oneOf": [
                                    {"type": "string", "pattern": "^L[0-9]+$"},
                                    {"type": "null"}
                                ]
                            }
                        }
                    }
                },
                "degraded_modes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["mode_id", "failure_case_id", "entry_conditions", "allowed_capabilities", "disabled_capabilities", "user_facing_behavior", "data_handling_rules", "fallback_priority"],
                        "additionalProperties": False,
                        "properties": {
                            "mode_id": {"type": "string", "pattern": "^D[0-9]+$"},
                            "failure_case_id": {"type": "string", "pattern": "^F[0-9]+$"},
                            "entry_conditions": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "allowed_capabilities": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "disabled_capabilities": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "user_facing_behavior": {"type": "string"},
                            "data_handling_rules": {"type": "string"},
                            "time_limit_minutes": {
                                "oneOf": [
                                    {"type": "integer", "minimum": 1},
                                    {"type": "null"}
                                ]
                            },
                            "exit_criteria_signals": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "manual_approval_required": {"type": "boolean"},
                            "fallback_priority": {
                                "type": "string",
                                "enum": ["Degrade", "Freeze", "Rollback", "Shut Down"]
                            }
                        }
                    }
                },
                "telemetry_signals": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["signal_id", "domain", "signal_name", "data_type", "normal_range", "failure_threshold"],
                        "additionalProperties": False,
                        "properties": {
                            "signal_id": {"type": "string", "pattern": "^SIG[0-9]{3}$"},
                            "domain": {
                                "type": "string",
                                "enum": ["Inputs", "Logic", "Outputs", "Performance", "Safety", "Business"]
                            },
                            "signal_name": {"type": "string"},
                            "data_type": {"type": "string"},
                            "normal_range": {"type": "string"},
                            "failure_threshold": {"type": "string"},
                            "linked_failure_cases": {
                                "type": "array",
                                "items": {"type": "string", "pattern": "^F[0-9]+$"}
                            },
                            "alert_severity": {
                                "type": "string",
                                "enum": ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
                            }
                        }
                    }
                },
                "telemetry_events": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["event_id", "domain", "event_name", "trigger_condition", "severity_level"],
                        "additionalProperties": False,
                        "properties": {
                            "event_id": {"type": "string", "pattern": "^EVT[0-9]{3}$"},
                            "domain": {"type": "string"},
                            "event_name": {"type": "string"},
                            "trigger_condition": {"type": "string"},
                            "severity_level": {
                                "type": "string",
                                "enum": ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
                            },
                            "required_fields": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "retention_days": {"type": "integer", "minimum": 1}
                        }
                    }
                },
                "telemetry_metrics": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["metric_id", "domain", "metric_name", "definition", "aggregation_method", "alert_threshold"],
                        "additionalProperties": False,
                        "properties": {
                            "metric_id": {"type": "string", "pattern": "^MET[0-9]{3}$"},
                            "domain": {"type": "string"},
                            "metric_name": {"type": "string"},
                            "definition": {"type": "string"},
                            "aggregation_method": {
                                "type": "string",
                                "enum": ["Sum", "Avg", "Min", "Max", "Count", "P50", "P95", "P99"]
                            },
                            "alert_threshold": {"type": "string"},
                            "linked_failure_cases": {
                                "type": "array",
                                "items": {"type": "string", "pattern": "^F[0-9]+$"}
                            }
                        }
                    }
                }
            }
        }


class PackageSpecGenerator:
    """Generate drop-in package specification."""
    
    @staticmethod
    def generate_spec(contract: SystemContract) -> str:
        """
        Generate drop-in package specification.
        
        Args:
            contract: System contract
        
        Returns:
            Markdown specification
        """
        lines = []
        lines.append("# DROP-IN PACKAGE SPECIFICATION")
        lines.append("")
        lines.append("=" * 60)
        lines.append("")
        
        # Package metadata
        lines.append("## Package Metadata")
        lines.append("")
        lines.append(f"**Package Name**: `{contract.metadata.system_name.lower().replace(' ', '-')}-contract`")
        lines.append(f"**Version**: {contract.metadata.version}")
        lines.append(f"**Owner**: {contract.metadata.owner}")
        lines.append(f"**Last Updated**: {contract.metadata.last_compiled_date}")
        lines.append("")
        
        # Purpose
        lines.append("## Purpose")
        lines.append("")
        lines.append(contract.metadata.purpose)
        lines.append("")
        
        # Intended use cases
        lines.append("## Intended Use Cases")
        lines.append("")
        lines.append("This package provides a complete system contract for:")
        lines.append("")
        lines.append("1. **Engineering Teams**")
        lines.append("   - Implementation reference")
        lines.append("   - Test case generation")
        lines.append("   - Failure handling logic")
        lines.append("")
        lines.append("2. **Operations Teams**")
        lines.append("   - Degradation playbooks")
        lines.append("   - Alert configuration")
        lines.append("   - Incident response procedures")
        lines.append("")
        lines.append("3. **Compliance/Audit**")
        lines.append("   - Risk assessment documentation")
        lines.append("   - Assumption traceability")
        lines.append("   - Failure accountability")
        lines.append("")
        lines.append("4. **Automated Systems**")
        lines.append("   - CI/CD validation")
        lines.append("   - Contract testing")
        lines.append("   - Monitoring configuration")
        lines.append("")
        
        # Integration surfaces
        lines.append("## Integration Surfaces")
        lines.append("")
        lines.append("### 1. CLI Tool")
        lines.append("```bash")
        lines.append("# Validate system against contract")
        lines.append("ast-validate --contract system_contract.json --implementation ./src")
        lines.append("")
        lines.append("# Generate test cases from contract")
        lines.append("ast-test-gen --contract system_contract.json --output ./tests")
        lines.append("")
        lines.append("# Check contract changes")
        lines.append("ast-diff --old v1.0.0 --new v1.1.0")
        lines.append("```")
        lines.append("")
        lines.append("### 2. Notion Integration")
        lines.append("- Import contract as Notion database")
        lines.append("- Link assumptions to product requirements")
        lines.append("- Track failure resolution status")
        lines.append("- Dashboard for degraded mode monitoring")
        lines.append("")
        lines.append("### 3. LLM Chain")
        lines.append("```python")
        lines.append("# Use contract as context for code generation")
        lines.append("from ast_framework import ContractLoader")
        lines.append("")
        lines.append("contract = ContractLoader.load('system_contract.json')")
        lines.append("llm_context = contract.to_llm_context()")
        lines.append("# Pass to Claude/GPT for implementation generation")
        lines.append("```")
        lines.append("")
        lines.append("### 4. REST API")
        lines.append("```")
        lines.append("GET  /api/v1/contract                # Get current contract")
        lines.append("GET  /api/v1/contract/assumptions    # List assumptions")
        lines.append("GET  /api/v1/contract/failures       # List failure policies")
        lines.append("POST /api/v1/contract/validate       # Validate implementation")
        lines.append("```")
        lines.append("")
        
        # Required inputs
        lines.append("## Required Inputs")
        lines.append("")
        lines.append("To generate this contract, you must provide:")
        lines.append("")
        lines.append("- **PROMPT 1 Output**: Assumptions ledger (JSON)")
        lines.append("- **PROMPT 2 Output**: Logic ledger (JSON)")
        lines.append("- **PROMPT 3 Output**: Failure taxonomy ledger (JSON)")
        lines.append("- **PROMPT 4 Output**: Degradation strategies ledger (JSON) _(optional)_")
        lines.append("- **PROMPT 5 Output**: Telemetry domains ledger (JSON) _(optional)_")
        lines.append("")
        lines.append("Minimum viable contract requires PROMPTS 1-3.")
        lines.append("")
        
        # Produced outputs
        lines.append("## Produced Outputs")
        lines.append("")
        lines.append("This package produces:")
        lines.append("")
        lines.append(f"1. **System Contract** (`{contract.contract_id}.json`)")
        lines.append("   - Machine-readable JSON")
        lines.append("   - Validates against strict schema")
        lines.append("   - Version-controlled artifact")
        lines.append("")
        lines.append(f"2. **JSON Schema** (`{contract.contract_id}_schema.json`)")
        lines.append("   - draft-07 compliant")
        lines.append("   - Enforces ID patterns, enums, required fields")
        lines.append("   - No `additionalProperties` (strict)")
        lines.append("")
        lines.append(f"3. **Human-Readable Spec** (`{contract.contract_id}_spec.md`)")
        lines.append("   - Stakeholder-friendly format")
        lines.append("   - Audit trail from assumptions to telemetry")
        lines.append("   - Executive summary included")
        lines.append("")
        lines.append("4. **Package Spec** (this document)")
        lines.append("   - Integration guide")
        lines.append("   - Extension points")
        lines.append("   - Explicit non-goals")
        lines.append("")
        
        # Extension points
        lines.append("## Extension Points")
        lines.append("")
        lines.append("This contract can be extended with:")
        lines.append("")
        lines.append("### Custom Validators")
        lines.append("```python")
        lines.append("from ast_framework import ContractValidator")
        lines.append("")
        lines.append("class CustomValidator(ContractValidator):")
        lines.append("    def validate_assumption_coverage(self, contract):")
        lines.append("        # Ensure every logic block traces to assumption")
        lines.append("        pass")
        lines.append("```")
        lines.append("")
        lines.append("### Domain-Specific Exporters")
        lines.append("```python")
        lines.append("from ast_framework import ContractExporter")
        lines.append("")
        lines.append("class TerraformExporter(ContractExporter):")
        lines.append("    def export(self, contract):")
        lines.append("        # Generate infrastructure from contract")
        lines.append("        pass")
        lines.append("```")
        lines.append("")
        lines.append("### Monitoring Integration")
        lines.append("- Export telemetry signals to Datadog/New Relic")
        lines.append("- Auto-generate alert rules from failure thresholds")
        lines.append("- Dashboard generation from contract domains")
        lines.append("")
        
        # Explicit non-goals
        lines.append("## Explicit Non-Goals")
        lines.append("")
        lines.append("This contract is **NOT**:")
        lines.append("")
        lines.append("❌ **A code generator** - It defines WHAT to build, not HOW")
        lines.append("❌ **An implementation** - Engineers still write code")
        lines.append("❌ **A runtime system** - It's a specification, not executable")
        lines.append("❌ **A testing framework** - Use contract to generate tests, not run them")
        lines.append("❌ **A monitoring system** - Export to your monitoring tool of choice")
        lines.append("❌ **A guarantee** - Real systems drift; contract enables detection")
        lines.append("")
        lines.append("### What This Means")
        lines.append("")
        lines.append("- **Engineers** implement logic that conforms to contract")
        lines.append("- **Operations** use degradation playbooks as runbooks")
        lines.append("- **QA** generates test cases from failure policies")
        lines.append("- **Compliance** audits against contract assumptions")
        lines.append("")
        lines.append("The contract is **infrastructure for trust**, not automation.")
        lines.append("")
        
        # Versioning strategy
        lines.append("## Versioning Strategy")
        lines.append("")
        lines.append("### Semantic Versioning")
        lines.append("")
        lines.append("**MAJOR.MINOR.PATCH** (e.g., `1.2.3`)")
        lines.append("")
        lines.append("- **MAJOR**: Breaking changes to assumptions or failure policies")
        lines.append("  - Assumption removed")
        lines.append("  - Failure class changed from Acceptable → Unacceptable")
        lines.append("  - Degraded mode eliminated")
        lines.append("")
        lines.append("- **MINOR**: Additive changes")
        lines.append("  - New assumption added")
        lines.append("  - New logic block added")
        lines.append("  - New telemetry signal added")
        lines.append("")
        lines.append("- **PATCH**: Non-functional updates")
        lines.append("  - Clarified wording in assumption statement")
        lines.append("  - Updated detection method description")
        lines.append("  - Fixed typos")
        lines.append("")
        lines.append("### Contract Immutability")
        lines.append("")
        lines.append("Once compiled, a contract is **immutable**.")
        lines.append("")
        lines.append("Changes require:")
        lines.append("1. Rerun PROMPTS 1-5 with updated inputs")
        lines.append("2. Compile new contract version")
        lines.append("3. Store both versions in ledger")
        lines.append("4. Generate diff report")
        lines.append("5. Update implementation to match new contract")
        lines.append("")
        lines.append("This prevents \"contract drift\" where docs diverge from reality.")
        lines.append("")
        
        # Contract statistics
        lines.append("## Contract Statistics")
        lines.append("")
        lines.append(f"- **Assumptions**: {len(contract.assumptions)}")
        lines.append(f"- **Inputs**: {len(contract.inputs)}")
        lines.append(f"- **Logic Blocks**: {len(contract.logic_blocks)}")
        lines.append(f"- **Failure Policies**: {len(contract.failure_policies)}")
        lines.append(f"- **Degraded Modes**: {len(contract.degraded_modes)}")
        lines.append(f"- **Telemetry Signals**: {len(contract.telemetry_signals)}")
        lines.append(f"- **Telemetry Events**: {len(contract.telemetry_events)}")
        lines.append(f"- **Telemetry Metrics**: {len(contract.telemetry_metrics)}")
        lines.append("")
        
        # Quality metrics
        lines.append("## Quality Metrics")
        lines.append("")
        
        # Calculate metrics
        unacceptable = [fp for fp in contract.failure_policies if not fp.is_acceptable]
        silent = [fp for fp in contract.failure_policies if fp.time_to_detection == "Silent"]
        with_degradation = [fp for fp in contract.failure_policies if fp.degraded_mode_id]
        
        lines.append(f"- **Unacceptable Failures**: {len(unacceptable)} / {len(contract.failure_policies)}")
        lines.append(f"- **Silent Failures**: {len(silent)} / {len(contract.failure_policies)}")
        lines.append(f"- **Failures with Degradation**: {len(with_degradation)} / {len(contract.failure_policies)}")
        lines.append("")
        
        # Validation
        validation = contract.validate_consistency()
        lines.append("## Validation Status")
        lines.append("")
        if validation['is_valid']:
            lines.append("✅ **Contract is valid** - All IDs are consistent")
        else:
            lines.append("⚠️ **Contract has issues**:")
            for issue in validation['issues']:
                lines.append(f"  - {issue}")
        lines.append("")
        
        lines.append("=" * 60)
        lines.append("")
        lines.append("**End of Package Specification**")
        
        return "\n".join(lines)
