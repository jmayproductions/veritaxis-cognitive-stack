"""
Export utilities for failure taxonomy.
Generates incident response runbooks, telemetry specs, and compliance docs.
"""

import json
import csv
from pathlib import Path
from typing import List
from failure import FailureTaxonomy
from failure_ledger import FailureLedger


class FailureExporter:
    """Export failure taxonomy in formats for operations and compliance."""
    
    @staticmethod
    def to_json(failures: List[FailureTaxonomy], pretty: bool = True) -> str:
        """Export as JSON (machine-readable)."""
        data = [f.to_dict() for f in failures]
        indent = 2 if pretty else None
        return json.dumps(data, indent=indent)
    
    @staticmethod
    def save_json(failures: List[FailureTaxonomy], path: Path) -> None:
        """Save to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(FailureExporter.to_json(failures, pretty=True))
    
    @staticmethod
    def to_yaml_structure(failures: List[FailureTaxonomy]) -> str:
        """Export as YAML-like structure."""
        lines = ["# Failure Taxonomy\n"]
        
        for failure in failures:
            lines.append(failure.to_yaml_like())
            lines.append("---\n")
        
        return "\n".join(lines)
    
    @staticmethod
    def save_yaml(failures: List[FailureTaxonomy], path: Path) -> None:
        """Save to YAML-like file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(FailureExporter.to_yaml_structure(failures))
    
    @staticmethod
    def to_csv(failures: List[FailureTaxonomy]) -> str:
        """Export as CSV (for spreadsheets)."""
        import io
        
        output = io.StringIO()
        fieldnames = [
            "Failure_ID",
            "Assumption_ID",
            "Description",
            "Class",
            "Trigger_Signal",
            "Detection_Method",
            "Time_to_Detection",
            "Blast_Radius",
            "Severity",
            "Acceptable",
            "Immediate_Action",
            "Degraded_Mode",
            "Escalation",
            "Hard_Stop",
            "Auto_Recovery",
            "Manual_Recovery",
            "Data_Repair",
            "Logging",
            "Retention"
        ]
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for failure in failures:
            writer.writerow({
                "Failure_ID": failure.failure_case_id,
                "Assumption_ID": failure.originating_assumption_id,
                "Description": failure.failure_description,
                "Class": failure.failure_class,
                "Trigger_Signal": failure.trigger_signal,
                "Detection_Method": failure.detection_method,
                "Time_to_Detection": failure.time_to_detection,
                "Blast_Radius": ", ".join(failure.blast_radius),
                "Severity": failure.severity,
                "Acceptable": failure.is_acceptable,
                "Immediate_Action": failure.immediate_action,
                "Degraded_Mode": failure.degraded_mode_behavior,
                "Escalation": failure.escalation_condition,
                "Hard_Stop": failure.hard_stop_condition or "N/A",
                "Auto_Recovery": failure.automatic_recovery,
                "Manual_Recovery": failure.manual_recovery,
                "Data_Repair": "Yes" if failure.data_repair_required else "No",
                "Logging": failure.logging_requirement,
                "Retention": failure.retention_importance
            })
        
        return output.getvalue()
    
    @staticmethod
    def save_csv(failures: List[FailureTaxonomy], path: Path) -> None:
        """Save to CSV file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="") as f:
            f.write(FailureExporter.to_csv(failures))
    
    @staticmethod
    def export_ledger(
        ledger: FailureLedger,
        output_dir: Path,
        basename: str = "failure_taxonomy"
    ) -> dict:
        """Export entire failure ledger in all formats."""
        output_dir.mkdir(parents=True, exist_ok=True)
        failures = ledger.get_all()
        
        paths = {
            "json": output_dir / f"{basename}.json",
            "yaml": output_dir / f"{basename}.yaml",
            "csv": output_dir / f"{basename}.csv"
        }
        
        FailureExporter.save_json(failures, paths["json"])
        FailureExporter.save_yaml(failures, paths["yaml"])
        FailureExporter.save_csv(failures, paths["csv"])
        
        return {k: str(v) for k, v in paths.items()}


class IncidentResponseGenerator:
    """Generate incident response runbooks from failure taxonomy."""
    
    @staticmethod
    def generate_runbook(ledger: FailureLedger) -> str:
        """Generate full incident response runbook."""
        summary = ledger.summary()
        
        lines = [
            "# Incident Response Runbook",
            f"*Generated from {summary['total_failures']} classified failures*\n",
            "## Overview\n",
            f"- **Total Failures:** {summary['total_failures']}",
            f"- **Unacceptable:** {summary['unacceptable_count']}",
            f"- **Critical/Existential:** {summary['critical_count']}",
            f"- **Silent (No Detection):** {summary['silent_count']}",
            f"- **Hard Stop Required:** {summary['hard_stop_count']}\n",
            "## Severity Distribution\n",
        ]
        
        for severity, count in summary['severity_distribution'].items():
            if count > 0:
                lines.append(f"- {severity}: {count}")
        
        lines.append("\n---\n")
        
        # Critical failures first
        critical = ledger.get_critical()
        if critical:
            lines.append("## 🚨 Critical & Existential Failures\n")
            for failure in critical:
                lines.append(failure.to_incident_response())
                lines.append("\n---\n")
        
        # Unacceptable failures
        unacceptable = ledger.get_unacceptable()
        if unacceptable:
            lines.append("## 🚫 Unacceptable Failures (Must Prevent)\n")
            for failure in unacceptable:
                lines.append(failure.to_incident_response())
                lines.append("\n---\n")
        
        # Silent failures (detection issues)
        silent = ledger.get_silent()
        if silent:
            lines.append("## 🔇 Silent Failures (Detection Gaps)\n")
            for failure in silent:
                lines.append(failure.to_incident_response())
                lines.append("\n---\n")
        
        return "\n".join(lines)
    
    @staticmethod
    def save_runbook(ledger: FailureLedger, path: Path) -> None:
        """Save incident response runbook."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(IncidentResponseGenerator.generate_runbook(ledger))


class TelemetrySpecGenerator:
    """Generate telemetry and monitoring specifications."""
    
    @staticmethod
    def generate_telemetry_spec(ledger: FailureLedger) -> str:
        """Generate telemetry requirements from failures."""
        lines = [
            "# Telemetry & Monitoring Specification",
            f"*Derived from failure taxonomy*\n",
            "## Detection Requirements\n",
        ]
        
        # Group by detection time
        immediate = [f for f in ledger.get_all() if f.time_to_detection == "Immediate"]
        delayed = [f for f in ledger.get_all() if f.time_to_detection == "Delayed"]
        silent = ledger.get_silent()
        
        lines.append(f"### Immediate Detection Required ({len(immediate)} failures)\n")
        for failure in immediate:
            lines.extend([
                f"**{failure.failure_case_id}:** {failure.failure_description}",
                f"- **Signal:** {failure.trigger_signal}",
                f"- **Method:** {failure.detection_method}",
                f"- **Severity:** {failure.severity}\n"
            ])
        
        lines.append(f"### Delayed Detection Acceptable ({len(delayed)} failures)\n")
        for failure in delayed[:5]:  # Show first 5
            lines.extend([
                f"**{failure.failure_case_id}:** {failure.failure_description}",
                f"- **Detection:** {failure.detection_method}\n"
            ])
        
        if silent:
            lines.append(f"### ⚠️ Silent Failures - Need Detection ({len(silent)} failures)\n")
            for failure in silent:
                lines.extend([
                    f"**{failure.failure_case_id}:** {failure.failure_description}",
                    f"- **Current:** No detection method",
                    f"- **Risk:** {failure.severity} severity, undetectable\n"
                ])
        
        # Logging requirements
        lines.append("## Logging Requirements\n")
        for failure in ledger.get_all():
            if failure.logging_requirement:
                lines.extend([
                    f"**{failure.failure_case_id}:**",
                    f"- Log: {failure.logging_requirement}",
                    f"- Retention: {failure.retention_importance}\n"
                ])
        
        return "\n".join(lines)
    
    @staticmethod
    def save_telemetry_spec(ledger: FailureLedger, path: Path) -> None:
        """Save telemetry specification."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(TelemetrySpecGenerator.generate_telemetry_spec(ledger))


class ComplianceDocGenerator:
    """Generate compliance and diligence documentation."""
    
    @staticmethod
    def generate_risk_report(ledger: FailureLedger) -> str:
        """Generate risk assessment report for stakeholders."""
        risk = ledger.risk_assessment()
        summary = ledger.summary()
        
        lines = [
            "# Risk Assessment Report",
            f"*Based on {summary['total_failures']} classified failure modes*\n",
            "## Executive Summary\n",
            f"- **Total Failure Modes:** {risk['total_failures']}",
            f"- **Unacceptable Failures:** {risk['unacceptable_failures']}",
            f"- **Silent Failures:** {risk['silent_failures']}",
            f"- **External Impact:** {risk['external_impact_failures']}",
            f"- **Existential Threats:** {risk['risk_summary']['existential_threats']}\n",
            "## High-Risk Zones\n",
        ]
        
        for zone in risk['high_risk_zones'][:10]:
            lines.extend([
                f"### {zone['failure_id']} (Risk Score: {zone['risk_score']})",
                f"{zone['description']}\n",
                "**Risk Factors:**",
            ])
            for factor in zone['why_risky']:
                if factor:
                    lines.append(f"- {factor}")
            lines.append("")
        
        # Mitigation status
        lines.append("## Mitigation Status\n")
        lines.append(f"- Unmitigated Risks: {risk['risk_summary']['unmitigated_risks']}")
        lines.append(f"- Blind Spots (No Detection): {risk['risk_summary']['blind_spots']}\n")
        
        return "\n".join(lines)
    
    @staticmethod
    def save_risk_report(ledger: FailureLedger, path: Path) -> None:
        """Save risk assessment report."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(ComplianceDocGenerator.generate_risk_report(ledger))
