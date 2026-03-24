"""
Feedback Harmonization - HITL Module Extension.

This module extends HITL with advanced feedback harmonization including:
- Rejection logger with LLM-assisted categorization
- Prompt calibrator based on inspector patterns
- Inspector profile modeling and adaptation
- Silent confidence tracking (approvals with no edits)
- Feedback weight harmonization
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
from collections import defaultdict, Counter
import json


class RejectionCategory(Enum):
    """Categories for rejection reasons."""
    INCORRECT_TYPE = "incorrect_type"  # Wrong class prediction
    FALSE_POSITIVE = "false_positive"  # Not actually a defect
    SEVERITY_WRONG = "severity_wrong"  # Right type, wrong severity
    LOCATION_WRONG = "location_wrong"  # Wrong bounding box/coordinates
    RESOLUTION_ERROR = "resolution_error"  # Image quality issue
    CONTEXT_MISSING = "context_missing"  # Needs more environmental context
    ANNOTATION_ERROR = "annotation_error"  # Manual annotation mistake
    OTHER = "other"


class InspectorActionType(Enum):
    """Types of inspector actions."""
    APPROVE = "approve"  # Accept as-is
    APPROVE_WITH_EDIT = "approve_with_edit"  # Accept after modification
    REJECT = "reject"  # Reject prediction
    OVERRIDE = "override"  # Completely replace prediction
    ANNOTATE = "annotate"  # Add manual annotation
    SKIP = "skip"  # Skip this item


@dataclass
class RejectionRecord:
    """Record of a rejection with categorization."""
    record_id: str
    timestamp: datetime
    prediction_id: str
    inspector_id: str
    
    # Original prediction
    predicted_class: str
    predicted_confidence: float
    predicted_bbox: Optional[Dict[str, float]] = None
    
    # Rejection details
    rejection_reason_raw: str = ""  # Freeform text
    rejection_category: RejectionCategory = RejectionCategory.OTHER
    rejection_category_confidence: float = 0.0
    
    # Correction (if provided)
    corrected_class: Optional[str] = None
    corrected_bbox: Optional[Dict[str, float]] = None
    corrected_severity: Optional[str] = None
    
    # Context
    site_id: Optional[str] = None
    environmental_context: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    llm_categorized: bool = False
    review_flagged: bool = False


@dataclass
class SilentConfidenceRecord:
    """Record of silent approval (no edits)."""
    record_id: str
    timestamp: datetime
    prediction_id: str
    inspector_id: str
    
    predicted_class: str
    predicted_confidence: float
    
    # Timing analysis
    view_duration_ms: int  # How long inspector looked
    immediate_approval: bool  # < 1 second
    
    # Context
    site_id: Optional[str] = None
    task_context: str = ""


@dataclass
class InspectorProfile:
    """Profile of inspector behavior patterns."""
    inspector_id: str
    created_at: datetime
    last_updated: datetime
    
    # Statistics
    total_inspections: int = 0
    total_approvals: int = 0
    total_rejections: int = 0
    total_silent_approvals: int = 0
    
    # Override patterns
    common_override_classes: Dict[str, int] = field(default_factory=dict)
    common_rejection_categories: Dict[str, int] = field(default_factory=dict)
    
    # Vocabulary preferences
    preferred_terminology: Dict[str, str] = field(default_factory=dict)
    common_phrases: List[str] = field(default_factory=list)
    
    # Prompt adaptation
    prompt_style: str = "standard"  # standard, detailed, concise
    confidence_threshold: float = 0.65
    requires_dual_confirmation: bool = False
    
    # Performance
    agreement_rate: float = 0.0  # AI-inspector agreement
    avg_response_latency_ms: float = 0.0
    
    # Weights for feedback harmonization
    rejection_weight: float = 2.5  # Default from aidev.md
    approval_weight: float = 1.0
    silent_approval_weight: float = 1.2


class RejectionLogger:
    """
    Logs and categorizes rejections with LLM assistance.
    
    Implements aidev.md requirements:
    - Freeform rejection reasons
    - LLM-assisted categorization
    - Rejection reasons database
    - Override tracking
    """
    
    def __init__(self, llm_categorizer: Optional[Any] = None):
        self.llm_categorizer = llm_categorizer
        self.rejection_history: List[RejectionRecord] = []
        self.category_patterns: Dict[RejectionCategory, List[str]] = self._init_patterns()
    
    def _init_patterns(self) -> Dict[RejectionCategory, List[str]]:
        """Initialize keyword patterns for rule-based categorization."""
        return {
            RejectionCategory.INCORRECT_TYPE: [
                "wrong type", "incorrect class", "not a", "should be",
                "actually", "misclassified"
            ],
            RejectionCategory.FALSE_POSITIVE: [
                "not a defect", "no defect", "false alarm", "looks fine",
                "nothing wrong", "normal", "not damaged"
            ],
            RejectionCategory.SEVERITY_WRONG: [
                "too high", "too low", "severity", "not critical",
                "overestimated", "underestimated", "wrong level"
            ],
            RejectionCategory.LOCATION_WRONG: [
                "wrong location", "wrong spot", "bbox", "bounding box",
                "coordinates", "position", "placement"
            ],
            RejectionCategory.RESOLUTION_ERROR: [
                "too small", "can't see", "blurry", "low quality",
                "resolution", "pixelated", "unclear"
            ],
            RejectionCategory.CONTEXT_MISSING: [
                "need more info", "context", "angle", "lighting",
                "can't tell", "unclear context"
            ]
        }
    
    def categorize_rejection(
        self,
        rejection_reason: str,
        use_llm: bool = True
    ) -> Tuple[RejectionCategory, float]:
        """
        Categorize rejection reason using rules and optionally LLM.
        
        Args:
            rejection_reason: Freeform text from inspector
            use_llm: Whether to use LLM for categorization
        
        Returns:
            (category, confidence)
        """
        reason_lower = rejection_reason.lower()
        
        # Rule-based categorization
        category_scores = Counter()
        for category, patterns in self.category_patterns.items():
            score = sum(1 for pattern in patterns if pattern in reason_lower)
            if score > 0:
                category_scores[category] = score
        
        if category_scores:
            best_category = category_scores.most_common(1)[0][0]
            # Confidence based on pattern matches
            confidence = min(0.9, category_scores[best_category] / 3.0)
            
            # Use LLM for low confidence or if requested
            if use_llm and self.llm_categorizer and confidence < 0.7:
                return self._llm_categorize(rejection_reason)
            
            return best_category, confidence
        
        # Fall back to LLM if available
        if use_llm and self.llm_categorizer:
            return self._llm_categorize(rejection_reason)
        
        return RejectionCategory.OTHER, 0.5
    
    def _llm_categorize(self, rejection_reason: str) -> Tuple[RejectionCategory, float]:
        """Use LLM to categorize rejection reason."""
        # Placeholder for LLM categorization
        # In production, this would call an LLM with a prompt like:
        # "Categorize this QAQC rejection: {rejection_reason}"
        # Options: incorrect_type, false_positive, severity_wrong, ...
        
        # For now, return OTHER with medium confidence
        return RejectionCategory.OTHER, 0.6
    
    def log_rejection(
        self,
        prediction_id: str,
        inspector_id: str,
        predicted_class: str,
        predicted_confidence: float,
        rejection_reason: str,
        corrected_class: Optional[str] = None,
        predicted_bbox: Optional[Dict[str, float]] = None,
        corrected_bbox: Optional[Dict[str, float]] = None,
        corrected_severity: Optional[str] = None,
        environmental_context: Optional[Dict[str, Any]] = None,
        site_id: Optional[str] = None
    ) -> RejectionRecord:
        """
        Log a rejection with automatic categorization.
        
        Args:
            prediction_id: ID of the rejected prediction
            inspector_id: ID of the inspector
            predicted_class: What AI predicted
            predicted_confidence: AI's confidence
            rejection_reason: Freeform text explanation
            corrected_class: What it should be (if provided)
            predicted_bbox: AI's bounding box
            corrected_bbox: Corrected bounding box
            corrected_severity: Corrected severity level
            environmental_context: Environmental metadata
            site_id: Site identifier
        
        Returns:
            RejectionRecord with categorization
        """
        # Categorize rejection
        category, confidence = self.categorize_rejection(rejection_reason)
        
        # Create record
        record = RejectionRecord(
            record_id=f"REJ_{datetime.now().strftime('%Y%m%d_%H%M%S%f')}",
            timestamp=datetime.now(),
            prediction_id=prediction_id,
            inspector_id=inspector_id,
            predicted_class=predicted_class,
            predicted_confidence=predicted_confidence,
            predicted_bbox=predicted_bbox,
            rejection_reason_raw=rejection_reason,
            rejection_category=category,
            rejection_category_confidence=confidence,
            corrected_class=corrected_class,
            corrected_bbox=corrected_bbox,
            corrected_severity=corrected_severity,
            site_id=site_id,
            environmental_context=environmental_context or {},
            llm_categorized=(confidence > 0.7),
            review_flagged=(confidence < 0.5)
        )
        
        self.rejection_history.append(record)
        return record
    
    def get_rejection_stats(
        self,
        inspector_id: Optional[str] = None,
        time_window_hours: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get rejection statistics."""
        # Filter records
        records = self.rejection_history
        
        if inspector_id:
            records = [r for r in records if r.inspector_id == inspector_id]
        
        if time_window_hours:
            cutoff = datetime.now() - timedelta(hours=time_window_hours)
            records = [r for r in records if r.timestamp >= cutoff]
        
        if not records:
            return {"total": 0}
        
        # Calculate statistics
        category_counts = Counter(r.rejection_category.value for r in records)
        class_confusion = Counter(
            (r.predicted_class, r.corrected_class)
            for r in records
            if r.corrected_class
        )
        
        return {
            "total": len(records),
            "categories": dict(category_counts),
            "class_confusion": dict(class_confusion),
            "avg_confidence": sum(r.predicted_confidence for r in records) / len(records),
            "llm_categorized_pct": sum(1 for r in records if r.llm_categorized) / len(records) * 100,
            "review_flagged_pct": sum(1 for r in records if r.review_flagged) / len(records) * 100
        }


class SilentConfidenceTracker:
    """
    Tracks silent approvals (approvals with no edits).
    
    Implements aidev.md requirements:
    - "Approval with no edit = silent confidence"
    - Tracking immediate vs. considered approvals
    - High-confidence signal for model quality
    """
    
    def __init__(self):
        self.silent_approvals: List[SilentConfidenceRecord] = []
        self.immediate_threshold_ms: int = 1000  # < 1 second = immediate
    
    def log_silent_approval(
        self,
        prediction_id: str,
        inspector_id: str,
        predicted_class: str,
        predicted_confidence: float,
        view_duration_ms: int,
        site_id: Optional[str] = None,
        task_context: str = ""
    ) -> SilentConfidenceRecord:
        """
        Log a silent approval (no edits made).
        
        Args:
            prediction_id: ID of approved prediction
            inspector_id: ID of inspector
            predicted_class: What was predicted
            predicted_confidence: AI's confidence
            view_duration_ms: How long inspector viewed before approving
            site_id: Site identifier
            task_context: Task description
        
        Returns:
            SilentConfidenceRecord
        """
        record = SilentConfidenceRecord(
            record_id=f"SILENT_{datetime.now().strftime('%Y%m%d_%H%M%S%f')}",
            timestamp=datetime.now(),
            prediction_id=prediction_id,
            inspector_id=inspector_id,
            predicted_class=predicted_class,
            predicted_confidence=predicted_confidence,
            view_duration_ms=view_duration_ms,
            immediate_approval=(view_duration_ms < self.immediate_threshold_ms),
            site_id=site_id,
            task_context=task_context
        )
        
        self.silent_approvals.append(record)
        return record
    
    def get_silent_confidence_stats(
        self,
        inspector_id: Optional[str] = None,
        time_window_hours: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get silent confidence statistics."""
        records = self.silent_approvals
        
        if inspector_id:
            records = [r for r in records if r.inspector_id == inspector_id]
        
        if time_window_hours:
            cutoff = datetime.now() - timedelta(hours=time_window_hours)
            records = [r for r in records if r.timestamp >= cutoff]
        
        if not records:
            return {"total": 0}
        
        immediate_count = sum(1 for r in records if r.immediate_approval)
        
        return {
            "total": len(records),
            "immediate_approvals": immediate_count,
            "immediate_pct": (immediate_count / len(records)) * 100,
            "avg_view_duration_ms": sum(r.view_duration_ms for r in records) / len(records),
            "avg_confidence": sum(r.predicted_confidence for r in records) / len(records),
            "class_distribution": dict(Counter(r.predicted_class for r in records))
        }


class InspectorProfiler:
    """
    Models inspector behavior patterns for personalized adaptation.
    
    Implements aidev.md requirements:
    - Override pattern tracking
    - Preferred terminology/vocabulary
    - Prompt style adaptation
    - Inspector ID token for personalization
    """
    
    def __init__(self):
        self.profiles: Dict[str, InspectorProfile] = {}
    
    def get_or_create_profile(self, inspector_id: str) -> InspectorProfile:
        """Get existing profile or create new one."""
        if inspector_id not in self.profiles:
            self.profiles[inspector_id] = InspectorProfile(
                inspector_id=inspector_id,
                created_at=datetime.now(),
                last_updated=datetime.now()
            )
        return self.profiles[inspector_id]
    
    def update_from_rejection(
        self,
        inspector_id: str,
        rejection: RejectionRecord
    ) -> None:
        """Update profile from rejection record."""
        profile = self.get_or_create_profile(inspector_id)
        
        profile.total_inspections += 1
        profile.total_rejections += 1
        profile.last_updated = datetime.now()
        
        # Track override classes
        if rejection.corrected_class:
            profile.common_override_classes[rejection.corrected_class] = \
                profile.common_override_classes.get(rejection.corrected_class, 0) + 1
        
        # Track rejection categories
        category = rejection.rejection_category.value
        profile.common_rejection_categories[category] = \
            profile.common_rejection_categories.get(category, 0) + 1
        
        # Extract terminology from rejection reason
        self._extract_terminology(profile, rejection.rejection_reason_raw)
    
    def update_from_approval(
        self,
        inspector_id: str,
        silent: bool = False
    ) -> None:
        """Update profile from approval."""
        profile = self.get_or_create_profile(inspector_id)
        
        profile.total_inspections += 1
        profile.total_approvals += 1
        
        if silent:
            profile.total_silent_approvals += 1
        
        profile.last_updated = datetime.now()
    
    def _extract_terminology(self, profile: InspectorProfile, text: str) -> None:
        """Extract terminology preferences from text."""
        # Simple implementation: track common phrases
        # In production, would use NLP to extract domain-specific terms
        
        words = text.lower().split()
        for i in range(len(words) - 1):
            phrase = f"{words[i]} {words[i+1]}"
            if phrase not in profile.common_phrases:
                profile.common_phrases.append(phrase)
                # Keep only top 50 phrases
                if len(profile.common_phrases) > 50:
                    profile.common_phrases.pop(0)
    
    def get_adapted_prompt_config(self, inspector_id: str) -> Dict[str, Any]:
        """
        Get prompt configuration adapted to inspector.
        
        Returns prompt style, terminology, and confidence thresholds.
        """
        profile = self.get_or_create_profile(inspector_id)
        
        # Determine prompt style based on inspector patterns
        if profile.total_rejections > profile.total_approvals * 0.5:
            prompt_style = "detailed"  # Provide more context
        elif profile.total_silent_approvals > profile.total_approvals * 0.7:
            prompt_style = "concise"  # Inspector trusts AI
        else:
            prompt_style = "standard"
        
        # Determine confidence threshold
        rejection_rate = profile.total_rejections / max(1, profile.total_inspections)
        if rejection_rate > 0.3:
            confidence_threshold = 0.75  # Stricter threshold
        elif rejection_rate < 0.1:
            confidence_threshold = 0.55  # Relaxed threshold
        else:
            confidence_threshold = 0.65  # Standard
        
        return {
            "inspector_id": inspector_id,
            "prompt_style": prompt_style,
            "confidence_threshold": confidence_threshold,
            "preferred_classes": list(profile.common_override_classes.keys())[:5],
            "common_phrases": profile.common_phrases[:10],
            "rejection_weight": profile.rejection_weight,
            "approval_weight": profile.approval_weight,
            "silent_approval_weight": profile.silent_approval_weight
        }
    
    def get_profile_summary(self, inspector_id: str) -> Dict[str, Any]:
        """Get comprehensive profile summary."""
        profile = self.get_or_create_profile(inspector_id)
        
        total = profile.total_inspections
        if total == 0:
            return {"inspector_id": inspector_id, "inspections": 0}
        
        return {
            "inspector_id": inspector_id,
            "total_inspections": total,
            "approval_rate": (profile.total_approvals / total) * 100,
            "rejection_rate": (profile.total_rejections / total) * 100,
            "silent_approval_rate": (profile.total_silent_approvals / max(1, profile.total_approvals)) * 100,
            "common_override_classes": dict(sorted(
                profile.common_override_classes.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]),
            "common_rejection_categories": dict(sorted(
                profile.common_rejection_categories.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]),
            "prompt_style": profile.prompt_style,
            "confidence_threshold": profile.confidence_threshold,
            "created_at": profile.created_at.isoformat(),
            "last_updated": profile.last_updated.isoformat()
        }


class FeedbackHarmonizer:
    """
    Harmonizes feedback weights for model training.
    
    Implements aidev.md requirements:
    - Rejected instances weighted 2.5x more than approvals
    - Silent confidence tracking
    - Live calibration of feedback weighting
    - Inspector-specific weight adaptation
    """
    
    def __init__(
        self,
        rejection_logger: RejectionLogger,
        silent_tracker: SilentConfidenceTracker,
        profiler: InspectorProfiler
    ):
        self.rejection_logger = rejection_logger
        self.silent_tracker = silent_tracker
        self.profiler = profiler
        
        # Default weights from aidev.md
        self.default_rejection_weight = 2.5
        self.default_approval_weight = 1.0
        self.default_silent_weight = 1.2
    
    def calculate_feedback_weights(
        self,
        inspector_id: str,
        time_window_hours: int = 24
    ) -> Dict[str, float]:
        """
        Calculate harmonized feedback weights for inspector.
        
        Args:
            inspector_id: Inspector to calculate weights for
            time_window_hours: Recent time window to consider
        
        Returns:
            Dict of feedback type to weight
        """
        profile = self.profiler.get_or_create_profile(inspector_id)
        
        # Get recent statistics
        rejection_stats = self.rejection_logger.get_rejection_stats(
            inspector_id=inspector_id,
            time_window_hours=time_window_hours
        )
        silent_stats = self.silent_tracker.get_silent_confidence_stats(
            inspector_id=inspector_id,
            time_window_hours=time_window_hours
        )
        
        # Calculate dynamic weights
        rejection_count = rejection_stats.get("total", 0)
        silent_count = silent_stats.get("total", 0)
        
        # Adjust rejection weight based on rejection rate
        if rejection_count > 0:
            # Higher rejection rate = lower weight (already correcting actively)
            rejection_rate = rejection_count / max(1, profile.total_inspections)
            rejection_weight = self.default_rejection_weight * (1.5 - rejection_rate)
            rejection_weight = max(1.5, min(3.5, rejection_weight))
        else:
            rejection_weight = self.default_rejection_weight
        
        # Adjust silent weight based on confidence
        if silent_count > 0:
            avg_silent_confidence = silent_stats.get("avg_confidence", 0.85)
            # Higher confidence = higher weight for silent approvals
            silent_weight = self.default_silent_weight * avg_silent_confidence
            silent_weight = max(1.0, min(1.5, silent_weight))
        else:
            silent_weight = self.default_silent_weight
        
        return {
            "rejection": rejection_weight,
            "approval": self.default_approval_weight,
            "silent_approval": silent_weight,
            "override": rejection_weight * 1.2,  # Overrides slightly higher than rejections
            "annotation": 1.0
        }
    
    def create_training_dataset_weights(
        self,
        feedback_records: List[Dict[str, Any]],
        inspector_id: str
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Create weighted training dataset from feedback.
        
        Args:
            feedback_records: List of feedback records
            inspector_id: Inspector who provided feedback
        
        Returns:
            List of (record, weight) tuples
        """
        weights = self.calculate_feedback_weights(inspector_id)
        
        weighted_records = []
        for record in feedback_records:
            action_type = record.get("action_type", "approval")
            
            # Map action to weight
            if action_type == "rejection":
                weight = weights["rejection"]
            elif action_type == "silent_approval":
                weight = weights["silent_approval"]
            elif action_type == "override":
                weight = weights["override"]
            elif action_type == "annotation":
                weight = weights["annotation"]
            else:
                weight = weights["approval"]
            
            weighted_records.append((record, weight))
        
        return weighted_records
    
    def get_harmonization_summary(self) -> Dict[str, Any]:
        """Get summary of feedback harmonization across all inspectors."""
        all_weights = {}
        for inspector_id in self.profiler.profiles.keys():
            all_weights[inspector_id] = self.calculate_feedback_weights(inspector_id)
        
        return {
            "total_inspectors": len(self.profiler.profiles),
            "inspector_weights": all_weights,
            "total_rejections": len(self.rejection_logger.rejection_history),
            "total_silent_approvals": len(self.silent_tracker.silent_approvals),
            "default_weights": {
                "rejection": self.default_rejection_weight,
                "approval": self.default_approval_weight,
                "silent_approval": self.default_silent_weight
            }
        }
