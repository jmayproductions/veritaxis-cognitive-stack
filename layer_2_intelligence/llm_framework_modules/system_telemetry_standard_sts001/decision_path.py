"""
System Telemetry Standard (STS-001)
Decision Path Encoder

Tracks decision chains with step-by-step reasoning, confidence trajectories,
uncertainty markers, and branching logic.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid


class ExecutionMode(Enum):
    """Execution mode classification."""
    DETERMINISTIC = "deterministic"
    PROBABILISTIC = "probabilistic"
    HYBRID = "hybrid"


class StepType(Enum):
    """Decision step type taxonomy."""
    INPUT_ANALYSIS = "input_analysis"
    CLASSIFICATION = "classification"
    BRANCHING = "branching"
    MODEL_INVOCATION = "model_invocation"
    MODEL_SWITCH = "model_switch"
    RULE_EVALUATION = "rule_evaluation"
    RULE_OVERRIDE = "rule_override"
    CONFIDENCE_ADJUSTMENT = "confidence_adjustment"
    AGGREGATION = "aggregation"
    VALIDATION = "validation"
    OUTPUT_GENERATION = "output_generation"
    FALLBACK_TRIGGER = "fallback_trigger"
    HUMAN_ESCALATION = "human_escalation"
    REDACTED = "redacted"


class UncertaintyType(Enum):
    """Uncertainty classification."""
    ALEATORIC = "aleatoric"  # Inherent randomness
    EPISTEMIC = "epistemic"  # Lack of knowledge
    AMBIGUITY = "ambiguity"  # Multiple interpretations


class BranchType(Enum):
    """Branch decision type."""
    CONDITIONAL = "conditional"
    PROBABILISTIC = "probabilistic"
    PARALLEL = "parallel"
    FALLBACK = "fallback"


class SelectionMethod(Enum):
    """Branch selection method."""
    RULE_BASED = "rule_based"
    CONFIDENCE_THRESHOLD = "confidence_threshold"
    MODEL_SELECTION = "model_selection"
    HUMAN_SELECTION = "human_selection"
    RANDOM = "random"


class ConfidenceFactorType(Enum):
    """Confidence factor categories."""
    INPUT_QUALITY = "input_quality"
    MODEL_CERTAINTY = "model_certainty"
    DATA_FRESHNESS = "data_freshness"
    CONTEXT_COMPLETENESS = "context_completeness"
    RULE_MATCH_SCORE = "rule_match_score"
    VALIDATION_RESULT = "validation_result"
    HISTORICAL_ACCURACY = "historical_accuracy"
    EXPERT_OVERRIDE = "expert_override"
    UNCERTAINTY_PENALTY = "uncertainty_penalty"
    CONSENSUS_STRENGTH = "consensus_strength"


@dataclass
class ConfidenceFactor:
    """Factor contributing to confidence score."""
    factor_type: ConfidenceFactorType
    contribution: float  # -1.0 to 1.0
    explanation: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "factor_type": self.factor_type.value,
            "contribution": self.contribution,
        }
        if self.explanation:
            result["explanation"] = self.explanation
        return result


@dataclass
class DataReference:
    """Reference to input/output data."""
    ref_type: str  # hash, inline, external
    data_hash: Optional[str] = None
    inline_value: Optional[Any] = None
    external_uri: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {"ref_type": self.ref_type}
        if self.data_hash:
            result["data_hash"] = self.data_hash
        if self.inline_value is not None:
            result["inline_value"] = self.inline_value
        if self.external_uri:
            result["external_uri"] = self.external_uri
        return result


@dataclass
class Uncertainty:
    """Uncertainty quantification."""
    uncertainty_type: UncertaintyType
    magnitude: float  # 0.0 to 1.0
    ambiguity_markers: Optional[List[str]] = None
    alternatives_considered: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "uncertainty_type": self.uncertainty_type.value,
            "magnitude": self.magnitude,
        }
        if self.ambiguity_markers:
            result["ambiguity_markers"] = self.ambiguity_markers
        if self.alternatives_considered is not None:
            result["alternatives_considered"] = self.alternatives_considered
        return result


@dataclass
class Branch:
    """Alternative branch information."""
    branch_id: str
    condition: Optional[str] = None
    probability: Optional[float] = None
    was_taken: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "branch_id": self.branch_id,
            "was_taken": self.was_taken,
        }
        if self.condition:
            result["condition"] = self.condition
        if self.probability is not None:
            result["probability"] = self.probability
        return result


@dataclass
class Branching:
    """Branching decision information."""
    branch_type: BranchType
    branches_available: List[Branch]
    selection_method: SelectionMethod
    selected_branch_id: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "branch_type": self.branch_type.value,
            "branches_available": [b.to_dict() for b in self.branches_available],
            "selection_method": self.selection_method.value,
            "selected_branch_id": self.selected_branch_id,
        }


@dataclass
class ModelInfo:
    """Model invocation details."""
    model_id: str
    model_type: str  # llm, classifier, embedder, etc.
    provider: Optional[str] = None
    tokens_input: Optional[int] = None
    tokens_output: Optional[int] = None
    temperature: Optional[float] = None
    top_p: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "model_id": self.model_id,
            "model_type": self.model_type,
        }
        if self.provider:
            result["provider"] = self.provider
        if self.tokens_input is not None:
            result["tokens_input"] = self.tokens_input
        if self.tokens_output is not None:
            result["tokens_output"] = self.tokens_output
        if self.temperature is not None:
            result["temperature"] = self.temperature
        if self.top_p is not None:
            result["top_p"] = self.top_p
        return result


@dataclass
class DecisionStep:
    """
    Single step in decision chain.
    
    Captures reasoning, confidence changes, and context for each decision point.
    """
    step_id: str
    step_type: StepType
    reasoning: str
    confidence_before: float = 0.0
    confidence_after: float = 0.0
    input_ref: Optional[DataReference] = None
    output_ref: Optional[DataReference] = None
    confidence_factors: Optional[List[ConfidenceFactor]] = None
    uncertainty: Optional[Uncertainty] = None
    branching: Optional[Branching] = None
    model_info: Optional[ModelInfo] = None
    
    @property
    def confidence_delta(self) -> float:
        """Compute confidence change."""
        return self.confidence_after - self.confidence_before
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "step_id": self.step_id,
            "step_type": self.step_type.value,
            "reasoning": self.reasoning,
            "confidence_before": self.confidence_before,
            "confidence_after": self.confidence_after,
            "confidence_delta": self.confidence_delta,
        }
        
        if self.input_ref:
            result["input_ref"] = self.input_ref.to_dict()
        if self.output_ref:
            result["output_ref"] = self.output_ref.to_dict()
        if self.confidence_factors:
            result["confidence_factors"] = [f.to_dict() for f in self.confidence_factors]
        if self.uncertainty:
            result["uncertainty"] = self.uncertainty.to_dict()
        if self.branching:
            result["branching"] = self.branching.to_dict()
        if self.model_info:
            result["model_info"] = self.model_info.to_dict()
        
        return result


class DecisionPath:
    """
    Complete decision chain with step-by-step tracking.
    
    Provides explainability through reasoning trace, confidence trajectory,
    and uncertainty quantification.
    """
    
    def __init__(
        self,
        execution_mode: ExecutionMode,
        path_id: Optional[str] = None,
        redaction_applied: bool = False,
    ):
        """
        Initialize decision path.
        
        Args:
            execution_mode: How decisions are made
            path_id: Unique path identifier (auto-generated if None)
            redaction_applied: Whether sensitive data was redacted
        """
        self.path_id = path_id or self._generate_path_id()
        self.execution_mode = execution_mode
        self.steps: List[DecisionStep] = []
        self.redaction_applied = redaction_applied
    
    def _generate_path_id(self) -> str:
        """Generate unique path ID."""
        return f"dp_{uuid.uuid4().hex[:16]}"
    
    def add_step(self, step: DecisionStep) -> None:
        """Add step to decision chain."""
        self.steps.append(step)
    
    @property
    def confidence_trajectory(self) -> List[float]:
        """Get confidence values at each step."""
        return [step.confidence_after for step in self.steps]
    
    @property
    def final_confidence(self) -> float:
        """Get final confidence value."""
        if not self.steps:
            return 0.0
        return self.steps[-1].confidence_after
    
    @property
    def total_confidence_gain(self) -> float:
        """Calculate total confidence gain/loss."""
        if not self.steps:
            return 0.0
        return self.steps[-1].confidence_after - self.steps[0].confidence_before
    
    def get_step_by_id(self, step_id: str) -> Optional[DecisionStep]:
        """Find step by ID."""
        for step in self.steps:
            if step.step_id == step_id:
                return step
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "path_id": self.path_id,
            "execution_mode": self.execution_mode.value,
            "steps": [step.to_dict() for step in self.steps],
            "confidence_trajectory": self.confidence_trajectory,
            "redaction_applied": self.redaction_applied,
        }


class DecisionPathBuilder:
    """
    Builder for constructing decision paths with fluent interface.
    
    Simplifies creation of complex decision chains.
    """
    
    def __init__(
        self,
        execution_mode: ExecutionMode,
        path_id: Optional[str] = None,
    ):
        """Initialize builder."""
        self._path = DecisionPath(execution_mode, path_id)
        self._step_counter = 0
        self._last_confidence = 0.0
    
    def add_step(
        self,
        step_type: StepType,
        reasoning: str,
        confidence_after: Optional[float] = None,
        input_ref: Optional[DataReference] = None,
        output_ref: Optional[DataReference] = None,
        confidence_factors: Optional[List[ConfidenceFactor]] = None,
        uncertainty: Optional[Uncertainty] = None,
        branching: Optional[Branching] = None,
        model_info: Optional[ModelInfo] = None,
    ) -> 'DecisionPathBuilder':
        """
        Add step to decision path.
        
        Args:
            step_type: Type of decision step
            reasoning: Human-readable explanation
            confidence_after: Confidence after this step (defaults to last confidence)
            input_ref: Input data reference
            output_ref: Output data reference
            confidence_factors: Factors affecting confidence
            uncertainty: Uncertainty quantification
            branching: Branching decision details
            model_info: Model invocation details
        """
        self._step_counter += 1
        step_id = f"s{self._step_counter:03d}"
        
        if confidence_after is None:
            confidence_after = self._last_confidence
        
        step = DecisionStep(
            step_id=step_id,
            step_type=step_type,
            reasoning=reasoning,
            confidence_before=self._last_confidence,
            confidence_after=confidence_after,
            input_ref=input_ref,
            output_ref=output_ref,
            confidence_factors=confidence_factors,
            uncertainty=uncertainty,
            branching=branching,
            model_info=model_info,
        )
        
        self._path.add_step(step)
        self._last_confidence = confidence_after
        
        return self
    
    def with_redaction(self) -> 'DecisionPathBuilder':
        """Mark path as having redacted sensitive data."""
        self._path.redaction_applied = True
        return self
    
    def build(self) -> DecisionPath:
        """Build and return the decision path."""
        if not self._path.steps:
            raise ValueError("Decision path must have at least one step")
        return self._path


class QuickPath:
    """
    Quick decision path constructors for common patterns.
    """
    
    @staticmethod
    def simple_classification(
        input_data: str,
        classification: str,
        confidence: float,
    ) -> DecisionPath:
        """
        Create simple classification decision path.
        
        Args:
            input_data: Input description
            classification: Classification result
            confidence: Classification confidence
        """
        builder = DecisionPathBuilder(ExecutionMode.DETERMINISTIC)
        builder.add_step(
            step_type=StepType.INPUT_ANALYSIS,
            reasoning=f"Analyzed input: {input_data}",
            confidence_after=0.5,
        )
        builder.add_step(
            step_type=StepType.CLASSIFICATION,
            reasoning=f"Classified as: {classification}",
            confidence_after=confidence,
        )
        return builder.build()
    
    @staticmethod
    def llm_inference(
        prompt: str,
        model_id: str,
        response: str,
        confidence: float,
        tokens_input: int,
        tokens_output: int,
    ) -> DecisionPath:
        """
        Create LLM inference decision path.
        
        Args:
            prompt: Input prompt
            model_id: Model identifier
            response: Model response
            confidence: Response confidence
            tokens_input: Input tokens
            tokens_output: Output tokens
        """
        builder = DecisionPathBuilder(ExecutionMode.PROBABILISTIC)
        builder.add_step(
            step_type=StepType.INPUT_ANALYSIS,
            reasoning="Validated and prepared prompt",
            confidence_after=1.0,
        )
        builder.add_step(
            step_type=StepType.MODEL_INVOCATION,
            reasoning=f"Invoked {model_id} for generation",
            confidence_after=confidence,
            model_info=ModelInfo(
                model_id=model_id,
                model_type="llm",
                tokens_input=tokens_input,
                tokens_output=tokens_output,
            ),
        )
        return builder.build()
    
    @staticmethod
    def fallback_chain(
        primary_service: str,
        fallback_service: str,
        reason: str,
    ) -> DecisionPath:
        """
        Create fallback decision path.
        
        Args:
            primary_service: Primary service that failed
            fallback_service: Fallback service used
            reason: Reason for fallback
        """
        builder = DecisionPathBuilder(ExecutionMode.HYBRID)
        builder.add_step(
            step_type=StepType.INPUT_ANALYSIS,
            reasoning=f"Attempted {primary_service}",
            confidence_after=0.9,
        )
        builder.add_step(
            step_type=StepType.FALLBACK_TRIGGER,
            reasoning=f"Fallback triggered: {reason}",
            confidence_after=0.6,
        )
        builder.add_step(
            step_type=StepType.OUTPUT_GENERATION,
            reasoning=f"Used fallback: {fallback_service}",
            confidence_after=0.75,
        )
        return builder.build()


if __name__ == "__main__":
    # Example: Build complex decision path
    builder = DecisionPathBuilder(ExecutionMode.PROBABILISTIC)
    
    # Step 1: Input analysis
    builder.add_step(
        step_type=StepType.INPUT_ANALYSIS,
        reasoning="Validated user query and extracted intent",
        confidence_after=0.85,
        confidence_factors=[
            ConfidenceFactor(
                factor_type=ConfidenceFactorType.INPUT_QUALITY,
                contribution=0.8,
                explanation="Well-formed query with clear intent"
            ),
        ],
    )
    
    # Step 2: Classification with branching
    builder.add_step(
        step_type=StepType.CLASSIFICATION,
        reasoning="Classified query type as 'data_retrieval'",
        confidence_after=0.92,
        branching=Branching(
            branch_type=BranchType.CONDITIONAL,
            branches_available=[
                Branch(branch_id="br_001", condition="similarity > 0.9", was_taken=True),
                Branch(branch_id="br_002", condition="similarity > 0.7", was_taken=False),
                Branch(branch_id="br_003", condition="default", was_taken=False),
            ],
            selection_method=SelectionMethod.CONFIDENCE_THRESHOLD,
            selected_branch_id="br_001",
        ),
    )
    
    # Step 3: Model invocation
    builder.add_step(
        step_type=StepType.MODEL_INVOCATION,
        reasoning="Invoked retrieval model to fetch relevant documents",
        confidence_after=0.88,
        model_info=ModelInfo(
            model_id="gpt-4",
            model_type="llm",
            provider="openai",
            tokens_input=150,
            tokens_output=420,
            temperature=0.7,
        ),
        uncertainty=Uncertainty(
            uncertainty_type=UncertaintyType.EPISTEMIC,
            magnitude=0.12,
            alternatives_considered=3,
        ),
    )
    
    path = builder.build()
    
    print(f"Path ID: {path.path_id}")
    print(f"Final Confidence: {path.final_confidence}")
    print(f"Confidence Trajectory: {path.confidence_trajectory}")
    print(f"\nSteps:")
    for step in path.steps:
        print(f"  {step.step_id}: {step.step_type.value}")
        print(f"    Reasoning: {step.reasoning}")
        print(f"    Confidence: {step.confidence_before:.2f} → {step.confidence_after:.2f}")
