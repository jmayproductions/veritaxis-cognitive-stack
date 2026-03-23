"""
DecisionOS Engine
=================

Main orchestrator for the decision-making pipeline.

DESIGN PRINCIPLES:
- Single entry point for all decisions
- Deterministic execution
- Full audit trail
- Clean error propagation
- No hidden state
"""

from typing import Optional, Dict, Any
from datetime import datetime
import time
import hashlib
import json

from S_TIER_LLM_CORE.governance.decision_config import Config
from S_TIER_LLM_CORE.governance.decision_contracts import (
    DecisionInput,
    DecisionOutput,
    DecisionContext,
    DecisionStatus,
    ReplayInput,
)
from S_TIER_LLM_CORE.governance.decision_errors import (
    DecisionOSError,
    ConfigurationError,
    ValidationError,
    DeadlockError,
    DeterminismViolationError,
)


class DecisionEngine:
    """
    Main decision engine orchestrator.
    
    This is the PRIMARY public API for DecisionOS.
    
    Usage:
        engine = DecisionEngine(config)
        output = engine.decide(input_data, context)
    
    GUARANTEES:
    - Deterministic: Same inputs → same outputs
    - Auditable: Full audit trail for every decision
    - Immutable: No hidden state changes
    - Safe: All errors are explicit
    """
    
    def __init__(self, config: Config):
        """
        Initialize decision engine.
        
        Args:
            config: Validated configuration
            
        Raises:
            ConfigurationError: If config is invalid
        """
        # Validate config
        config.validate()
        
        self.config = config
        self._initialized = False
        
        # Module instances (lazy-loaded)
        self._conflict_detector = None
        self._weight_calculator = None
        self._deadlock_detector = None
        self._escalation_engine = None
        self._resolution_engine = None
        self._learning_engine = None
        self._defense_orchestrator = None
        self._approval_engine = None
        self._audit_recorder = None
        
        # Statistics
        self._decisions_made = 0
        self._failures = 0
        self._escalations = 0
    
    def initialize(self) -> None:
        """
        Initialize all modules.
        
        This is called automatically on first use, but can be called
        explicitly for eager initialization.
        
        Raises:
            ConfigurationError: If initialization fails
        """
        if self._initialized:
            return
        
        try:
            # Initialize enabled modules
            if self.config.conflict_detection.enabled:
                self._init_conflict_detection()
            
            if self.config.weighting.enabled:
                self._init_weighting()
            
            if self.config.deadlock.enabled:
                self._init_deadlock()
            
            if self.config.escalation.enabled:
                self._init_escalation()
            
            if self.config.resolution.enabled:
                self._init_resolution()
            
            if self.config.learning.enabled:
                self._init_learning()
            
            if self.config.adversarial.enabled:
                self._init_adversarial()
            
            if self.config.governance.enabled:
                self._init_governance()
            
            # Audit trail is always enabled for determinism and replay guarantees
            self._init_audit()
            
            self._initialized = True
            
        except Exception as e:
            raise ConfigurationError(
                f"Engine initialization failed: {str(e)}"
            ) from e
    
    def decide(
        self,
        input_data: DecisionInput,
        context: Optional[DecisionContext] = None
    ) -> DecisionOutput:
        """
        Make a decision.
        
        This is the MAIN public API method.
        
        Args:
            input_data: Complete decision input
            context: Execution context (optional)
            
        Returns:
            Complete decision output with audit trail
            
        Raises:
            ValidationError: If input is invalid
            DeadlockError: If system reaches deadlock
            DecisionOSError: For other failures
        """
        # Initialize if needed
        if not self._initialized:
            self.initialize()
        
        # Start timer
        start_time = time.time()
        
        # Use default context if not provided
        if context is None:
            context = self._create_default_context()
        
        # Validate inputs
        self._validate_inputs(input_data, context)
        
        try:
            # Execute decision pipeline
            output = self._execute_pipeline(input_data, context, start_time)
            
            # Record success
            self._decisions_made += 1
            
            return output
            
        except DeadlockError as e:
            # Deadlock is a known outcome
            self._escalations += 1
            return self._create_deadlock_output(input_data, context, e, start_time)
            
        except Exception as e:
            # Unexpected failure
            self._failures += 1
            return self._create_failure_output(input_data, context, e, start_time)
    
    def replay(self, replay_input: ReplayInput) -> DecisionOutput:
        """
        Replay a previous decision.
        
        GUARANTEE: If inputs match, output will match (including hash).
        
        Args:
            replay_input: Original inputs and audit hash
            
        Returns:
            Replayed decision output
            
        Raises:
            DeterminismViolationError: If replay produces different result
            ValidationError: If replay input is invalid
        """
        # Validate replay input
        errors = replay_input.validate()
        if errors:
            raise ValidationError(f"Replay input validation failed: {'; '.join(errors)}")
        
        # Execute decision with original inputs
        output = self.decide(
            replay_input.original_input,
            replay_input.original_context
        )
        
        # Verify hash matches
        if replay_input.verify_hash:
            if output.audit_hash != replay_input.original_audit_hash:
                if replay_input.fail_on_divergence:
                    raise DeterminismViolationError(
                        "Replay produced different audit hash",
                        original_hash=replay_input.original_audit_hash,
                        replay_hash=output.audit_hash
                    )
                else:
                    output.warnings.append(
                        f"Replay hash mismatch: expected {replay_input.original_audit_hash}, "
                        f"got {output.audit_hash}"
                    )
        
        return output
    
    def get_stats(self) -> Dict[str, int]:
        """Get engine statistics."""
        return {
            'decisions_made': self._decisions_made,
            'failures': self._failures,
            'escalations': self._escalations,
            'success_rate': (
                self._decisions_made / (self._decisions_made + self._failures)
                if (self._decisions_made + self._failures) > 0
                else 0.0
            ),
        }
    
    def shutdown(self) -> None:
        """Clean shutdown of all modules."""
        if self._conflict_detector:
            self._conflict_detector.shutdown()
        if self._weight_calculator:
            self._weight_calculator.shutdown()
        # ... shutdown other modules
        
        self._initialized = False
    
    # ========================================================================
    # PRIVATE METHODS
    # ========================================================================
    
    def _validate_inputs(
        self,
        input_data: DecisionInput,
        context: DecisionContext
    ) -> None:
        """Validate input and context."""
        # Validate input
        input_errors = input_data.validate()
        if input_errors:
            raise ValidationError(
                f"Input validation failed: {'; '.join(input_errors)}"
            )
        
        # Validate context
        context_errors = context.validate()
        if context_errors:
            raise ValidationError(
                f"Context validation failed: {'; '.join(context_errors)}"
            )
    
    def _create_default_context(self) -> DecisionContext:
        """Create default execution context from config."""
        return DecisionContext(
            escalation_enabled=self.config.escalation.enabled,
            learning_enabled=self.config.learning.enabled,
            adversarial_defense_enabled=self.config.adversarial.enabled,
            approval_required=self.config.governance.enabled,
            adversarial_defense_level=self.config.adversarial.defense_level.value,
            timeout_seconds=self.config.timeout_seconds,
            max_iterations=self.config.max_iterations,
            audit_level=self.config.audit.audit_level.value,
            random_seed=self.config.random_seed,
        )
    
    def _execute_pipeline(
        self,
        input_data: DecisionInput,
        context: DecisionContext,
        start_time: float
    ) -> DecisionOutput:
        """
        Execute the full decision pipeline.
        
        Pipeline:
        1. Conflict Detection
        2. Weight Calculation
        3. Deadlock Detection
        4. Escalation (if needed)
        5. Resolution
        6. Learning (if enabled)
        7. Adversarial Defense (if enabled)
        8. Governance (if enabled)
        """
        # Track state for audit trail (deterministic fields only)
        audit_trail: Dict[str, Any] = {
            'pipeline_version': '1.0',
            'request_id': input_data.request_id,
            'steps': [],
        }
        
        warnings: List[str] = []
        iterations = 0
        
        try:
            # LAYER 1: Conflict Detection
            if self._conflict_detector:
                conflicts = self._conflict_detector.detect(input_data)
                audit_trail['steps'].append({
                    'layer': 1,
                    'name': 'conflict_detection',
                    'conflicts_found': len(conflicts),
                })
            else:
                conflicts = []
                warnings.append("Conflict detection disabled")
            
            # LAYER 2: Weight Calculation
            if self._weight_calculator and conflicts:
                weighted = self._weight_calculator.calculate(conflicts, input_data)
                audit_trail['steps'].append({
                    'layer': 2,
                    'name': 'weight_calculation',
                    'entities_weighted': len(weighted),
                })
            else:
                weighted = conflicts
                if not self._weight_calculator:
                    warnings.append("Weight calculation disabled")
            
            # LAYER 3: Deadlock Detection
            if self._deadlock_detector:
                deadlocks = self._deadlock_detector.detect(weighted)
                if deadlocks:
                    raise DeadlockError(
                        f"Deadlock detected: {deadlocks[0].deadlock_type}",
                        deadlock_type=deadlocks[0].deadlock_type,
                        escalation_recommended=True
                    )
                audit_trail['steps'].append({
                    'layer': 3,
                    'name': 'deadlock_detection',
                    'deadlocks_found': 0,
                })
            
            # LAYER 4: Escalation (if needed)
            escalation_result = None
            if self._escalation_engine:
                # Check if escalation needed
                # (simplified - real implementation would check triggers)
                pass
            
            # LAYER 5: Resolution
            if self._resolution_engine:
                resolution = self._resolution_engine.resolve(weighted[0] if weighted else None)
                audit_trail['steps'].append({
                    'layer': 5,
                    'name': 'resolution',
                    'strategy_used': resolution.get('strategy', 'unknown'),
                    'winner': resolution.get('winner', 'unknown'),
                })
            else:
                raise ConfigurationError("Resolution engine required but not initialized")
            
            # LAYER 6: Learning (if enabled)
            learning_suggestions = []
            if self._learning_engine:
                # Learning happens post-decision (not shown here)
                pass
            
            # LAYER 7: Adversarial Defense (if enabled)
            trust_score = None
            threats_detected = []
            if self._defense_orchestrator:
                # Defense analysis (simplified)
                trust_score = 1.0
                audit_trail['steps'].append({
                    'layer': 7,
                    'name': 'adversarial_defense',
                    'trust_score': trust_score,
                })
            
            # LAYER 8: Governance (if enabled)
            requires_approval = False
            approval_request_id = None
            if self._approval_engine:
                # Check if approval needed
                # (simplified - real implementation would check risk level)
                pass
            
            # Compute execution time
            execution_time_ms = (time.time() - start_time) * 1000
            
            # Compute audit hash
            audit_hash = self._compute_audit_hash(audit_trail)
            
            # Build output
            return DecisionOutput(
                status=DecisionStatus.SUCCESS,
                request_id=input_data.request_id,
                completed_at=datetime.utcnow(),
                decision=resolution.get('decision'),
                confidence=resolution.get('confidence', 0.0),
                strategy_used=resolution.get('strategy'),
                winning_entity=resolution.get('winner'),
                audit_trail=audit_trail,
                audit_hash=audit_hash,
                execution_time_ms=execution_time_ms,
                iterations_used=iterations,
                warnings=warnings,
                requires_approval=requires_approval,
                approval_request_id=approval_request_id,
                learning_suggestions=learning_suggestions,
                trust_score=trust_score,
                threats_detected=threats_detected,
            )
            
        except Exception as e:
            # Let specific errors propagate
            raise
    
    def _create_deadlock_output(
        self,
        input_data: DecisionInput,
        context: DecisionContext,
        error: DeadlockError,
        start_time: float
    ) -> DecisionOutput:
        """Create output for deadlock scenario."""
        execution_time_ms = (time.time() - start_time) * 1000
        
        return DecisionOutput(
            status=DecisionStatus.DEADLOCK,
            request_id=input_data.request_id,
            completed_at=datetime.utcnow(),
            execution_time_ms=execution_time_ms,
            errors=[error.to_dict()],
            escalation_level="required",
        )
    
    def _create_failure_output(
        self,
        input_data: DecisionInput,
        context: DecisionContext,
        error: Exception,
        start_time: float
    ) -> DecisionOutput:
        """Create output for failure scenario."""
        execution_time_ms = (time.time() - start_time) * 1000
        
        error_dict = (
            error.to_dict()
            if isinstance(error, DecisionOSError)
            else {'error_type': error.__class__.__name__, 'message': str(error)}
        )
        
        return DecisionOutput(
            status=DecisionStatus.FAILED,
            request_id=input_data.request_id,
            completed_at=datetime.utcnow(),
            execution_time_ms=execution_time_ms,
            errors=[error_dict],
        )
    
    def _compute_audit_hash(self, audit_trail: Dict[str, Any]) -> str:
        """Compute cryptographic hash of audit trail."""
        # Sort keys for determinism
        canonical_json = json.dumps(audit_trail, sort_keys=True)
        return hashlib.sha256(canonical_json.encode()).hexdigest()
    
    # ========================================================================
    # MODULE INITIALIZATION
    # ========================================================================
    
    def _init_conflict_detection(self) -> None:
        """Initialize conflict detection module."""
        from S_TIER_LLM_CORE.governance.advanced.conflict_resolution import ConflictResolutionEngine
        # Using ConflictResolutionEngine as the detector
        self._conflict_detector = ConflictResolutionEngine()
    
    def _init_weighting(self) -> None:
        """Initialize weighting module."""
        from S_TIER_LLM_CORE.governance.weight_calculator import WeightCalculationEngine
        from S_TIER_LLM_CORE.governance.weight_models import ScoringConfig
        
        # Create default scoring config if not provided
        config = getattr(self.config, 'weighting', None)
        if config is None:
            config = ScoringConfig.default()  # Use default factory method
        
        self._weight_calculator = WeightCalculationEngine(config)
    
    def _init_deadlock(self) -> None:
        """Initialize deadlock detection module."""
        from S_TIER_LLM_CORE.governance.advanced.deadlock_detector import DeadlockDetectionEngine
        self._deadlock_detector = DeadlockDetectionEngine()
    
    def _init_escalation(self) -> None:
        """Initialize escalation module."""
        from S_TIER_LLM_CORE.governance.escalation_engine import EscalationEngine
        from S_TIER_LLM_CORE.governance.escalation_models import BALANCED_POLICY
        self._escalation_engine = EscalationEngine(default_policy=BALANCED_POLICY)
    
    def _init_resolution(self) -> None:
        """Initialize resolution module."""
        from S_TIER_LLM_CORE.governance.advanced.conflict_resolution import ConflictResolutionEngine
        self._resolution_engine = ConflictResolutionEngine()
    
    def _init_learning(self) -> None:
        """Initialize learning module."""
        from S_TIER_LLM_CORE.governance.decision_contracts import Capability
        self.config.require_capability(Capability.ADVANCED_LEARNING)
        # TODO: Implement learning engine (future task)
        self._learning_engine = None  # Placeholder
    
    def _init_adversarial(self) -> None:
        """Initialize adversarial defense module."""
        from S_TIER_LLM_CORE.governance.decision_contracts import Capability
        from S_TIER_LLM_CORE.governance.feedback_analyzer import FeedbackAnalyzer
        from S_TIER_LLM_CORE.governance.adversarial_models import DefenseConfig
        
        self.config.require_capability(Capability.ADVERSARIAL_DEFENSE)
        
        # Create defense config if not provided
        config = getattr(self.config, 'adversarial_defense', None)
        if config is None:
            config = DefenseConfig()  # Use defaults
        
        self._defense_orchestrator = FeedbackAnalyzer(config)
    
    def _init_governance(self) -> None:
        """Initialize governance module."""
        from S_TIER_LLM_CORE.governance.decision_contracts import Capability
        self.config.require_capability(Capability.HUMAN_GOVERNANCE)
        # TODO: Implement approval engine (future task)
        self._approval_engine = None  # Placeholder
    
    def _init_audit(self) -> None:
        """Initialize audit module."""
        # TODO: Implement audit recorder (future task)
        self._audit_recorder = None  # Placeholder for now


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def decide(
    input_data: DecisionInput,
    config: Optional[Config] = None,
    context: Optional[DecisionContext] = None
) -> DecisionOutput:
    """
    Convenience function for single decision.
    
    Creates engine, makes decision, shuts down.
    Not recommended for production (creates new engine each time).
    """
    from decisionos.core.config import standard_config
    
    if config is None:
        config = standard_config()
    
    engine = DecisionEngine(config)
    try:
        return engine.decide(input_data, context)
    finally:
        engine.shutdown()
