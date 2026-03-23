"""
Prompt Calibrator - Adaptive prompt optimization based on inspector feedback.

This module calibrates prompts based on inspector behavior patterns to improve
model alignment with individual inspector preferences and terminology.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any
from collections import Counter
import json


class PromptStyle(Enum):
    """Prompt style variations."""
    CONCISE = "concise"  # Minimal, direct
    STANDARD = "standard"  # Balanced
    DETAILED = "detailed"  # Comprehensive with examples
    TECHNICAL = "technical"  # Domain-specific terminology
    CONVERSATIONAL = "conversational"  # Natural language


@dataclass
class PromptTemplate:
    """Prompt template with variants."""
    template_id: str
    task_type: str
    base_template: str
    
    # Style variants
    concise_variant: Optional[str] = None
    detailed_variant: Optional[str] = None
    technical_variant: Optional[str] = None
    
    # Placeholders
    placeholders: List[str] = field(default_factory=list)
    
    # Performance tracking
    usage_count: int = 0
    success_rate: float = 0.0
    avg_confidence: float = 0.0


@dataclass
class PromptCalibrationResult:
    """Result of prompt calibration."""
    timestamp: datetime
    inspector_id: str
    task_type: str
    
    # Original prompt
    original_prompt: str
    original_style: PromptStyle
    
    # Calibrated prompt
    calibrated_prompt: str
    calibrated_style: PromptStyle
    
    # Calibration reasons
    adjustments_made: List[str]
    terminology_replacements: Dict[str, str]
    
    # Performance prediction
    expected_improvement: float = 0.0


class PromptCalibrator:
    """
    Calibrates prompts based on inspector feedback patterns.
    
    Implements aidev.md requirements:
    - Prompt calibration using inspector habits
    - Adapts how AI is asked based on inspector vocabulary
    - Personalized prompt shaping per inspector
    - Live calibration with 15-60 min update frequency
    """
    
    def __init__(self):
        self.templates: Dict[str, PromptTemplate] = {}
        self.calibration_history: List[PromptCalibrationResult] = []
        self.update_frequency_minutes: int = 30  # Default from aidev.md
        self.last_calibration: Dict[str, datetime] = {}
    
    def register_template(
        self,
        template_id: str,
        task_type: str,
        base_template: str,
        placeholders: Optional[List[str]] = None,
        concise_variant: Optional[str] = None,
        detailed_variant: Optional[str] = None,
        technical_variant: Optional[str] = None
    ) -> PromptTemplate:
        """
        Register a prompt template with variants.
        
        Args:
            template_id: Unique template identifier
            task_type: Type of task (defect_detection, severity_classification, etc.)
            base_template: Standard prompt template
            placeholders: List of placeholder names
            concise_variant: Concise version
            detailed_variant: Detailed version with examples
            technical_variant: Technical version with domain terms
        
        Returns:
            PromptTemplate
        """
        template = PromptTemplate(
            template_id=template_id,
            task_type=task_type,
            base_template=base_template,
            concise_variant=concise_variant,
            detailed_variant=detailed_variant,
            technical_variant=technical_variant,
            placeholders=placeholders or []
        )
        
        self.templates[template_id] = template
        return template
    
    def should_recalibrate(self, inspector_id: str) -> bool:
        """Check if prompt should be recalibrated for inspector."""
        if inspector_id not in self.last_calibration:
            return True
        
        last_cal = self.last_calibration[inspector_id]
        time_since = datetime.now() - last_cal
        
        return time_since.total_seconds() >= (self.update_frequency_minutes * 60)
    
    def calibrate_prompt(
        self,
        template_id: str,
        inspector_id: str,
        inspector_profile: Dict[str, Any],
        recent_feedback: Optional[List[Dict[str, Any]]] = None
    ) -> PromptCalibrationResult:
        """
        Calibrate prompt for specific inspector.
        
        Args:
            template_id: Template to calibrate
            inspector_id: Inspector identifier
            inspector_profile: Inspector profile data
            recent_feedback: Recent feedback records for analysis
        
        Returns:
            PromptCalibrationResult with calibrated prompt
        """
        if template_id not in self.templates:
            raise ValueError(f"Template {template_id} not found")
        
        template = self.templates[template_id]
        
        # Determine optimal style
        prompt_style = self._determine_style(inspector_profile)
        
        # Select base prompt variant
        original_prompt = template.base_template
        if prompt_style == PromptStyle.CONCISE and template.concise_variant:
            calibrated_prompt = template.concise_variant
        elif prompt_style == PromptStyle.DETAILED and template.detailed_variant:
            calibrated_prompt = template.detailed_variant
        elif prompt_style == PromptStyle.TECHNICAL and template.technical_variant:
            calibrated_prompt = template.technical_variant
        else:
            calibrated_prompt = template.base_template
        
        # Apply terminology replacements
        terminology_replacements = {}
        if "preferred_terminology" in inspector_profile:
            for standard_term, preferred_term in inspector_profile["preferred_terminology"].items():
                if standard_term in calibrated_prompt:
                    calibrated_prompt = calibrated_prompt.replace(standard_term, preferred_term)
                    terminology_replacements[standard_term] = preferred_term
        
        # Track adjustments
        adjustments = []
        if prompt_style != PromptStyle.STANDARD:
            adjustments.append(f"Style changed to {prompt_style.value}")
        if terminology_replacements:
            adjustments.append(f"Replaced {len(terminology_replacements)} terms")
        
        # Add inspector-specific context if available
        if "common_phrases" in inspector_profile:
            # Could inject common phrases as examples
            pass
        
        # Calculate expected improvement
        expected_improvement = len(adjustments) * 0.05  # 5% per adjustment
        
        result = PromptCalibrationResult(
            timestamp=datetime.now(),
            inspector_id=inspector_id,
            task_type=template.task_type,
            original_prompt=original_prompt,
            original_style=PromptStyle.STANDARD,
            calibrated_prompt=calibrated_prompt,
            calibrated_style=prompt_style,
            adjustments_made=adjustments,
            terminology_replacements=terminology_replacements,
            expected_improvement=expected_improvement
        )
        
        self.calibration_history.append(result)
        self.last_calibration[inspector_id] = datetime.now()
        
        return result
    
    def _determine_style(self, inspector_profile: Dict[str, Any]) -> PromptStyle:
        """Determine optimal prompt style for inspector."""
        # Extract metrics from profile
        rejection_rate = inspector_profile.get("rejection_rate", 0) / 100
        silent_approval_rate = inspector_profile.get("silent_approval_rate", 0) / 100
        total_inspections = inspector_profile.get("total_inspections", 0)
        
        # Decision logic
        if silent_approval_rate > 0.7 and total_inspections > 20:
            # High trust, minimal detail needed
            return PromptStyle.CONCISE
        elif rejection_rate > 0.4:
            # High rejection rate, needs more detail
            return PromptStyle.DETAILED
        elif len(inspector_profile.get("common_phrases", [])) > 10:
            # Uses technical terminology
            return PromptStyle.TECHNICAL
        else:
            return PromptStyle.STANDARD
    
    def get_calibrated_prompt(
        self,
        template_id: str,
        inspector_id: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Get calibrated prompt for inspector with context substitution.
        
        Args:
            template_id: Template identifier
            inspector_id: Inspector identifier
            context: Context values for placeholder substitution
        
        Returns:
            Calibrated prompt string
        """
        # Find most recent calibration
        recent_calibrations = [
            c for c in self.calibration_history
            if c.inspector_id == inspector_id and c.task_type == self.templates[template_id].task_type
        ]
        
        if recent_calibrations:
            # Use most recent calibration
            calibrated = recent_calibrations[-1].calibrated_prompt
        else:
            # Use base template
            calibrated = self.templates[template_id].base_template
        
        # Substitute context values
        if context:
            for key, value in context.items():
                placeholder = "{" + key + "}"
                calibrated = calibrated.replace(placeholder, str(value))
        
        return calibrated
    
    def analyze_calibration_effectiveness(
        self,
        time_window_hours: int = 24
    ) -> Dict[str, Any]:
        """
        Analyze effectiveness of prompt calibration.
        
        Args:
            time_window_hours: Time window for analysis
        
        Returns:
            Effectiveness metrics
        """
        cutoff = datetime.now() - timedelta(hours=time_window_hours)
        recent = [c for c in self.calibration_history if c.timestamp >= cutoff]
        
        if not recent:
            return {"calibrations": 0}
        
        # Calculate statistics
        style_distribution = Counter(c.calibrated_style.value for c in recent)
        avg_adjustments = sum(len(c.adjustments_made) for c in recent) / len(recent)
        total_replacements = sum(len(c.terminology_replacements) for c in recent)
        
        # Group by inspector
        inspector_calibrations = {}
        for cal in recent:
            if cal.inspector_id not in inspector_calibrations:
                inspector_calibrations[cal.inspector_id] = []
            inspector_calibrations[cal.inspector_id].append(cal)
        
        return {
            "total_calibrations": len(recent),
            "unique_inspectors": len(inspector_calibrations),
            "style_distribution": dict(style_distribution),
            "avg_adjustments_per_calibration": round(avg_adjustments, 2),
            "total_terminology_replacements": total_replacements,
            "avg_expected_improvement": round(
                sum(c.expected_improvement for c in recent) / len(recent) * 100, 1
            ),
            "calibrations_per_inspector": {
                iid: len(cals) for iid, cals in inspector_calibrations.items()
            }
        }
    
    def export_calibration_config(self, inspector_id: str) -> Dict[str, Any]:
        """
        Export calibration configuration for inspector.
        
        Useful for offline deployment or model fine-tuning.
        
        Args:
            inspector_id: Inspector identifier
        
        Returns:
            Calibration configuration
        """
        inspector_calibrations = [
            c for c in self.calibration_history
            if c.inspector_id == inspector_id
        ]
        
        if not inspector_calibrations:
            return {"inspector_id": inspector_id, "calibrations": 0}
        
        # Get most recent calibration per task type
        latest_by_task = {}
        for cal in inspector_calibrations:
            if cal.task_type not in latest_by_task or cal.timestamp > latest_by_task[cal.task_type].timestamp:
                latest_by_task[cal.task_type] = cal
        
        return {
            "inspector_id": inspector_id,
            "total_calibrations": len(inspector_calibrations),
            "task_calibrations": {
                task: {
                    "style": cal.calibrated_style.value,
                    "terminology_replacements": cal.terminology_replacements,
                    "last_calibrated": cal.timestamp.isoformat()
                }
                for task, cal in latest_by_task.items()
            },
            "update_frequency_minutes": self.update_frequency_minutes
        }


class PromptPerformanceTracker:
    """
    Tracks prompt performance over time.
    
    Links prompt calibrations to actual model performance to measure effectiveness.
    """
    
    def __init__(self):
        self.performance_records: List[Dict[str, Any]] = []
    
    def record_performance(
        self,
        inspector_id: str,
        task_type: str,
        prompt_used: str,
        prediction_confidence: float,
        inspector_action: str,
        prediction_correct: bool
    ) -> None:
        """
        Record performance of a prompt.
        
        Args:
            inspector_id: Inspector identifier
            task_type: Task type
            prompt_used: Actual prompt used
            prediction_confidence: Model's confidence
            inspector_action: Inspector's action (approve/reject/etc)
            prediction_correct: Whether prediction was correct
        """
        record = {
            "timestamp": datetime.now(),
            "inspector_id": inspector_id,
            "task_type": task_type,
            "prompt_hash": hash(prompt_used),
            "prediction_confidence": prediction_confidence,
            "inspector_action": inspector_action,
            "prediction_correct": prediction_correct
        }
        
        self.performance_records.append(record)
    
    def get_prompt_effectiveness(
        self,
        task_type: str,
        time_window_hours: int = 24
    ) -> Dict[str, Any]:
        """
        Calculate prompt effectiveness metrics.
        
        Args:
            task_type: Task type to analyze
            time_window_hours: Time window
        
        Returns:
            Effectiveness metrics
        """
        cutoff = datetime.now() - timedelta(hours=time_window_hours)
        relevant = [
            r for r in self.performance_records
            if r["task_type"] == task_type and r["timestamp"] >= cutoff
        ]
        
        if not relevant:
            return {"predictions": 0}
        
        correct_count = sum(1 for r in relevant if r["prediction_correct"])
        approval_count = sum(1 for r in relevant if r["inspector_action"] in ["approve", "silent_approval"])
        
        return {
            "total_predictions": len(relevant),
            "correct_predictions": correct_count,
            "accuracy": round(correct_count / len(relevant) * 100, 1),
            "approval_rate": round(approval_count / len(relevant) * 100, 1),
            "avg_confidence": round(sum(r["prediction_confidence"] for r in relevant) / len(relevant), 3),
            "time_window_hours": time_window_hours
        }
