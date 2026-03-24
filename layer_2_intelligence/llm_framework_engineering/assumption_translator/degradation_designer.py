"""
Degradation strategy designer using Claude (PROMPT 4).
Designs professional failure behavior: how systems limp before they collapse.
"""

import os
import anthropic
from typing import List
import json

from failure import FailureTaxonomy
from degradation import (
    DegradationStrategy,
    SystemMode,
    DegradedMode,
    ExitCriteria,
    FallbackPriority
)


class DegradationDesigner:
    """
    Designs degraded mode architecture for failures.
    
    Takes classified failures (PROMPT 3) and designs explicit survival postures.
    Uses Claude Opus for best systems reasoning and tradeoff analysis.
    """
    
    SYSTEM_PROMPT = """You are a resilience engineer designing degraded system behavior.

You assume:
- The system is partially broken
- Users are still interacting
- Data integrity matters more than feature completeness

TASK:
Design fallback and degradation behavior for each critical or unacceptable failure.

RULES:
- Every Critical or Existential failure MUST have a degraded mode
- Degraded modes must be explicit, not "best effort"
- Some features must be disabled to preserve trust
- Prefer predictability over cleverness

OUTPUT FORMAT (STRICT — DO NOT DEVIATE):

Failure Case ID: <ID>
Failure Class: <class>
Severity: <severity>

Primary System Mode (Healthy):
- Allowed Capabilities:
  • <capability 1>
  • <capability 2>
  ...
- Disallowed Capabilities:
  • <capability 1>
  • <capability 2>
  ...

Degraded Mode:
- Entry Condition: <specific trigger>
- Allowed Capabilities:
  • <capability 1>
  • <capability 2>
  ...
- Disabled Capabilities:
  • <capability 1>
  • <capability 2>
  ...
- User-Facing Behavior: <clear description>
- Data Handling Rules: <explicit rules>
- Time Limit in Degraded Mode: <N minutes OR Indefinite>

Fallback Priority: [Degrade | Freeze | Rollback | Shut Down]

Exit Criteria:
- Signals Required to Restore Normal Operation:
  • <signal 1>
  • <signal 2>
  ...
- Manual Approval Required: [Yes | No]

Notes: <only if necessary>

---

Repeat for ALL relevant failures.
No summary. No commentary."""
    
    def __init__(self, api_key: str = None, model: str = "claude-opus-4-20250514"):
        """
        Initialize degradation designer.
        
        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Claude model to use (Opus recommended)
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")
        
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
    
    def design(self, failures: List[FailureTaxonomy]) -> List[DegradationStrategy]:
        """
        Design degradation strategies for failures.
        
        Args:
            failures: List of classified failures from PROMPT 3
            
        Returns:
            List of degradation strategies
        """
        # Filter to critical/unacceptable failures
        relevant_failures = [
            f for f in failures
            if f.severity in ["Critical", "Existential"] or f.is_acceptable == "No"
        ]
        
        if not relevant_failures:
            print("⚠️  No critical or unacceptable failures found.")
            return []
        
        # Build user message with failure taxonomy
        user_message = self._build_user_message(relevant_failures)
        
        # Call Claude
        response = self.client.messages.create(
            model=self.model,
            max_tokens=8000,
            system=self.SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_message}
            ]
        )
        
        # Parse response
        strategies = self._parse_response(response.content[0].text)
        
        return strategies
    
    def design_single(self, failure: FailureTaxonomy) -> DegradationStrategy:
        """
        Design degradation strategy for a single failure.
        
        Args:
            failure: Classified failure from PROMPT 3
            
        Returns:
            Degradation strategy
        """
        strategies = self.design([failure])
        if not strategies:
            raise ValueError(f"Failed to design strategy for {failure.failure_case_id}")
        return strategies[0]
    
    def _build_user_message(self, failures: List[FailureTaxonomy]) -> str:
        """Build user message with failure taxonomy."""
        message = "Design degradation strategies for the following failures:\n\n"
        
        for failure in failures:
            message += f"Failure Case ID: {failure.failure_case_id}\n"
            message += f"Description: {failure.failure_description}\n"
            message += f"Failure Class: {failure.failure_class}\n"
            message += f"Severity: {failure.severity}\n"
            message += f"Trigger Signal: {failure.trigger_signal}\n"
            message += f"Detection Method: {failure.detection_method}\n"
            message += f"Blast Radius: {', '.join(failure.blast_radius)}\n"
            message += f"Acceptability: {failure.is_acceptable}\n"
            message += f"Current Fallback Strategy: {failure.fallback_strategy}\n"
            message += "\n---\n\n"
        
        return message
    
    def _parse_response(self, text: str) -> List[DegradationStrategy]:
        """Parse Claude's response into DegradationStrategy objects."""
        strategies = []
        
        # Split by failure case
        sections = text.split("---")
        
        degradation_id = 1
        
        for section in sections:
            section = section.strip()
            if not section or len(section) < 50:
                continue
            
            try:
                strategy = self._parse_section(section, f"D{degradation_id}")
                strategies.append(strategy)
                degradation_id += 1
            except Exception as e:
                print(f"⚠️  Failed to parse section: {e}")
                continue
        
        return strategies
    
    def _parse_section(self, section: str, degradation_id: str) -> DegradationStrategy:
        """Parse a single failure section."""
        lines = section.split("\n")
        
        # Extract fields
        failure_case_id = self._extract_field(lines, "Failure Case ID:")
        failure_class = self._extract_field(lines, "Failure Class:")
        severity = self._extract_field(lines, "Severity:")
        
        # Primary mode
        primary_allowed = self._extract_list(lines, "Primary System Mode", "Allowed Capabilities:")
        primary_disallowed = self._extract_list(lines, "Primary System Mode", "Disallowed Capabilities:")
        
        # Degraded mode
        entry_condition = self._extract_field(lines, "Entry Condition:")
        degraded_allowed = self._extract_list(lines, "Degraded Mode:", "Allowed Capabilities:")
        degraded_disabled = self._extract_list(lines, "Degraded Mode:", "Disabled Capabilities:")
        user_facing = self._extract_field(lines, "User-Facing Behavior:")
        data_handling = self._extract_field(lines, "Data Handling Rules:")
        time_limit_str = self._extract_field(lines, "Time Limit in Degraded Mode:")
        
        # Parse time limit
        time_limit = None
        if time_limit_str and "Indefinite" not in time_limit_str:
            try:
                time_limit = int(time_limit_str.split()[0])
            except:
                pass
        
        # Fallback priority
        fallback_str = self._extract_field(lines, "Fallback Priority:")
        fallback_priority = self._parse_fallback_priority(fallback_str)
        
        # Exit criteria
        signals = self._extract_list(lines, "Exit Criteria:", "Signals Required")
        manual_approval_str = self._extract_field(lines, "Manual Approval Required:")
        manual_approval = "Yes" in manual_approval_str if manual_approval_str else False
        
        # Notes
        notes = self._extract_field(lines, "Notes:")
        
        return DegradationStrategy(
            degradation_id=degradation_id,
            failure_case_id=failure_case_id,
            failure_class=failure_class,
            severity=severity,
            primary_mode=SystemMode(
                mode_name="Healthy",
                allowed_capabilities=primary_allowed,
                disallowed_capabilities=primary_disallowed
            ),
            degraded_mode=DegradedMode(
                entry_condition=entry_condition,
                allowed_capabilities=degraded_allowed,
                disabled_capabilities=degraded_disabled,
                user_facing_behavior=user_facing,
                data_handling_rules=data_handling,
                time_limit_minutes=time_limit
            ),
            fallback_priority=fallback_priority,
            exit_criteria=ExitCriteria(
                signals_required=signals,
                manual_approval_required=manual_approval
            ),
            notes=notes if notes else None
        )
    
    def _extract_field(self, lines: List[str], field_name: str) -> str:
        """Extract a single field value."""
        for i, line in enumerate(lines):
            if field_name in line:
                value = line.split(field_name, 1)[1].strip()
                if value:
                    return value
        return ""
    
    def _extract_list(self, lines: List[str], section: str, field_name: str) -> List[str]:
        """Extract a bulleted list."""
        items = []
        in_section = False
        in_field = False
        
        for line in lines:
            if section and section in line:
                in_section = True
            
            if in_section and field_name in line:
                in_field = True
                continue
            
            if in_field:
                line = line.strip()
                if line.startswith("•") or line.startswith("-"):
                    item = line.lstrip("•-").strip()
                    if item:
                        items.append(item)
                elif line.startswith("- ") and ":" in line and not line.startswith("-  •"):
                    # End of list
                    break
                elif line and not line.startswith(" ") and ":" in line:
                    # New section
                    break
        
        return items
    
    def _parse_fallback_priority(self, text: str) -> FallbackPriority:
        """Parse fallback priority from text."""
        text = text.upper()
        if "DEGRADE" in text:
            return FallbackPriority.DEGRADE
        elif "FREEZE" in text:
            return FallbackPriority.FREEZE
        elif "ROLLBACK" in text:
            return FallbackPriority.ROLLBACK
        elif "SHUT" in text:
            return FallbackPriority.SHUT_DOWN
        else:
            return FallbackPriority.DEGRADE
    
    def validate_strategy(self, strategy: DegradationStrategy) -> dict:
        """
        Validate degradation strategy quality.
        
        Returns:
            dict with 'is_valid' (bool) and 'issues' (list)
        """
        issues = []
        
        # Check degraded mode has fewer capabilities
        if len(strategy.degraded_mode.allowed_capabilities) >= len(strategy.primary_mode.allowed_capabilities):
            issues.append("Degraded mode should have FEWER capabilities than primary mode")
        
        # Check user-facing behavior is specific
        if len(strategy.degraded_mode.user_facing_behavior) < 20:
            issues.append("User-facing behavior too vague")
        
        # Check data handling rules exist
        if len(strategy.degraded_mode.data_handling_rules) < 15:
            issues.append("Data handling rules too vague")
        
        # Check exit criteria are specific
        if not strategy.exit_criteria.signals_required:
            issues.append("Exit criteria must have specific signals")
        
        # Check time limit for DEGRADE priority
        if strategy.fallback_priority == FallbackPriority.DEGRADE:
            if not strategy.degraded_mode.time_limit_minutes:
                issues.append("DEGRADE priority should have time limit (or explicitly Indefinite)")
        
        # Check SHUT_DOWN isn't overused
        if strategy.fallback_priority == FallbackPriority.SHUT_DOWN:
            if strategy.severity not in ["Critical", "Existential"]:
                issues.append("SHUT_DOWN should be reserved for Critical/Existential failures")
        
        return {
            "is_valid": len(issues) == 0,
            "issues": issues
        }
