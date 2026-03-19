"""
Failure classifier - converts system logic failures into formal taxonomy.
Uses Claude to classify, detect, and define response strategies.
"""

import json
import re
from typing import List
from anthropic import Anthropic
from logic import SystemLogic
from failure import FailureTaxonomy, FailureClass, DetectionTime, BlastRadius, Severity, AcceptabilityStatus


class FailureClassifier:
    """
    Classifies failure cases into formal taxonomy with detection and response.
    Makes failure survivable, not just predictable.
    """
    
    SYSTEM_PROMPT = """You are a failure-first systems architect.

You assume the system WILL fail.
Your job is to classify, contain, and control failure.

You do NOT minimize risk.
You do NOT assume happy paths.
You do NOT accept vague mitigation.

TASK:
Given executable system logic with defined failure cases, build a formal failure taxonomy and response map.

RULES:
- Every failure case MUST be classified
- Some failures are unacceptable — label them honestly
- Silent failure is the worst failure
- Prefer degraded operation over full stop when possible
- Be specific about detection signals (not "monitor system")
- Be specific about responses (not just "notify admin")

FAILURE CLASSES (USE ONLY THESE):
- Input Failure
- Logic Failure
- Data Integrity Failure
- Dependency Failure
- Performance Failure
- Security / Abuse Failure
- User Harm Failure
- Business / Legal Failure
- Unknown / Emergent Failure

OUTPUT FORMAT (STRICT JSON):
Return a JSON array of failure taxonomy objects with this structure:
{
  "failure_case_id": "F1",
  "originating_assumption_id": "A1",
  "failure_description": "Exact description of what fails",
  "failure_class": "One of the 9 failure classes above",
  "trigger_signal": "Observable signal that failure occurred",
  "detection_method": "How the system detects this (metrics, logs, health checks)",
  "time_to_detection": "Immediate|Delayed|Silent",
  "blast_radius": ["Local", "System-Wide", "External Users", "Legal / Reputational"],
  "severity": "Low|Medium|High|Critical|Existential",
  "is_acceptable": "Yes|No",
  "immediate_action": "First thing system does when detected",
  "degraded_mode_behavior": "How system operates in degraded state",
  "escalation_condition": "When to escalate to humans",
  "hard_stop_condition": "When system must shut down (null if not applicable)",
  "automatic_recovery": "Can system recover automatically? How?",
  "manual_recovery": "Steps for manual recovery",
  "data_repair_required": true|false,
  "logging_requirement": "What must be logged for this failure",
  "retention_importance": "Why logs must be retained, for how long"
}

Return only the JSON array. No commentary."""
    
    def __init__(self, model: str = "claude-opus-4-20250514"):
        """
        Initialize classifier with Claude Opus (preferred for risk reasoning).
        
        Args:
            model: Claude model to use (Opus preferred, Sonnet 4.5 acceptable)
        """
        self.client = Anthropic()
        self.model = model
    
    def classify(self, logic_objects: List[SystemLogic]) -> List[FailureTaxonomy]:
        """
        Classify failure cases from system logic.
        
        Args:
            logic_objects: List of SystemLogic objects from PROMPT 2
            
        Returns:
            List of FailureTaxonomy objects
        """
        # Format logic for Claude
        logic_text = self._format_logic(logic_objects)
        
        # Request classification
        response = self.client.messages.create(
            model=self.model,
            max_tokens=16384,
            system=self.SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": f"Classify these failure cases:\n\n{logic_text}"}
            ]
        )
        
        assistant_text = response.content[0].text
        
        # Parse response
        failures = self._parse_failures(assistant_text)
        return failures
    
    def classify_single(self, logic_obj: SystemLogic) -> FailureTaxonomy:
        """Classify a single failure case."""
        result = self.classify([logic_obj])
        return result[0] if result else None
    
    def _format_logic(self, logic_objects: List[SystemLogic]) -> str:
        """Format system logic for Claude input."""
        lines = []
        for logic in logic_objects:
            lines.extend([
                f"Assumption ID: {logic.assumption_id}",
                f"Statement: {logic.assumption_statement}",
                f"Failure Case: {logic.failure_case}",
                f"Fallback Strategy: {logic.fallback_strategy}",
                f"Confidence Level: {logic.confidence_level}",
                f"Inputs: {', '.join(logic.inputs)}",
                f"Conditions: {', '.join(logic.conditions)}",
                f"Outputs: {', '.join(logic.outputs)}",
                ""
            ])
        return "\n".join(lines)
    
    def _parse_failures(self, response_text: str) -> List[FailureTaxonomy]:
        """Parse Claude's JSON response into FailureTaxonomy objects."""
        try:
            # Extract JSON array from response
            json_match = re.search(r'\[\s*\{.*\}\s*\]', response_text, re.DOTALL)
            if not json_match:
                raise ValueError("No JSON array found in response")
            
            json_str = json_match.group(0)
            data = json.loads(json_str)
            
            failures = []
            for failure_data in data:
                failure = FailureTaxonomy(
                    failure_case_id=failure_data.get("failure_case_id", ""),
                    originating_assumption_id=failure_data.get("originating_assumption_id", ""),
                    failure_description=failure_data.get("failure_description", ""),
                    failure_class=failure_data.get("failure_class", "Unknown / Emergent Failure"),
                    trigger_signal=failure_data.get("trigger_signal", ""),
                    detection_method=failure_data.get("detection_method", ""),
                    time_to_detection=failure_data.get("time_to_detection", "Delayed"),
                    blast_radius=failure_data.get("blast_radius", []),
                    severity=failure_data.get("severity", "Medium"),
                    is_acceptable=failure_data.get("is_acceptable", "Yes"),
                    immediate_action=failure_data.get("immediate_action", ""),
                    degraded_mode_behavior=failure_data.get("degraded_mode_behavior", ""),
                    escalation_condition=failure_data.get("escalation_condition", ""),
                    hard_stop_condition=failure_data.get("hard_stop_condition"),
                    automatic_recovery=failure_data.get("automatic_recovery", ""),
                    manual_recovery=failure_data.get("manual_recovery", ""),
                    data_repair_required=failure_data.get("data_repair_required", False),
                    logging_requirement=failure_data.get("logging_requirement", ""),
                    retention_importance=failure_data.get("retention_importance", ""),
                )
                failures.append(failure)
            
            return failures
        
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse Claude response as JSON: {e}")
    
    def validate_taxonomy(self, failure: FailureTaxonomy) -> dict:
        """
        Validate failure taxonomy for quality.
        
        Returns:
            Quality metrics and issues
        """
        issues = []
        
        # Check for vague detection
        vague_detection = ["monitor", "check system", "observe", "watch"]
        if any(phrase in failure.detection_method.lower() for phrase in vague_detection):
            issues.append(f"Vague detection method: '{failure.detection_method}'")
        
        # Check for vague responses
        if failure.immediate_action.lower() in ["notify admin", "alert team", "log error"]:
            issues.append(f"Vague immediate action: '{failure.immediate_action}'")
        
        # Check silent failures
        if failure.is_silent() and failure.is_acceptable == "Yes":
            issues.append("Silent failure marked as acceptable - high risk")
        
        # Check unacceptable failures without hard stop
        if failure.is_unacceptable() and not failure.hard_stop_condition:
            issues.append("Unacceptable failure lacks hard stop condition")
        
        # Check degraded mode
        if not failure.degraded_mode_behavior or failure.degraded_mode_behavior == "N/A":
            issues.append("No degraded mode defined - system may crash")
        
        # Check logging
        if not failure.logging_requirement:
            issues.append("No logging requirement defined")
        
        return {
            "is_valid": len(issues) == 0,
            "issues": issues,
            "severity": failure.severity,
            "acceptable": failure.is_acceptable,
            "silent": failure.is_silent(),
            "critical": failure.is_critical()
        }
    
    def generate_stress_map(self, failures: List[FailureTaxonomy]) -> dict:
        """
        Generate stress map showing failure relationships and cascades.
        
        Returns:
            Stress map with failure clusters and dependencies
        """
        # Group by failure class
        by_class = {}
        for failure in failures:
            if failure.failure_class not in by_class:
                by_class[failure.failure_class] = []
            by_class[failure.failure_class].append(failure)
        
        # Identify critical paths
        unacceptable = [f for f in failures if f.is_unacceptable()]
        silent = [f for f in failures if f.is_silent()]
        critical = [f for f in failures if f.is_critical()]
        hard_stops = [f for f in failures if f.requires_hard_stop()]
        
        # Blast radius analysis
        blast_counts = {
            "Local": 0,
            "System-Wide": 0,
            "External Users": 0,
            "Legal / Reputational": 0
        }
        
        for failure in failures:
            for radius in failure.blast_radius:
                blast_counts[radius] = blast_counts.get(radius, 0) + 1
        
        return {
            "total_failures": len(failures),
            "by_class": {k: len(v) for k, v in by_class.items()},
            "unacceptable_count": len(unacceptable),
            "silent_failures": len(silent),
            "critical_failures": len(critical),
            "hard_stop_required": len(hard_stops),
            "blast_radius_distribution": blast_counts,
            "high_risk_zones": [
                k for k, v in by_class.items()
                if len([f for f in v if f.is_critical()]) > 0
            ]
        }
