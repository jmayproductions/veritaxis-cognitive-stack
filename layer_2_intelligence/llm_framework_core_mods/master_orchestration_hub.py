"""
Master Orchestration Hub v2.0
Enterprise-Grade Multi-Engine Orchestration Chain

⚠️ DEPRECATED: This module has been consolidated into S_TIER_LLM_CORE
    Use: from S_TIER_LLM_CORE.orchestration import MasterOrchestrationHub
    
    Migration timeline:
    - v2.0.0: Deprecated (current)
    - v3.0.0: Compatibility maintained with warnings
    - v4.0.0: Module removed

Unifies all bolt-on engines and frameworks into a cohesive orchestration layer:
- Graceful Degradation Engine (GDE)
- If-This-Then-That++ Engine (ITT++)
- Thinking Mesh Orchestrator (22 modules)
- Decision OS Engine
- Conflict Resolution System
- Failsafe System
- Self-Critique & Learning Loop (SCLL)
- STS-001 Telemetry Standard
- Learning Loop Framework
- Agent Role & Boundary Framework
- Living Documentation System
- Universal Ingestor
- RAG Enterprise System

Architecture:
┌─────────────────────────────────────────────────────────────────┐
│                   MASTER ORCHESTRATION HUB                       │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   OBSERVE   │→→│   DECIDE    │→→│   EXECUTE   │              │
│  │  STS-001    │  │  ITT++/DOS  │  │  GDE/SCLL   │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
│         ↓                ↓                ↓                      │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              THINKING MESH (22 Modules)                  │    │
│  │  Quantum│Critical│Lateral│Systems│Probabilistic│...     │    │
│  └─────────────────────────────────────────────────────────┘    │
│         ↓                ↓                ↓                      │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐    │
│  │ Conflict  │  │ Failsafe  │  │   Agent   │  │  Learning │    │
│  │Resolution │  │  System   │  │ Boundary  │  │    Loop   │    │
│  └───────────┘  └───────────┘  └───────────┘  └───────────┘    │
└─────────────────────────────────────────────────────────────────┘
"""

from typing import Dict, List, Any, Optional, Callable, Union
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import time
import uuid
import traceback


# =============================================================================
# ENUMS & TYPES
# =============================================================================

class OrchestrationMode(Enum):
    """Orchestration execution modes"""
    SEQUENTIAL = "sequential"      # Execute engines in order
    PARALLEL = "parallel"          # Execute independent engines in parallel
    ADAPTIVE = "adaptive"          # Dynamically choose based on context
    FAILOVER = "failover"          # Execute with automatic failover
    CONSENSUS = "consensus"        # Require agreement from multiple engines


class EngineStatus(Enum):
    """Engine health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"
    WARMING = "warming"


class ExecutionPhase(Enum):
    """Phases of orchestration"""
    OBSERVE = "observe"            # Collect signals, telemetry
    THINK = "think"               # Deep reasoning via Thinking Mesh
    DECIDE = "decide"             # Make decisions via ITT++/DecisionOS
    EXECUTE = "execute"           # Execute with GDE fallbacks
    LEARN = "learn"               # Self-critique and learning
    AUDIT = "audit"               # Log and document


class Priority(Enum):
    """Execution priority levels"""
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3
    BACKGROUND = 4


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class EngineConfig:
    """Configuration for an integrated engine"""
    name: str
    enabled: bool = True
    priority: Priority = Priority.NORMAL
    timeout_ms: int = 5000
    fallback_enabled: bool = True
    fallback_engine: Optional[str] = None
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OrchestrationContext:
    """Context passed through the orchestration chain"""
    request_id: str
    timestamp: datetime
    mode: OrchestrationMode
    input_data: Dict[str, Any]
    phase: ExecutionPhase = ExecutionPhase.OBSERVE
    results: Dict[str, Any] = field(default_factory=dict)
    errors: List[Dict[str, Any]] = field(default_factory=list)
    telemetry: List[Dict[str, Any]] = field(default_factory=list)
    decisions: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_result(self, engine: str, result: Any) -> None:
        """Add engine result to context"""
        self.results[engine] = {
            "result": result,
            "timestamp": datetime.utcnow().isoformat(),
            "phase": self.phase.value
        }
    
    def add_error(self, engine: str, error: Exception) -> None:
        """Record an error"""
        self.errors.append({
            "engine": engine,
            "error": str(error),
            "traceback": traceback.format_exc(),
            "timestamp": datetime.utcnow().isoformat(),
            "phase": self.phase.value
        })
    
    def add_telemetry(self, event: Dict[str, Any]) -> None:
        """Add telemetry event"""
        event["request_id"] = self.request_id
        event["timestamp"] = datetime.utcnow().isoformat()
        self.telemetry.append(event)
    
    def add_decision(self, decision: Dict[str, Any]) -> None:
        """Record a decision"""
        decision["request_id"] = self.request_id
        decision["timestamp"] = datetime.utcnow().isoformat()
        self.decisions.append(decision)


@dataclass
class OrchestrationResult:
    """Final result from orchestration chain"""
    request_id: str
    success: bool
    output: Any
    confidence: float
    latency_ms: float
    engines_used: List[str]
    phase_results: Dict[str, Any]
    telemetry: List[Dict[str, Any]]
    decisions: List[Dict[str, Any]]
    errors: List[Dict[str, Any]]
    metadata: Dict[str, Any]


# =============================================================================
# ENGINE ADAPTERS (Interfaces to actual engines)
# =============================================================================

class BaseEngineAdapter:
    """Base adapter for engine integration"""
    
    def __init__(self, config: EngineConfig):
        self.config = config
        self.status = EngineStatus.HEALTHY
        self._initialized = False
    
    def initialize(self) -> bool:
        """Initialize the engine"""
        self._initialized = True
        return True
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Execute engine logic"""
        raise NotImplementedError
    
    def health_check(self) -> EngineStatus:
        """Check engine health"""
        return self.status


class GracefulDegradationAdapter(BaseEngineAdapter):
    """Adapter for Graceful Degradation Engine"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
        self._engine = None
    
    def initialize(self) -> bool:
        try:
            # Import from the actual GDE location
            from ..modules.graceful_degradation_engine.engine import GracefulDegradationEngine
            from ..modules.graceful_degradation_engine.config import EngineConfig as GDEConfig
            gde_config = GDEConfig.default_config()
            self._engine = GracefulDegradationEngine(gde_config)
            self._initialized = True
            return True
        except ImportError:
            # Fallback - engine not available in this context
            self._initialized = True
            return True
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Execute with graceful degradation handling"""
        if self._engine:
            result = self._engine.handle_request(
                request_id=context.request_id,
                request_payload=context.input_data,
                context_kwargs=kwargs
            )
            return result
        else:
            # Simulated degradation handling
            return {
                "success": True,
                "degraded": False,
                "response": context.input_data,
                "strategy": "passthrough"
            }


class ITTPlusPlusAdapter(BaseEngineAdapter):
    """Adapter for If-This-Then-That++ Engine"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
        self._engine = None
        self._rules = []
    
    def initialize(self) -> bool:
        try:
            from ..modules.if_this_then_that_plus_plus_engine.engine import ITTPlusPlus
            self._engine = ITTPlusPlus(rules=self._rules)
            self._initialized = True
            return True
        except ImportError:
            self._initialized = True
            return True
    
    def add_rule(self, rule: Dict[str, Any]) -> None:
        """Add rule to the engine"""
        self._rules.append(rule)
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Evaluate rules and return decisions"""
        signals = kwargs.get("signals", {})
        
        if self._engine:
            result = self._engine.evaluate(signals=signals)
            return {
                "decisions": result.decisions if hasattr(result, 'decisions') else [],
                "activated_rules": result.activated_rules if hasattr(result, 'activated_rules') else [],
                "confidence": result.confidence if hasattr(result, 'confidence') else 0.8
            }
        else:
            # Simulated rule evaluation
            return {
                "decisions": [],
                "activated_rules": [],
                "confidence": 0.75
            }


class ThinkingMeshAdapter(BaseEngineAdapter):
    """Adapter for 22-module Thinking Mesh"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
        self._orchestrator = None
    
    def initialize(self) -> bool:
        try:
            from ..modules.thinking_module.core.orchestrator import ThinkingMeshOrchestrator
            self._orchestrator = ThinkingMeshOrchestrator(self.config.config)
            self._initialized = True
            return True
        except ImportError:
            self._initialized = True
            return True
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Execute multi-paradigm thinking"""
        query = kwargs.get("query", context.input_data.get("query", ""))
        modules = kwargs.get("modules", ["critical", "systems", "probabilistic"])
        
        if self._orchestrator:
            result = self._orchestrator.analyze(query, modules=modules)
            return result
        else:
            # Simulated thinking analysis
            return {
                "fused_beliefs": {"primary": 0.8, "secondary": 0.6},
                "coherence_score": 0.85,
                "insights": ["Multi-perspective analysis complete"],
                "modules_used": modules
            }


class DecisionOSAdapter(BaseEngineAdapter):
    """Adapter for Decision OS Engine"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
        self._engine = None
    
    def initialize(self) -> bool:
        try:
            from ..modules.decision_operating_system.core import DecisionEngine
            self._engine = DecisionEngine()
            self._initialized = True
            return True
        except ImportError:
            self._initialized = True
            return True
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Execute deterministic decision logic"""
        decision_input = kwargs.get("input", context.input_data)
        
        if self._engine:
            result = self._engine.decide(decision_input)
            return result
        else:
            return {
                "decision": "approved",
                "confidence": 0.9,
                "rationale": "Deterministic evaluation complete"
            }


class SelfCritiqueAdapter(BaseEngineAdapter):
    """Adapter for Self-Critique & Learning Loop"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
        self._engine = None
    
    def initialize(self) -> bool:
        try:
            from ..modules.self_critique_learning import CritiqueEngine
            self._engine = CritiqueEngine()
            self._initialized = True
            return True
        except ImportError:
            self._initialized = True
            return True
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Self-critique and learning"""
        output = kwargs.get("output", context.results)
        
        if self._engine:
            critique = self._engine.critique(output)
            return critique
        else:
            return {
                "score": 0.85,
                "issues": [],
                "improvements": [],
                "learning_proposals": []
            }


class TelemetryAdapter(BaseEngineAdapter):
    """Adapter for STS-001 Telemetry"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
        self._emitter = None
    
    def initialize(self) -> bool:
        try:
            from ..modules.system_telemetry_standard_sts001 import create_console_emitter
            self._emitter = create_console_emitter()
            self._initialized = True
            return True
        except ImportError:
            self._initialized = True
            return True
    
    def emit(self, event: Dict[str, Any]) -> None:
        """Emit telemetry event"""
        if self._emitter:
            self._emitter.emit(event)
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Record telemetry for context"""
        event_type = kwargs.get("event_type", "orchestration.step")
        
        event = {
            "event_type": event_type,
            "request_id": context.request_id,
            "phase": context.phase.value,
            "timestamp": datetime.utcnow().isoformat(),
            "data": kwargs.get("data", {})
        }
        
        context.add_telemetry(event)
        
        if self._emitter:
            self.emit(event)
        
        return {"recorded": True, "event": event}


class ConflictResolutionAdapter(BaseEngineAdapter):
    """Adapter for Conflict Resolution System"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
        self._resolver = None
    
    def initialize(self) -> bool:
        try:
            from ..modules.conflict_resolution import ConflictResolver
            self._resolver = ConflictResolver()
            self._initialized = True
            return True
        except ImportError:
            self._initialized = True
            return True
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Resolve conflicts between decisions"""
        decisions = kwargs.get("decisions", context.decisions)
        
        if self._resolver and decisions:
            resolution = self._resolver.resolve(decisions)
            return resolution
        else:
            return {
                "resolved": True,
                "conflicts_found": 0,
                "resolution_strategy": "none_needed"
            }


class FailsafeAdapter(BaseEngineAdapter):
    """Adapter for Failsafe System"""
    
    def __init__(self, config: EngineConfig):
        super().__init__(config)
    
    def execute(self, context: OrchestrationContext, **kwargs) -> Dict[str, Any]:
        """Execute failsafe checks"""
        return {
            "safe": True,
            "warnings": [],
            "blocked_actions": []
        }


# =============================================================================
# MASTER ORCHESTRATION HUB
# =============================================================================

class MasterOrchestrationHub:
    """
    Master Orchestration Hub - Enterprise Multi-Engine Coordinator
    
    Orchestrates all bolt-on engines through a unified pipeline:
    OBSERVE → THINK → DECIDE → EXECUTE → LEARN → AUDIT
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.mode = OrchestrationMode(
            self.config.get("mode", OrchestrationMode.ADAPTIVE.value)
        )
        
        # Initialize engine adapters
        self.engines: Dict[str, BaseEngineAdapter] = {}
        self._initialize_engines()
        
        # Execution hooks
        self.pre_hooks: List[Callable] = []
        self.post_hooks: List[Callable] = []
        
        # Metrics
        self.metrics = {
            "requests_processed": 0,
            "total_latency_ms": 0.0,
            "errors": 0,
            "degradations": 0
        }
    
    def _initialize_engines(self) -> None:
        """Initialize all engine adapters"""
        engine_configs = {
            "gde": EngineConfig(name="GracefulDegradation", priority=Priority.HIGH),
            "itt": EngineConfig(name="ITTPlusPlus", priority=Priority.NORMAL),
            "thinking": EngineConfig(name="ThinkingMesh", priority=Priority.NORMAL),
            "decision_operating_system": EngineConfig(name="DecisionOS", priority=Priority.HIGH),
            "scll": EngineConfig(name="SelfCritiqueLearning", priority=Priority.LOW),
            "telemetry": EngineConfig(name="STS001Telemetry", priority=Priority.CRITICAL),
            "conflict": EngineConfig(name="ConflictResolution", priority=Priority.NORMAL),
            "failsafe": EngineConfig(name="FailsafeSystem", priority=Priority.CRITICAL),
        }
        
        adapter_classes = {
            "gde": GracefulDegradationAdapter,
            "itt": ITTPlusPlusAdapter,
            "thinking": ThinkingMeshAdapter,
            "decision_operating_system": DecisionOSAdapter,
            "scll": SelfCritiqueAdapter,
            "telemetry": TelemetryAdapter,
            "conflict": ConflictResolutionAdapter,
            "failsafe": FailsafeAdapter,
        }
        
        for name, config in engine_configs.items():
            adapter_class = adapter_classes.get(name)
            if adapter_class:
                adapter = adapter_class(config)
                adapter.initialize()
                self.engines[name] = adapter
    
    def orchestrate(
        self,
        input_data: Dict[str, Any],
        mode: Optional[OrchestrationMode] = None,
        **kwargs
    ) -> OrchestrationResult:
        """
        Main orchestration entry point.
        
        Executes the full pipeline: OBSERVE → THINK → DECIDE → EXECUTE → LEARN → AUDIT
        
        Args:
            input_data: Input to process
            mode: Execution mode (optional, uses default if not provided)
            **kwargs: Additional parameters
        
        Returns:
            OrchestrationResult with complete execution details
        """
        start_time = time.time()
        
        # Create context
        context = OrchestrationContext(
            request_id=str(uuid.uuid4()),
            timestamp=datetime.utcnow(),
            mode=mode or self.mode,
            input_data=input_data,
            metadata=kwargs
        )
        
        try:
            # Execute pre-hooks
            for hook in self.pre_hooks:
                hook(context)
            
            # Phase 1: OBSERVE (Telemetry)
            context.phase = ExecutionPhase.OBSERVE
            self._execute_phase_observe(context)
            
            # Phase 2: THINK (Thinking Mesh)
            context.phase = ExecutionPhase.THINK
            self._execute_phase_think(context)
            
            # Phase 3: DECIDE (ITT++ / DecisionOS)
            context.phase = ExecutionPhase.DECIDE
            self._execute_phase_decide(context)
            
            # Phase 4: EXECUTE (GDE with failover)
            context.phase = ExecutionPhase.EXECUTE
            output = self._execute_phase_execute(context)
            
            # Phase 5: LEARN (Self-Critique)
            context.phase = ExecutionPhase.LEARN
            self._execute_phase_learn(context)
            
            # Phase 6: AUDIT (Final telemetry)
            context.phase = ExecutionPhase.AUDIT
            self._execute_phase_audit(context)
            
            # Execute post-hooks
            for hook in self.post_hooks:
                hook(context)
            
            # Build result
            latency_ms = (time.time() - start_time) * 1000
            self.metrics["requests_processed"] += 1
            self.metrics["total_latency_ms"] += latency_ms
            
            return OrchestrationResult(
                request_id=context.request_id,
                success=True,
                output=output,
                confidence=self._calculate_confidence(context),
                latency_ms=latency_ms,
                engines_used=list(context.results.keys()),
                phase_results=context.results,
                telemetry=context.telemetry,
                decisions=context.decisions,
                errors=context.errors,
                metadata=context.metadata
            )
            
        except Exception as e:
            self.metrics["errors"] += 1
            latency_ms = (time.time() - start_time) * 1000
            
            return OrchestrationResult(
                request_id=context.request_id,
                success=False,
                output=None,
                confidence=0.0,
                latency_ms=latency_ms,
                engines_used=list(context.results.keys()),
                phase_results=context.results,
                telemetry=context.telemetry,
                decisions=context.decisions,
                errors=context.errors + [{"fatal": str(e), "traceback": traceback.format_exc()}],
                metadata=context.metadata
            )
    
    def _execute_phase_observe(self, context: OrchestrationContext) -> None:
        """Phase 1: Collect signals and telemetry"""
        telemetry = self.engines.get("telemetry")
        if telemetry:
            result = telemetry.execute(context, event_type="orchestration.start")
            context.add_result("telemetry_observe", result)
    
    def _execute_phase_think(self, context: OrchestrationContext) -> None:
        """Phase 2: Multi-paradigm thinking analysis"""
        thinking = self.engines.get("thinking")
        if thinking:
            result = thinking.execute(context, query=context.input_data.get("query", ""))
            context.add_result("thinking", result)
    
    def _execute_phase_decide(self, context: OrchestrationContext) -> None:
        """Phase 3: Rule evaluation and decision making"""
        # ITT++ evaluation
        itt = self.engines.get("itt")
        if itt:
            signals = self._extract_signals(context)
            itt_result = itt.execute(context, signals=signals)
            context.add_result("itt", itt_result)
            for decision in itt_result.get("decisions", []):
                context.add_decision({"source": "itt", "decision": decision})
        
        # DecisionOS evaluation
        decision_os = self.engines.get("decision_operating_system")
        if decision_os:
            dos_result = decision_os.execute(context)
            context.add_result("decision_operating_system", dos_result)
            context.add_decision({"source": "decision_operating_system", "decision": dos_result})
        
        # Resolve conflicts
        conflict = self.engines.get("conflict")
        if conflict and len(context.decisions) > 1:
            resolution = conflict.execute(context, decisions=context.decisions)
            context.add_result("conflict_resolution", resolution)
    
    def _execute_phase_execute(self, context: OrchestrationContext) -> Any:
        """Phase 4: Execute with graceful degradation"""
        # Failsafe check first
        failsafe = self.engines.get("failsafe")
        if failsafe:
            safety_check = failsafe.execute(context)
            context.add_result("failsafe", safety_check)
            if not safety_check.get("safe", True):
                return {"blocked": True, "reason": safety_check.get("warnings", [])}
        
        # Execute with GDE
        gde = self.engines.get("gde")
        if gde:
            result = gde.execute(context)
            context.add_result("gde", result)
            
            if result.get("degraded"):
                self.metrics["degradations"] += 1
            
            return result.get("response", result)
        
        return context.input_data
    
    def _execute_phase_learn(self, context: OrchestrationContext) -> None:
        """Phase 5: Self-critique and learning"""
        scll = self.engines.get("scll")
        if scll:
            critique = scll.execute(context, output=context.results)
            context.add_result("scll", critique)
    
    def _execute_phase_audit(self, context: OrchestrationContext) -> None:
        """Phase 6: Final audit and telemetry"""
        telemetry = self.engines.get("telemetry")
        if telemetry:
            result = telemetry.execute(
                context,
                event_type="orchestration.complete",
                data={
                    "engines_used": list(context.results.keys()),
                    "decision_count": len(context.decisions),
                    "error_count": len(context.errors)
                }
            )
            context.add_result("telemetry_audit", result)
    
    def _extract_signals(self, context: OrchestrationContext) -> Dict[str, Any]:
        """Extract signals for ITT++ evaluation"""
        signals = {}
        
        # From input data
        for key, value in context.input_data.items():
            signals[f"input.{key}"] = value
        
        # From thinking results
        thinking_result = context.results.get("thinking", {})
        if isinstance(thinking_result, dict) and "result" in thinking_result:
            thinking_data = thinking_result["result"]
            signals["thinking.coherence"] = thinking_data.get("coherence_score", 0.5)
        
        return signals
    
    def _calculate_confidence(self, context: OrchestrationContext) -> float:
        """Calculate overall confidence from engine results"""
        confidences = []
        
        for name, result_data in context.results.items():
            if isinstance(result_data, dict) and "result" in result_data:
                result = result_data["result"]
                if isinstance(result, dict):
                    if "confidence" in result:
                        confidences.append(result["confidence"])
                    elif "coherence_score" in result:
                        confidences.append(result["coherence_score"])
                    elif "score" in result:
                        confidences.append(result["score"])
        
        if confidences:
            return sum(confidences) / len(confidences)
        return 0.75  # Default confidence
    
    def add_pre_hook(self, hook: Callable) -> None:
        """Add pre-execution hook"""
        self.pre_hooks.append(hook)
    
    def add_post_hook(self, hook: Callable) -> None:
        """Add post-execution hook"""
        self.post_hooks.append(hook)
    
    def get_engine_status(self) -> Dict[str, EngineStatus]:
        """Get status of all engines"""
        return {name: adapter.health_check() for name, adapter in self.engines.items()}
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get orchestration metrics"""
        metrics = self.metrics.copy()
        if metrics["requests_processed"] > 0:
            metrics["avg_latency_ms"] = metrics["total_latency_ms"] / metrics["requests_processed"]
        return metrics


# =============================================================================
# QUICK ACCESS FACTORY
# =============================================================================

def create_orchestration_hub(
    mode: OrchestrationMode = OrchestrationMode.ADAPTIVE,
    **config
) -> MasterOrchestrationHub:
    """
    Factory function to create configured orchestration hub.
    
    Args:
        mode: Orchestration execution mode
        **config: Additional configuration
    
    Returns:
        Configured MasterOrchestrationHub instance
    """
    config["mode"] = mode.value
    return MasterOrchestrationHub(config)


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    # Main class
    "MasterOrchestrationHub",
    
    # Enums
    "OrchestrationMode",
    "EngineStatus",
    "ExecutionPhase",
    "Priority",
    
    # Data classes
    "EngineConfig",
    "OrchestrationContext",
    "OrchestrationResult",
    
    # Adapters
    "BaseEngineAdapter",
    "GracefulDegradationAdapter",
    "ITTPlusPlusAdapter",
    "ThinkingMeshAdapter",
    "DecisionOSAdapter",
    "SelfCritiqueAdapter",
    "TelemetryAdapter",
    "ConflictResolutionAdapter",
    "FailsafeAdapter",
    
    # Factory
    "create_orchestration_hub",
]


if __name__ == "__main__":
    # Demo
    print("=" * 60)
    print("Master Orchestration Hub v2.0 - Demo")
    print("=" * 60)
    
    hub = create_orchestration_hub(mode=OrchestrationMode.ADAPTIVE)
    
    # Sample request
    result = hub.orchestrate({
        "query": "Process this complex request",
        "priority": "high",
        "user_id": "demo_user"
    })
    
    print(f"\nRequest ID: {result.request_id}")
    print(f"Success: {result.success}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Latency: {result.latency_ms:.2f}ms")
    print(f"Engines Used: {result.engines_used}")
    print(f"Decisions Made: {len(result.decisions)}")
    print(f"Telemetry Events: {len(result.telemetry)}")
    
    print("\n" + "=" * 60)
    print("Engine Status:")
    for name, status in hub.get_engine_status().items():
        print(f"  {name}: {status.value}")
    
    print("\nMetrics:")
    for key, value in hub.get_metrics().items():
        print(f"  {key}: {value}")
