"""
Serialization - Audit & UX Safe
================================

Feeds dashboards, logs, explanations, and legal audits.
"""

import json
from typing import Dict, Any, Optional, Union
from datetime import datetime

from .envelope import ConfidenceEnvelope


class ConfidenceSerializer:
    """Serializes confidence envelopes for various outputs."""
    
    @staticmethod
    def to_dict(envelope: ConfidenceEnvelope) -> Dict[str, Any]:
        """Full serialization to dictionary."""
        return envelope.to_dict()
    
    @staticmethod
    def to_json(envelope: ConfidenceEnvelope, indent: int = 2) -> str:
        """Serialize to JSON string."""
        return json.dumps(envelope.to_dict(), indent=indent, default=str)
    
    @staticmethod
    def to_compact_json(envelope: ConfidenceEnvelope) -> str:
        """Compact JSON (no indentation)."""
        return json.dumps(envelope.to_dict(), separators=(',', ':'), default=str)
    
    @staticmethod
    def to_log_format(envelope: ConfidenceEnvelope) -> str:
        """Format for logging."""
        return (
            f"[CONF:{envelope.overall:.2f}] "
            f"ep={envelope.epistemic_uncertainty:.2f} "
            f"dq={envelope.data_quality:.2f} "
            f"ma={envelope.model_agreement:.2f} "
            f"tr={envelope.temporal_relevance:.2f} "
            f"ar={envelope.adversarial_risk:.2f} "
            f"rc={envelope.reasoning_consistency:.2f}"
            f"{' [ABSTAIN]' if envelope.abstention_recommended else ''}"
            f"{' [OVERRIDE]' if envelope.human_override else ''}"
        )
    
    @staticmethod
    def to_human_readable(envelope: ConfidenceEnvelope) -> str:
        """Human-readable explanation."""
        level = envelope.level.value.replace("_", " ").title()
        
        lines = [
            f"Confidence Level: {level} ({envelope.overall:.0%})",
            "",
            "Component Breakdown:",
            f"  • Epistemic Certainty: {envelope.epistemic_uncertainty:.0%}",
            f"  • Data Quality: {envelope.data_quality:.0%}",
            f"  • Model Agreement: {envelope.model_agreement:.0%}",
            f"  • Temporal Relevance: {envelope.temporal_relevance:.0%}",
            f"  • Adversarial Risk: {envelope.adversarial_risk:.0%}",
            f"  • Reasoning Consistency: {envelope.reasoning_consistency:.0%}",
        ]
        
        if envelope.abstention_recommended:
            lines.append("")
            lines.append("⚠️ ABSTENTION RECOMMENDED")
            if "abstention_reason" in envelope.notes:
                lines.append(f"   Reason: {envelope.notes['abstention_reason']}")
        
        if envelope.human_override:
            lines.append("")
            lines.append("👤 HUMAN OVERRIDE APPLIED")
        
        if envelope.notes:
            filtered_notes = {k: v for k, v in envelope.notes.items() 
                           if k not in ("abstention_reason",)}
            if filtered_notes:
                lines.append("")
                lines.append("Notes:")
                for k, v in filtered_notes.items():
                    lines.append(f"  • {k}: {v}")
        
        return "\n".join(lines)
    
    @staticmethod
    def to_audit_record(
        envelope: ConfidenceEnvelope,
        request_id: str = "",
        node_id: str = "",
        timestamp: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Create audit record for legal/compliance."""
        return {
            "audit_version": "1.0",
            "timestamp": (timestamp or datetime.utcnow()).isoformat(),
            "request_id": request_id,
            "node_id": node_id,
            "envelope": envelope.to_dict(),
            "summary": {
                "overall_confidence": envelope.overall,
                "level": envelope.level.value,
                "abstention_recommended": envelope.abstention_recommended,
                "human_override": envelope.human_override,
            },
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> ConfidenceEnvelope:
        """Deserialize from dictionary."""
        return ConfidenceEnvelope.from_dict(data)
    
    @staticmethod
    def from_json(json_str: str) -> ConfidenceEnvelope:
        """Deserialize from JSON string."""
        data = json.loads(json_str)
        return ConfidenceEnvelope.from_dict(data)


# Convenience functions
def serialize_envelope(envelope: ConfidenceEnvelope, format: str = "dict") -> Union[Dict, str]:
    """Serialize envelope to specified format."""
    s = ConfidenceSerializer()
    if format == "dict":
        return s.to_dict(envelope)
    elif format == "json":
        return s.to_json(envelope)
    elif format == "compact":
        return s.to_compact_json(envelope)
    elif format == "log":
        return s.to_log_format(envelope)
    elif format == "human":
        return s.to_human_readable(envelope)
    else:
        return s.to_dict(envelope)


def deserialize_envelope(data: Union[Dict, str]) -> ConfidenceEnvelope:
    """Deserialize envelope from dict or JSON."""
    s = ConfidenceSerializer()
    if isinstance(data, str):
        return s.from_json(data)
    return s.from_dict(data)
