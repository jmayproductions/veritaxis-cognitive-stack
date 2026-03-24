"""
Logic compiler - converts assumptions to executable system logic.
This is the bridge between assumptions and implementation.
"""

import json
import re
from typing import List
from anthropic import Anthropic
from assumption import Assumption
from logic import SystemLogic, ConfidenceLevel


class LogicCompiler:
    """
    Compiles assumptions into executable system logic.
    Transforms: Assumption → Inputs/Conditions/Logic/Outputs/Failures/Fallbacks
    """
    
    SYSTEM_PROMPT = """You are a systems logic compiler.

You translate assumptions into implementation-ready system logic.
You do NOT redesign the product.
You do NOT invent features.
You do NOT soften failure.

TASK:
Convert each assumption into executable system logic.

RULES:
- Every assumption MUST produce logic
- Logic must be deterministic and testable
- If logic cannot be derived, mark the assumption as UNIMPLEMENTABLE
- Failure cases are mandatory - no vague generic failures
- Fallbacks must be specific and actionable

OUTPUT FORMAT (STRICT JSON):
For each assumption, return a JSON object with this structure:
{
  "assumption_id": "A1",
  "assumption_statement": "Original assumption text",
  "inputs": ["What system observes/receives"],
  "conditions": ["Boolean-testable condition", "IF X THEN Y"],
  "decision_logic": ["IF condition THEN action", "AND/OR next condition"],
  "outputs": ["What the system produces/changes"],
  "failure_case": "Specific, concrete way this assumption fails in reality",
  "fallback_strategy": "Exact actionable response when failure occurs",
  "confidence_level": "High|Medium|Low",
  "implementation_ready": true|false,
  "implementation_notes": "Any warnings or special requirements"
}

Return an array of these objects. No commentary. Only JSON."""
    
    def __init__(self, model: str = "claude-3-5-sonnet-20241022"):
        """Initialize compiler with Claude Sonnet 4.5 (or alternative)."""
        self.client = Anthropic()
        self.model = model
    
    def compile(self, assumptions: List[Assumption]) -> List[SystemLogic]:
        """
        Compile assumptions into system logic.
        
        Args:
            assumptions: List of Assumption objects from extraction
            
        Returns:
            List of SystemLogic objects - executable representations
        """
        # Format assumptions for Claude
        assumption_text = self._format_assumptions(assumptions)
        
        # Request compilation
        response = self.client.messages.create(
            model=self.model,
            max_tokens=8192,
            system=self.SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": f"Compile these assumptions into system logic:\n\n{assumption_text}"}
            ]
        )
        
        assistant_text = response.content[0].text
        
        # Parse response
        logic_objects = self._parse_logic(assistant_text)
        return logic_objects
    
    def compile_assumption(self, assumption: Assumption) -> SystemLogic:
        """Compile a single assumption into logic."""
        result = self.compile([assumption])
        return result[0] if result else None
    
    def _format_assumptions(self, assumptions: List[Assumption]) -> str:
        """Format assumptions for Claude input."""
        lines = []
        for a in assumptions:
            lines.extend([
                f"Assumption ID: {a.id}",
                f"Statement: {a.statement}",
                f"Type: {a.type}",
                f"Clarity: {a.clarity}",
                f"Severity: {a.severity}",
                f"Why: {a.why_it_exists}",
                f"What Breaks: {a.what_breaks}",
                ""
            ])
        return "\n".join(lines)
    
    def _parse_logic(self, response_text: str) -> List[SystemLogic]:
        """Parse Claude's JSON response into SystemLogic objects."""
        try:
            # Extract JSON array from response
            json_match = re.search(r'\[\s*\{.*\}\s*\]', response_text, re.DOTALL)
            if not json_match:
                raise ValueError("No JSON array found in response")
            
            json_str = json_match.group(0)
            data = json.loads(json_str)
            
            logic_objects = []
            for logic_data in data:
                logic = SystemLogic(
                    assumption_id=logic_data.get("assumption_id", ""),
                    assumption_statement=logic_data.get("assumption_statement", ""),
                    inputs=logic_data.get("inputs", []),
                    conditions=logic_data.get("conditions", []),
                    decision_logic=logic_data.get("decision_logic", []),
                    outputs=logic_data.get("outputs", []),
                    failure_case=logic_data.get("failure_case", ""),
                    fallback_strategy=logic_data.get("fallback_strategy", ""),
                    confidence_level=logic_data.get("confidence_level", "Medium"),
                    implementation_ready=logic_data.get("implementation_ready", True),
                    implementation_notes=logic_data.get("implementation_notes"),
                )
                logic_objects.append(logic)
            
            return logic_objects
        
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse Claude response as JSON: {e}")
    
    def validate_logic(self, logic: SystemLogic) -> dict:
        """
        Validate system logic for implementation readiness.
        
        Returns:
            Quality metrics and issues
        """
        issues = []
        
        # Check inputs are specific
        for inp in logic.inputs:
            if inp.lower() in ["user", "user intent", "system", "system state"]:
                issues.append(f"Vague input: '{inp}' - must be specific observable")
        
        # Check conditions are boolean-testable
        for cond in logic.conditions:
            if not any(op in cond.lower() for op in ["==", ">", "<", "!=", "if", "and", "or"]):
                issues.append(f"Non-testable condition: '{cond}' - must be boolean")
        
        # Check failure case is specific
        if not logic.failure_case or logic.failure_case in ["it doesn't work", "error", "fails"]:
            issues.append("Failure case too generic - must describe exact failure mode")
        
        # Check fallback is actionable
        if not logic.fallback_strategy or logic.fallback_strategy == "notify admin":
            issues.append("Fallback strategy too vague - must be specific action")
        
        # Check decision logic exists
        if not logic.decision_logic:
            issues.append("No decision logic defined")
        
        # Check outputs exist
        if not logic.outputs:
            issues.append("No outputs defined")
        
        return {
            "is_valid": len(issues) == 0,
            "issues": issues,
            "implementation_ready": logic.implementation_ready,
            "confidence": logic.confidence_level,
            "risk_level": "low" if logic.confidence_level == "High" else "medium" if logic.confidence_level == "Medium" else "high"
        }
    
    def generate_test_cases(self, logic: SystemLogic) -> dict:
        """
        Generate test cases from system logic.
        Useful for engineers to build tests directly.
        """
        return {
            "assumption_id": logic.assumption_id,
            "unit_tests": [
                {
                    "name": f"test_{logic.assumption_id}_success_path",
                    "setup": f"Given inputs: {', '.join(logic.inputs[:2])}",
                    "conditions": f"When all conditions met: {logic.conditions[0] if logic.conditions else 'N/A'}",
                    "expected": f"Then system: {logic.outputs[0] if logic.outputs else 'N/A'}"
                },
                {
                    "name": f"test_{logic.assumption_id}_failure_path",
                    "setup": f"Given assumption breaks: {logic.failure_case}",
                    "conditions": "When failure is detected",
                    "expected": f"Then system: {logic.fallback_strategy}"
                }
            ],
            "integration_tests": [
                {
                    "name": f"test_{logic.assumption_id}_degradation",
                    "scenario": f"Verify system degrades gracefully when: {logic.failure_case}",
                    "validation": f"Confirm fallback executes: {logic.fallback_strategy}"
                }
            ],
            "confidence_level": logic.confidence_level
        }
