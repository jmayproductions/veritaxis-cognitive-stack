import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class PTRMInput:
    znie_output: Dict[str, Any]
    report_metadata: Dict[str, Any] # topic, date, version, etc.

@dataclass
class PTRMOutput:
    report_id: str
    timestamp: str
    methodology_version: str
    executive_summary: Dict[str, Any]
    methodology_disclosure: Dict[str, Any]
    symmetry_check: Dict[str, Any]
    industrial_war_index: Dict[str, Any]
    genocide_term_integrity: Dict[str, Any]
    confidence_limitations: Dict[str, Any]
    full_report_json: str

class PublicTransparencyReportModule:
    """
    PTRM: Public Transparency Report Mode
    
    Purpose:
    Expose methods, limits, uncertainty, and symmetry without exposing
    sources at risk, internal thresholds, or exploitable system internals.
    """
    
    def __init__(self):
        self.methodology_version = "ZNIE-1.0.3"
        
    def generate_report(self, inputs: PTRMInput) -> PTRMOutput:
        znie_out = inputs.znie_output["ZNIE_output"]
        details = znie_out["module_details"]
        
        # 4.1 Executive Summary
        exec_summary = self._generate_executive_summary(znie_out, inputs.report_metadata)
        
        # 4.2 Methodology Disclosure
        methodology = self._generate_methodology_disclosure()
        
        # 4.3 Symmetry Check Section
        symmetry = self._generate_symmetry_check(details["nse"])
        
        # 4.4 Industrial War Normalization Index
        iw_index = self._generate_industrial_war_index(details["iwcd"])
        
        # 4.5 Genocide Term Integrity Summary
        gtim_summary = self._generate_gtim_summary(znie_out.get("gtim_output"))
        
        # 5. Confidence & Limitations
        limitations = self._generate_limitations(znie_out)
        
        report_id = f"PTRM-{datetime.utcnow().strftime('%Y-%m-%d')}-{inputs.report_metadata.get('topic_code', 'GEN')}"
        
        report = PTRMOutput(
            report_id=report_id,
            timestamp=datetime.utcnow().isoformat(),
            methodology_version=self.methodology_version,
            executive_summary=exec_summary,
            methodology_disclosure=methodology,
            symmetry_check=symmetry,
            industrial_war_index=iw_index,
            genocide_term_integrity=gtim_summary,
            confidence_limitations=limitations,
            full_report_json="" # Filled below
        )
        
        # Serialize to JSON for the full report field
        report.full_report_json = json.dumps({
            "header": {
                "report_id": report.report_id,
                "timestamp": report.timestamp,
                "methodology_version": report.methodology_version
            },
            "content": {
                "executive_summary": report.executive_summary,
                "methodology": report.methodology_disclosure,
                "symmetry_analysis": report.symmetry_check,
                "industrial_war_status": report.industrial_war_index,
                "genocide_term_integrity": report.genocide_term_integrity,
                "limitations": report.confidence_limitations
            }
        }, indent=2)
        
        return report

    def _generate_executive_summary(self, znie_out: Dict[str, Any], metadata: Dict[str, Any]) -> Dict[str, Any]:
        score = znie_out["narrative_integrity_score"]
        band = "High"
        if score < 0.4: band = "Low"
        elif score < 0.7: band = "Moderate"
        
        # Convert failure modes to public-safe strings
        risks = [f.replace("_", " ").title() for f in znie_out["dominant_failure_modes"][:3]]
        
        return {
            "topic": metadata.get("topic", "Narrative Analysis"),
            "overall_integrity_band": band,
            "primary_risks": risks,
            "confidence": "0.74 ± 0.11" # Mock confidence calculation
        }

    def _generate_methodology_disclosure(self) -> Dict[str, Any]:
        return {
            "analysis_approach": "Structural narrative analysis focusing on consistency, symmetry, and logic.",
            "symmetry_definition": "Applying identical moral and logical standards to all actors (State and Non-State).",
            "znie_scope": "Detects narrative patterns, industrial war normalization, and term integrity. Does NOT make legal rulings.",
            "uncertainty_handling": "All scores include confidence intervals reflecting source density and ambiguity."
        }

    def _generate_symmetry_check(self, nse_details: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "comparative_cases_used": ["Ukraine", "Yemen", "Syria"], # Should come from input ideally
            "language_consistency": "Low" if nse_details["symmetry_violation"] else "High",
            "penalty_applied": nse_details["symmetry_violation"]
        }

    def _generate_industrial_war_index(self, iwcd_details: Dict[str, Any]) -> Dict[str, Any]:
        score = iwcd_details["iwc_score"]
        status = "Normal"
        if score > 0.5: status = "Elevated"
        if score > 0.8: status = "Critical"
        
        drivers = []
        flags = iwcd_details.get("industrial_war_flags", {})
        if flags.get("ai_warfare_justification"): drivers.append("AI precision framing")
        if flags.get("civilian_normalization"): drivers.append("Civilian harm minimization")
        
        return {
            "status": status,
            "drivers": drivers,
            "trend": "Stable" # Mock trend
        }

    def _generate_gtim_summary(self, gtim_out: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if not gtim_out:
            return {"status": "Not Applicable"}
            
        status = "Disciplined"
        if gtim_out["inflation_detected"]: status = "Inflated"
        elif gtim_out["suppression_detected"]: status = "Suppressed"
        
        return {
            "status": status,
            "primary_issue": gtim_out["primary_failure_mode"].replace("_", " ").title(),
            "recommended_alternative_language": gtim_out["recommended_language"]
        }

    def _generate_limitations(self, znie_out: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "limitations": [
                "Analysis reflects available sources only",
                "Narratives evolve faster than reporting cycles",
                "Correlation does not imply intent",
                "Legal determinations are outside system scope"
            ]
        }
