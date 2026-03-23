"""
Export utilities for compiled system logic.
Outputs in formats ready for engineers: JSON, YAML, pseudocode, tests.
"""

import json
import csv
from pathlib import Path
from typing import List
from logic import SystemLogic
from logic_ledger import LogicLedger


class LogicExporter:
    """Export compiled logic in engineer-friendly formats."""
    
    @staticmethod
    def to_json(logic_objects: List[SystemLogic], pretty: bool = True) -> str:
        """Export as JSON (machine-readable for APIs/tools)."""
        data = [l.to_dict() for l in logic_objects]
        indent = 2 if pretty else None
        return json.dumps(data, indent=indent)
    
    @staticmethod
    def save_json(logic_objects: List[SystemLogic], path: Path) -> None:
        """Save logic to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(LogicExporter.to_json(logic_objects, pretty=True))
    
    @staticmethod
    def to_yaml_structure(logic_objects: List[SystemLogic]) -> str:
        """Export as YAML-like structure (human-readable)."""
        lines = ["# System Logic - Compiled Assumptions\n"]
        
        for logic in logic_objects:
            lines.append(logic.to_yaml_like())
            lines.append("\n---\n")
        
        return "\n".join(lines)
    
    @staticmethod
    def save_yaml(logic_objects: List[SystemLogic], path: Path) -> None:
        """Save logic to YAML-like file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(LogicExporter.to_yaml_structure(logic_objects))
    
    @staticmethod
    def to_pseudocode(logic_objects: List[SystemLogic]) -> str:
        """Export as pseudocode (directly implementable)."""
        lines = ["// AUTO-GENERATED PSEUDOCODE FROM ASSUMPTIONS\n"]
        
        for logic in logic_objects:
            lines.append(logic.to_pseudocode())
            lines.append("\n")
        
        return "\n".join(lines)
    
    @staticmethod
    def save_pseudocode(logic_objects: List[SystemLogic], path: Path) -> None:
        """Save logic as pseudocode file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(LogicExporter.to_pseudocode(logic_objects))
    
    @staticmethod
    def to_csv(logic_objects: List[SystemLogic]) -> str:
        """Export as CSV (for spreadsheets and tracking)."""
        import io
        
        output = io.StringIO()
        fieldnames = [
            "Assumption_ID",
            "Statement",
            "Inputs",
            "Conditions",
            "Decision_Logic",
            "Outputs",
            "Failure_Case",
            "Fallback_Strategy",
            "Confidence",
            "Implementation_Ready",
            "Notes"
        ]
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for logic in logic_objects:
            writer.writerow({
                "Assumption_ID": logic.assumption_id,
                "Statement": logic.assumption_statement,
                "Inputs": " | ".join(logic.inputs),
                "Conditions": " | ".join(logic.conditions),
                "Decision_Logic": " | ".join(logic.decision_logic),
                "Outputs": " | ".join(logic.outputs),
                "Failure_Case": logic.failure_case,
                "Fallback_Strategy": logic.fallback_strategy,
                "Confidence": logic.confidence_level,
                "Implementation_Ready": "Yes" if logic.implementation_ready else "No",
                "Notes": logic.implementation_notes or ""
            })
        
        return output.getvalue()
    
    @staticmethod
    def save_csv(logic_objects: List[SystemLogic], path: Path) -> None:
        """Save logic to CSV file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="") as f:
            f.write(LogicExporter.to_csv(logic_objects))
    
    @staticmethod
    def export_ledger(
        ledger: LogicLedger,
        output_dir: Path,
        basename: str = "system_logic"
    ) -> dict:
        """
        Export entire logic ledger in all formats.
        
        Returns:
            Dict with paths to created files
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        logic_objects = ledger.get_all()
        
        paths = {
            "json": output_dir / f"{basename}.json",
            "yaml": output_dir / f"{basename}.yaml",
            "pseudocode": output_dir / f"{basename}.pseudo",
            "csv": output_dir / f"{basename}.csv"
        }
        
        LogicExporter.save_json(logic_objects, paths["json"])
        LogicExporter.save_yaml(logic_objects, paths["yaml"])
        LogicExporter.save_pseudocode(logic_objects, paths["pseudocode"])
        LogicExporter.save_csv(logic_objects, paths["csv"])
        
        return {k: str(v) for k, v in paths.items()}


class TestGenerator:
    """Generate test files from compiled logic."""
    
    @staticmethod
    def generate_python_tests(logic_objects: List[SystemLogic]) -> str:
        """Generate Python unit tests."""
        lines = [
            '"""',
            "Auto-generated test suite from compiled assumptions.",
            '"""',
            "",
            "import pytest",
            "from unittest.mock import Mock, patch",
            "",
        ]
        
        for logic in logic_objects:
            test_spec = logic.get_test_spec()
            
            # Unit test function
            lines.extend([
                f"def test_{logic.assumption_id}_success():",
                f'    """Test: {logic.assumption_statement}"""',
                f"    # Given",
            ])
            
            for inp in logic.inputs[:2]:
                lines.append(f"    {inp.lower().replace(' ', '_')} = Mock()")
            
            lines.extend([
                f"    # When",
                f"    result = system.validate_{logic.assumption_id}({', '.join([i.lower().replace(' ', '_') for i in logic.inputs[:2]])})",
                f"    # Then",
                f"    assert result is not None",
                f"    # Expected outputs: {', '.join(logic.outputs[:2])}",
                "",
            ])
            
            # Failure test
            lines.extend([
                f"def test_{logic.assumption_id}_failure():",
                f'    """Test failure case: {logic.failure_case}"""',
                f"    # When assumption breaks",
                f"    with patch('system.{logic.assumption_id}', side_effect=AssumptionError):",
                f"        result = system.validate_{logic.assumption_id}()",
                f"    # Then fallback executes",
                f"    # Expected: {logic.fallback_strategy}",
                f"    assert result.fallback_executed is True",
                "",
            ])
        
        return "\n".join(lines)
    
    @staticmethod
    def save_python_tests(logic_objects: List[SystemLogic], path: Path) -> None:
        """Save generated Python tests."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(TestGenerator.generate_python_tests(logic_objects))
    
    @staticmethod
    def generate_test_matrix(logic_objects: List[SystemLogic]) -> str:
        """Generate test coverage matrix (what needs testing)."""
        lines = [
            "# Test Coverage Matrix",
            "# Assumption ID | Success Path | Failure Path | Confidence | Notes",
            "",
        ]
        
        for logic in logic_objects:
            success = "✅" if logic.implementation_ready else "❌"
            failure = "✅" if logic.fallback_strategy else "⚠️"
            confidence_icon = {"High": "🟢", "Medium": "🟡", "Low": "🔴"}.get(logic.confidence_level)
            
            lines.append(
                f"{logic.assumption_id} | {success} | {failure} | {confidence_icon} {logic.confidence_level} | "
                f"{logic.implementation_notes or 'Ready'}"
            )
        
        return "\n".join(lines)
    
    @staticmethod
    def save_test_matrix(logic_objects: List[SystemLogic], path: Path) -> None:
        """Save test matrix."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(TestGenerator.generate_test_matrix(logic_objects))


class ArchitectureDocument:
    """Generate architecture documentation from compiled logic."""
    
    @staticmethod
    def generate_architecture_spec(ledger: LogicLedger) -> str:
        """Generate full architecture specification document."""
        summary = ledger.summary()
        impl_status = ledger.implementation_status()
        
        lines = [
            "# System Architecture Specification",
            f"*Generated from {summary['total_logic_objects']} compiled assumptions*\n",
            
            "## Executive Summary\n",
            f"This system is built on {summary['total_logic_objects']} explicit assumptions.",
            f"**{summary['implementable_count']}** are ready to implement immediately.",
            f"**{summary['needs_validation']}** require validation or redesign.\n",
            
            "## Implementation Roadmap\n",
        ]
        
        for phase in impl_status["implementation_plan"]:
            lines.extend([
                f"### {phase['phase']} ({phase['count']} assumptions)",
                f"Assumptions: {', '.join(phase['logic_ids'])}\n"
            ])
        
        lines.extend([
            "## Detailed Logic\n",
        ])
        
        critical = ledger.get_critical_path()
        for logic in critical:
            lines.extend([
                f"### {logic.assumption_id}: {logic.assumption_statement}\n",
                "**Inputs:**",
            ])
            
            for inp in logic.inputs:
                lines.append(f"- {inp}")
            
            lines.append("\n**Conditions:**")
            for cond in logic.conditions:
                lines.append(f"- {cond}")
            
            lines.append("\n**Decision Logic:**")
            for logic_line in logic.decision_logic:
                lines.append(f"- {logic_line}")
            
            lines.append("\n**Outputs:**")
            for out in logic.outputs:
                lines.append(f"- {out}")
            
            lines.extend([
                f"\n**Failure Mode:** {logic.failure_case}",
                f"**Mitigation:** {logic.fallback_strategy}",
                f"**Confidence:** {logic.confidence_level}\n",
            ])
        
        return "\n".join(lines)
    
    @staticmethod
    def save_architecture_spec(ledger: LogicLedger, path: Path) -> None:
        """Save architecture specification."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(ArchitectureDocument.generate_architecture_spec(ledger))
