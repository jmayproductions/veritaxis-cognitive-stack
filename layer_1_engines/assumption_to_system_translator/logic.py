"""
System logic data model - executable representation of assumptions.
Directly implementable, testable, and debuggable.
"""

from dataclasses import dataclass, asdict, field
from typing import List, Optional, Literal
from datetime import datetime
import json


ConfidenceLevel = Literal["High", "Medium", "Low"]


@dataclass
class SystemLogic:
    """
    Represents an assumption compiled into executable system logic.
    Each assumption becomes: inputs → conditions → decision → outputs → failures → fallbacks.
    """
    
    # Reference
    assumption_id: str
    assumption_statement: str
    
    # Executable logic components
    inputs: List[str]  # What the system observes/receives
    conditions: List[str]  # Boolean-testable preconditions
    decision_logic: List[str]  # IF/THEN/AND/OR statements
    outputs: List[str]  # What the system produces/changes
    
    # Failure & mitigation
    failure_case: str  # Exact description of how this assumption fails
    fallback_strategy: str  # What system does when assumption breaks
    confidence_level: ConfidenceLevel
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    implementation_ready: bool = True  # False if unimplementable
    implementation_notes: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        d = asdict(self)
        d["created_at"] = self.created_at.isoformat()
        return d
    
    @classmethod
    def from_dict(cls, data: dict) -> "SystemLogic":
        """Create from dictionary."""
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        return cls(**data)
    
    def to_json(self) -> str:
        """Export as JSON (for engineers)."""
        return json.dumps(self.to_dict(), indent=2)
    
    def to_yaml_like(self) -> str:
        """Export as YAML-like format (readable structure)."""
        lines = [
            f"Assumption ID: {self.assumption_id}",
            f"Statement: {self.assumption_statement}",
            "",
            "Inputs:",
        ]
        
        for inp in self.inputs:
            lines.append(f"  - {inp}")
        
        lines.append("\nConditions:")
        for cond in self.conditions:
            lines.append(f"  - {cond}")
        
        lines.append("\nDecision Logic:")
        for logic in self.decision_logic:
            lines.append(f"  {logic}")
        
        lines.append("\nOutputs:")
        for out in self.outputs:
            lines.append(f"  - {out}")
        
        lines.extend([
            "",
            f"Failure Case:",
            f"  {self.failure_case}",
            "",
            f"Fallback / Mitigation:",
            f"  {self.fallback_strategy}",
            "",
            f"Confidence Level: {self.confidence_level}",
            f"Implementation Ready: {'✅' if self.implementation_ready else '⚠️'}",
        ])
        
        if self.implementation_notes:
            lines.extend([
                "",
                f"Implementation Notes:",
                f"  {self.implementation_notes}"
            ])
        
        lines.append("")
        return "\n".join(lines)
    
    def to_pseudocode(self) -> str:
        """Export as executable pseudocode."""
        lines = [
            f"// Assumption {self.assumption_id}: {self.assumption_statement}",
            f"function validate_assumption_{self.assumption_id}() {{",
            "",
            "  // INPUTS",
        ]
        
        for inp in self.inputs:
            lines.append(f"  const input_{inp.replace(' ', '_').lower()} = system.observe('{inp}')")
        
        lines.append("\n  // CONDITIONS - All must be true")
        for i, cond in enumerate(self.conditions):
            var_name = f"condition_{i}"
            lines.append(f"  const {var_name} = {cond}")
        
        lines.append("\n  // DECISION LOGIC")
        lines.append("  let result;")
        for logic in self.decision_logic:
            lines.append(f"  {logic}")
        
        lines.append("\n  // OUTPUTS")
        for out in self.outputs:
            lines.append(f"  system.execute('{out}')")
        
        lines.extend([
            "",
            "  // FAILURE HANDLING",
            f"  if (!assumptions_valid) {{",
            f"    // Failure: {self.failure_case}",
            f"    // Mitigation: {self.fallback_strategy}",
            f"    system.fallback('{self.fallback_strategy}')",
            "  }",
            "}",
        ])
        
        return "\n".join(lines)
    
    def get_test_spec(self) -> dict:
        """Generate test specification from logic."""
        return {
            "assumption_id": self.assumption_id,
            "test_name": f"test_assumption_{self.assumption_id}",
            "input_fixtures": self.inputs,
            "conditions_to_verify": self.conditions,
            "expected_outputs": self.outputs,
            "failure_test": {
                "name": f"test_assumption_{self.assumption_id}_failure",
                "trigger": self.failure_case,
                "expected_behavior": self.fallback_strategy
            },
            "confidence_level": self.confidence_level
        }
    
    def __str__(self) -> str:
        """CLI-friendly representation."""
        status = "✅" if self.implementation_ready else "⚠️"
        return f"{status} [{self.assumption_id}] {self.assumption_statement[:50]}... (Confidence: {self.confidence_level})"
