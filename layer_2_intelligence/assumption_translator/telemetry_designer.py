"""
Telemetry designer using Claude (PROMPT 5).
Designs observable signals so failures are detected early, not explained later.
"""

import os
import anthropic
from typing import List
import json

from logic import SystemLogic
from failure import FailureTaxonomy
from degradation import DegradationStrategy
from telemetry import (
    TelemetryDomain,
    Signal,
    LogEvent,
    Metric,
    ConfidenceIndicator,
    RetentionRequirement,
    SeverityLevel,
    AuditImportance,
    AggregationMethod
)


class TelemetryDesigner:
    """
    Designs telemetry and early-warning signals.
    
    Takes logic (PROMPT 2), failures (PROMPT 3), and degradation strategies (PROMPT 4)
    and designs minimum viable telemetry for production observability.
    Uses Claude Sonnet 4.5 for structured reasoning.
    """
    
    SYSTEM_PROMPT = """You are a systems observability engineer.

You design telemetry so failures are detected early, not explained later.

TASK:
Define the minimum viable telemetry and signals required to monitor this system in production.

RULES:
- Silent failure is unacceptable
- Signals must be measurable
- Prefer fewer signals with high signal-to-noise
- Telemetry must map to specific failure modes

OUTPUT FORMAT (STRICT — DO NOT DEVIATE):

Telemetry Domain: <domain name>
(e.g., Inputs, Logic, Outputs, Performance, Safety, Business)

Signals:
- Signal Name: <name>
  - Description: <what this signal measures>
  - Data Type: <float | boolean | enum | count | string>
  - Normal Range / Expected Behavior: <what's normal>
  - Failure Threshold: <when to alert>
  - Associated Failure Case IDs: <F1, F2, ...>

Events to Log:
- Event Name: <name>
  - Trigger Condition: <when to log>
  - Required Fields: <field1, field2, ...>
  - Severity Level: <Debug | Info | Warning | Error | Critical>

Metrics to Track:
- Metric Name: <name>
  - Definition: <what this metric measures>
  - Aggregation Method: <Sum | Average | Min | Max | Count | P50 | P95 | P99>
  - Alert Threshold: <when to alert>

Confidence / Certainty Indicators (if applicable):
- Indicator Name: <name>
  - Meaning: <what this indicates>
  - When to Degrade Confidence: <conditions>

Retention & Audit Requirements:
- What must be retained: <data description>
  - Minimum retention period: <N days>
  - Audit importance: <Low | Medium | High>

---

Repeat for each Telemetry Domain until all critical failure modes are covered.
No summary. No tooling suggestions."""
    
    def __init__(self, api_key: str = None, model: str = "claude-sonnet-4-20250514"):
        """
        Initialize telemetry designer.
        
        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Claude model to use (Sonnet 4.5 recommended)
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")
        
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
    
    def design(
        self,
        logic: List[SystemLogic],
        failures: List[FailureTaxonomy],
        strategies: List[DegradationStrategy] = None
    ) -> List[TelemetryDomain]:
        """
        Design telemetry domains.
        
        Args:
            logic: System logic from PROMPT 2
            failures: Classified failures from PROMPT 3
            strategies: Degradation strategies from PROMPT 4 (optional)
            
        Returns:
            List of telemetry domains
        """
        # Build user message
        user_message = self._build_user_message(logic, failures, strategies)
        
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
        domains = self._parse_response(response.content[0].text, failures)
        
        return domains
    
    def _build_user_message(
        self,
        logic: List[SystemLogic],
        failures: List[FailureTaxonomy],
        strategies: List[DegradationStrategy] = None
    ) -> str:
        """Build user message with system context."""
        message = "Design telemetry for the following system:\n\n"
        
        message += "=== SYSTEM LOGIC (PROMPT 2) ===\n\n"
        for logic_obj in logic[:10]:  # First 10 for context
            message += f"Logic ID: {logic_obj.logic_id}\n"
            message += f"Description: {logic_obj.description}\n"
            message += f"Inputs: {', '.join(logic_obj.inputs)}\n"
            message += f"Outputs: {', '.join(logic_obj.outputs)}\n"
            message += f"Failure Case: {logic_obj.failure_case}\n\n"
        
        message += "\n=== FAILURE TAXONOMY (PROMPT 3) ===\n\n"
        for failure in failures:
            message += f"Failure ID: {failure.failure_case_id}\n"
            message += f"Description: {failure.failure_description}\n"
            message += f"Class: {failure.failure_class}\n"
            message += f"Severity: {failure.severity}\n"
            message += f"Detection: {failure.detection_method}\n"
            message += f"Time to Detection: {failure.time_to_detection}\n"
            message += f"Blast Radius: {', '.join(failure.blast_radius)}\n\n"
        
        if strategies:
            message += "\n=== DEGRADATION STRATEGIES (PROMPT 4) ===\n\n"
            for strategy in strategies[:5]:  # First 5 for context
                message += f"Degradation ID: {strategy.degradation_id}\n"
                message += f"Failure Case: {strategy.failure_case_id}\n"
                message += f"Entry Condition: {strategy.degraded_mode.entry_condition}\n"
                message += f"Fallback Priority: {strategy.fallback_priority.value}\n\n"
        
        message += "\nDesign telemetry domains covering all critical failures.\n"
        
        return message
    
    def _parse_response(self, text: str, failures: List[FailureTaxonomy]) -> List[TelemetryDomain]:
        """Parse Claude's response into TelemetryDomain objects."""
        domains = []
        
        # Split by domain
        sections = text.split("---")
        
        telemetry_id = 1
        
        for section in sections:
            section = section.strip()
            if not section or len(section) < 50:
                continue
            
            try:
                domain = self._parse_section(section, f"T{telemetry_id}", failures)
                domains.append(domain)
                telemetry_id += 1
            except Exception as e:
                print(f"⚠️  Failed to parse section: {e}")
                continue
        
        return domains
    
    def _parse_section(self, section: str, telemetry_id: str, failures: List[FailureTaxonomy]) -> TelemetryDomain:
        """Parse a single telemetry domain section."""
        lines = section.split("\n")
        
        # Extract domain name
        domain_name = self._extract_field(lines, "Telemetry Domain:")
        
        # Parse signals
        signals = self._parse_signals(lines)
        
        # Parse events
        events = self._parse_events(lines)
        
        # Parse metrics
        metrics = self._parse_metrics(lines)
        
        # Parse confidence indicators
        confidence = self._parse_confidence(lines)
        
        # Parse retention
        retention = self._parse_retention(lines)
        
        # Find which failures this domain covers
        covers_failure_ids = []
        for signal in signals:
            covers_failure_ids.extend(signal.associated_failure_ids)
        covers_failure_ids = list(set(covers_failure_ids))
        
        return TelemetryDomain(
            telemetry_id=telemetry_id,
            domain_name=domain_name,
            signals=signals,
            events=events,
            metrics=metrics,
            confidence_indicators=confidence,
            retention_requirements=retention,
            covers_failure_ids=covers_failure_ids
        )
    
    def _parse_signals(self, lines: List[str]) -> List[Signal]:
        """Parse signals from lines."""
        signals = []
        in_signals = False
        current_signal = {}
        
        for line in lines:
            line = line.strip()
            
            if "Signals:" in line:
                in_signals = True
                continue
            
            if in_signals:
                if line.startswith("Events to Log:") or line.startswith("Metrics to Track:"):
                    if current_signal and "signal_name" in current_signal:
                        signals.append(Signal(**current_signal))
                    break
                
                if line.startswith("- Signal Name:") or (line.startswith("- ") and ":" in line and not line.startswith("  -")):
                    if current_signal and "signal_name" in current_signal:
                        signals.append(Signal(**current_signal))
                    current_signal = {}
                    current_signal["signal_name"] = line.split(":", 1)[1].strip() if ":" in line else line.lstrip("- ").strip()
                
                elif line.startswith("  - Description:"):
                    current_signal["description"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - Data Type:"):
                    current_signal["data_type"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - Normal Range") or line.startswith("  - Expected Behavior:"):
                    current_signal["normal_range"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - Failure Threshold:"):
                    current_signal["failure_threshold"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - Associated Failure"):
                    ids_str = line.split(":", 1)[1].strip()
                    current_signal["associated_failure_ids"] = [i.strip() for i in ids_str.split(",")]
        
        if current_signal and "signal_name" in current_signal:
            # Fill in defaults
            if "description" not in current_signal:
                current_signal["description"] = ""
            if "data_type" not in current_signal:
                current_signal["data_type"] = "float"
            if "normal_range" not in current_signal:
                current_signal["normal_range"] = "TBD"
            if "failure_threshold" not in current_signal:
                current_signal["failure_threshold"] = "TBD"
            if "associated_failure_ids" not in current_signal:
                current_signal["associated_failure_ids"] = []
            
            signals.append(Signal(**current_signal))
        
        return signals
    
    def _parse_events(self, lines: List[str]) -> List[LogEvent]:
        """Parse log events from lines."""
        events = []
        in_events = False
        current_event = {}
        
        for line in lines:
            line = line.strip()
            
            if "Events to Log:" in line:
                in_events = True
                continue
            
            if in_events:
                if line.startswith("Metrics to Track:") or line.startswith("Confidence"):
                    if current_event and "event_name" in current_event:
                        events.append(self._create_log_event(current_event))
                    break
                
                if line.startswith("- Event Name:") or (line.startswith("- ") and ":" in line and not line.startswith("  -")):
                    if current_event and "event_name" in current_event:
                        events.append(self._create_log_event(current_event))
                    current_event = {}
                    current_event["event_name"] = line.split(":", 1)[1].strip() if ":" in line else line.lstrip("- ").strip()
                
                elif line.startswith("  - Trigger Condition:"):
                    current_event["trigger_condition"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - Required Fields:"):
                    fields_str = line.split(":", 1)[1].strip()
                    current_event["required_fields"] = [f.strip() for f in fields_str.split(",")]
                elif line.startswith("  - Severity Level:"):
                    current_event["severity_level"] = line.split(":", 1)[1].strip()
        
        if current_event and "event_name" in current_event:
            events.append(self._create_log_event(current_event))
        
        return events
    
    def _create_log_event(self, data: dict) -> LogEvent:
        """Create LogEvent with defaults."""
        severity_str = data.get("severity_level", "Info")
        try:
            severity = SeverityLevel(severity_str)
        except ValueError:
            severity = SeverityLevel.INFO
        
        return LogEvent(
            event_name=data.get("event_name", ""),
            trigger_condition=data.get("trigger_condition", ""),
            required_fields=data.get("required_fields", []),
            severity_level=severity
        )
    
    def _parse_metrics(self, lines: List[str]) -> List[Metric]:
        """Parse metrics from lines."""
        metrics = []
        in_metrics = False
        current_metric = {}
        
        for line in lines:
            line = line.strip()
            
            if "Metrics to Track:" in line:
                in_metrics = True
                continue
            
            if in_metrics:
                if line.startswith("Confidence") or line.startswith("Retention"):
                    if current_metric and "metric_name" in current_metric:
                        metrics.append(self._create_metric(current_metric))
                    break
                
                if line.startswith("- Metric Name:") or (line.startswith("- ") and ":" in line and not line.startswith("  -")):
                    if current_metric and "metric_name" in current_metric:
                        metrics.append(self._create_metric(current_metric))
                    current_metric = {}
                    current_metric["metric_name"] = line.split(":", 1)[1].strip() if ":" in line else line.lstrip("- ").strip()
                
                elif line.startswith("  - Definition:"):
                    current_metric["definition"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - Aggregation Method:"):
                    current_metric["aggregation_method"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - Alert Threshold:"):
                    current_metric["alert_threshold"] = line.split(":", 1)[1].strip()
        
        if current_metric and "metric_name" in current_metric:
            metrics.append(self._create_metric(current_metric))
        
        return metrics
    
    def _create_metric(self, data: dict) -> Metric:
        """Create Metric with defaults."""
        agg_str = data.get("aggregation_method", "Average")
        try:
            agg = AggregationMethod(agg_str)
        except ValueError:
            agg = AggregationMethod.AVG
        
        return Metric(
            metric_name=data.get("metric_name", ""),
            definition=data.get("definition", ""),
            aggregation_method=agg,
            alert_threshold=data.get("alert_threshold", "TBD")
        )
    
    def _parse_confidence(self, lines: List[str]) -> List[ConfidenceIndicator]:
        """Parse confidence indicators from lines."""
        indicators = []
        in_confidence = False
        current_indicator = {}
        
        for line in lines:
            line = line.strip()
            
            if "Confidence" in line and "Indicators" in line:
                in_confidence = True
                continue
            
            if in_confidence:
                if line.startswith("Retention"):
                    if current_indicator and "indicator_name" in current_indicator:
                        indicators.append(ConfidenceIndicator(**current_indicator))
                    break
                
                if line.startswith("- Indicator Name:") or (line.startswith("- ") and ":" in line and not line.startswith("  -")):
                    if current_indicator and "indicator_name" in current_indicator:
                        indicators.append(ConfidenceIndicator(**current_indicator))
                    current_indicator = {}
                    current_indicator["indicator_name"] = line.split(":", 1)[1].strip() if ":" in line else line.lstrip("- ").strip()
                
                elif line.startswith("  - Meaning:"):
                    current_indicator["meaning"] = line.split(":", 1)[1].strip()
                elif line.startswith("  - When to Degrade"):
                    current_indicator["when_to_degrade"] = line.split(":", 1)[1].strip()
        
        if current_indicator and "indicator_name" in current_indicator:
            if "meaning" not in current_indicator:
                current_indicator["meaning"] = ""
            if "when_to_degrade" not in current_indicator:
                current_indicator["when_to_degrade"] = ""
            indicators.append(ConfidenceIndicator(**current_indicator))
        
        return indicators
    
    def _parse_retention(self, lines: List[str]) -> List[RetentionRequirement]:
        """Parse retention requirements from lines."""
        requirements = []
        in_retention = False
        current_req = {}
        
        for line in lines:
            line = line.strip()
            
            if "Retention" in line and "Audit" in line:
                in_retention = True
                continue
            
            if in_retention:
                if line.startswith("- What must be retained:"):
                    if current_req:
                        requirements.append(self._create_retention(current_req))
                    current_req = {"what_to_retain": line.split(":", 1)[1].strip()}
                
                elif line.startswith("  - Minimum retention period:"):
                    days_str = line.split(":", 1)[1].strip().split()[0]
                    try:
                        current_req["minimum_retention_days"] = int(days_str)
                    except:
                        current_req["minimum_retention_days"] = 30
                
                elif line.startswith("  - Audit importance:"):
                    current_req["audit_importance"] = line.split(":", 1)[1].strip()
        
        if current_req:
            requirements.append(self._create_retention(current_req))
        
        return requirements
    
    def _create_retention(self, data: dict) -> RetentionRequirement:
        """Create RetentionRequirement with defaults."""
        importance_str = data.get("audit_importance", "Medium")
        try:
            importance = AuditImportance(importance_str)
        except ValueError:
            importance = AuditImportance.MEDIUM
        
        return RetentionRequirement(
            what_to_retain=data.get("what_to_retain", ""),
            minimum_retention_days=data.get("minimum_retention_days", 30),
            audit_importance=importance
        )
    
    def _extract_field(self, lines: List[str], field_name: str) -> str:
        """Extract a single field value."""
        for line in lines:
            if field_name in line:
                value = line.split(field_name, 1)[1].strip()
                if value:
                    return value
        return "Unknown"
    
    def validate_telemetry(self, domain: TelemetryDomain) -> dict:
        """
        Validate telemetry domain quality.
        
        Returns:
            dict with 'is_valid' (bool) and 'issues' (list)
        """
        issues = []
        
        # Check signals are specific
        for signal in domain.signals:
            if "TBD" in signal.normal_range or "TBD" in signal.failure_threshold:
                issues.append(f"Signal '{signal.signal_name}' has undefined thresholds")
            
            if not signal.associated_failure_ids:
                issues.append(f"Signal '{signal.signal_name}' not linked to any failure cases")
        
        # Check events have required fields
        for event in domain.events:
            if not event.required_fields:
                issues.append(f"Event '{event.event_name}' has no required fields")
        
        # Check metrics have thresholds
        for metric in domain.metrics:
            if "TBD" in metric.alert_threshold or not metric.alert_threshold:
                issues.append(f"Metric '{metric.metric_name}' has no alert threshold")
        
        # Check coverage
        if not domain.covers_failure_ids:
            issues.append("Domain doesn't cover any failure cases")
        
        # Check signal-to-noise
        ratio = domain.signal_to_noise_ratio()
        if ratio > 10:
            issues.append(f"High signal-to-noise ratio ({ratio:.1f}) - too many observability points per failure")
        
        return {
            "is_valid": len(issues) == 0,
            "issues": issues
        }
