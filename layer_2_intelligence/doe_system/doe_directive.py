"""
DOE Directive Parser & Builder
===============================

Parses natural language queries into structured DOE (Directive-Orchestrative-Executive)
mission specifications with constraints, module selection, and success criteria.

Integrates with:
- production_llm_logic_service.py (intent classification)
- reasoning_strategies.py (reasoning mode selection)
- multi_agent_coordinator.py (agent selection)
- core/ethic_router.py (Big Seven engine selection)

Usage:
    directive = await DOEDirective.from_query(
        query="Analyze this propaganda campaign for bias and manipulation",
        context={"source": "social_media", "urgency": "high"}
    )
    
    validation_errors = directive.validate()
    if not validation_errors:
        orchestration_plan = DOEOrchestrationPlan.from_directive(directive)
"""

import asyncio
import logging
import json
import uuid
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
import sys
import re

# Add modules path
modules_path = Path(__file__).parent.parent / "modules"
sys.path.insert(0, str(modules_path))

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS & TYPES
# ============================================================================

class ReasoningStrategy(Enum):
    """Available reasoning strategies (from reasoning_strategies.py)"""
    CHAIN_OF_THOUGHT = "chain_of_thought"
    CAUSAL = "causal"
    TEMPORAL = "temporal"
    GAME_THEORY = "game_theory"
    FORENSIC = "forensic"
    MULTI_AGENT = "multi_agent"
    NETWORK_FORENSICS = "network_forensics"
    TEMPORAL_GRAPH = "temporal_graph"
    OSINT_INTELLIGENCE = "osint_intelligence"
    VISUAL_INTELLIGENCE = "visual_intelligence"


class AgentRole(Enum):
    """7-agent system roles (from multi_agent_coordinator.py)"""
    EVIDENCE_COLLECTOR = "evidence_collector"
    PATTERN_DETECTOR = "pattern_detector"
    TIMELINE_ANALYST = "timeline_analyst"
    TECHNICAL_ANALYST = "technical_analyst"
    LEGAL_ADVISOR = "legal_advisor"
    CASE_SYNTHESIZER = "case_synthesizer"
    INTELLIGENCE_COLLECTOR = "intelligence_collector"


class AnalyticalEngine(Enum):
    """Big Seven analytical engines (from ethic_router.py)"""
    ESA = "esa"                      # Ethics System Audit
    NPRS = "nprs"                    # Narrative Plausibility Rating System
    POLITIGON = "politigon"          # Ideological Topology Engine
    FALLAXCORE = "fallaxcore"        # Logical Fallacy Detection
    DARKPSYCH = "darkpsych"          # Dark Psychology Detection
    BIASCORE = "biascore"            # Unified Bias Detection
    ASPI = "aspi"                    # Automated Source Prioritization


class AnalysisModule(Enum):
    """Extended analysis modules beyond Big Seven"""
    # Analysis modules
    ANOMALY_DETECTION = "anomaly_detection"
    TEMPORAL_NARRATIVE = "temporal_narrative"
    EXPLAINABILITY = "explainability"
    GRAPH_THEORY = "graph_theory"
    PROBABILITY_THEORY = "probability_theory"
    BAYESIAN_INFERENCE = "bayesian_inference"
    INFORMATION_THEORY = "information_theory"
    STATISTICAL_INFERENCE = "statistical_inference"
    DIMENSIONALITY_REDUCTION = "dimensionality_reduction"
    NARRATIVE_DRIFT = "narrative_drift"
    CROSS_SOURCE_VERIFICATION = "cross_source_verification"
    COORDINATED_BEHAVIOR = "coordinated_behavior"
    SEMANTIC_CONTRADICTION = "semantic_contradiction"
    CHAINMESH_DATA = "chainmesh_data"
    CHAINMESH_NLP = "chainmesh_nlp"
    CHAINMESH_STATISTICAL = "chainmesh_statistical"


class KnowledgeModule(Enum):
    """Knowledge and graph modules"""
    KNOWLEDGE_GRAPH = "knowledge_graph"
    TEMPORAL_KNOWLEDGE_GRAPH = "temporal_knowledge_graph"
    KNOWLEDGE_REPRESENTATION = "knowledge_representation"
    SEMANTIC_CACHE = "semantic_cache"


class RAGModule(Enum):
    """RAG and retrieval modules"""
    RAG_SYSTEM = "rag_system"
    ADAPTIVE_RETRIEVAL = "adaptive_retrieval"
    RAG_EVALUATION = "rag_evaluation"
    QUERY_UNDERSTANDING = "query_understanding"
    QUERY_DECOMPOSITION = "query_decomposition"
    DOCUMENT_UNDERSTANDING = "document_understanding"
    PDFRAG = "pdfrag"


class LLMLogicModule(Enum):
    """LLM logic and processing modules"""
    PRODUCTION_LLM = "production_llm"
    ADVANCED_REASONING = "advanced_reasoning"
    ADVANCED_MEMORY = "advanced_memory"
    CONTEXT_MANAGER = "context_manager"
    CONVERSATION_MEMORY = "conversation_memory"
    PROMPT_ENGINEERING = "prompt_engineering"
    RESPONSE_GENERATION = "response_generation"
    REFLECTION_REFINEMENT = "reflection_refinement"
    SELF_CONSISTENCY = "self_consistency"
    QUALITY_VALIDATOR = "quality_validator"
    LLM_EVALUATOR = "llm_evaluator"


class SafetyModule(Enum):
    """Safety and compliance modules"""
    SAFETY_ALIGNMENT = "safety_alignment"
    GUARDRAILS = "guardrails"
    COMPLIANCE = "compliance"
    GROUNDING_VERIFICATION = "grounding_verification"


class OptimizationModule(Enum):
    """Optimization and performance modules"""
    COST_OPTIMIZATION = "cost_optimization"
    INFERENCE_OPTIMIZATION = "inference_optimization"
    WORKFLOW_OPTIMIZER = "workflow_optimizer"
    ERROR_RECOVERY = "error_recovery"
    PRODUCTION_MONITOR = "production_monitor"
    MODEL_COMPRESSION = "model_compression"


class LearningModule(Enum):
    """Learning and meta-learning modules"""
    META_LEARNING = "meta_learning"
    REINFORCEMENT_LEARNING = "reinforcement_learning"
    SELF_IMPROVEMENT = "self_improvement"
    LEARNING_THEORY = "learning_theory"


class DataModule(Enum):
    """Data processing and pipeline modules"""
    DATA_PIPELINE = "data_pipeline"
    DATA_QUALITY = "data_quality"
    EMBEDDING_MANAGER = "embedding_manager"
    CLUSTERING = "clustering"


class SpecializedModule(Enum):
    """Specialized utility modules"""
    CALLBACK_EVENTS = "callback_events"
    STATE_MACHINE = "state_machine"
    OBSERVABILITY = "observability"
    STRATEGIC_PLANNING = "strategic_planning"
    UNIFIED_MODEL_ROUTER = "unified_model_router"
    STRUCTURED_QUERY = "structured_query"
    MULTIMODAL_INTEGRATION = "multimodal_integration"
    MODEL_MANAGER = "model_manager"
    UNIFIED_ORCHESTRATION = "unified_orchestration"


# Phase 2: Extended Module Categories (14 new categories)
class ComputerVisionModule(Enum):
    """ComputerVisionModule types"""
    FEATURE_DETECTOR = "feature_detector"
    IMAGE_PROCESSOR = "image_processor"
    OBJECT_DETECTOR = "object_detector"
    PSP = "psp"
    TEMPLATE_MATCHER = "template_matcher"
    VISUAL_ANALYZER = "visual_analyzer"


class CulturaxisModule(Enum):
    """CulturaxisModule types - Cultural forensics and narrative fallacy detection"""
    CULTURAXIS_CORE = "culturaxis_core"


class DataScienceModule(Enum):
    """DataScienceModule types"""
    ARRAY_OPS = "array_ops"
    DATAFRAME_OPS = "dataframe_ops"
    DATA_PREPROCESSING = "data_preprocessing"
    DATA_SCIENCE_WORKFLOW = "data_science_workflow"


class DeepLearningModule(Enum):
    """DeepLearningModule types"""
    ARCHITECTURE_OPTIMIZER = "architecture_optimizer"
    CNN_BUILDER = "cnn_builder"
    DENSE_NETWORK = "dense_network"
    RNN_BUILDER = "rnn_builder"
    TRANSFER_LEARNING = "transfer_learning"


class DeploymentModule(Enum):
    """DeploymentModule types"""
    MODEL_MONITOR = "model_monitor"


class EthicsModule(Enum):
    """EthicsModule types"""
    ESA_ENGINE = "esa_engine"
    RELIGIOUS_ENTITY_SCORER = "religious_entity_scorer"


class ESAAnalysisMode(Enum):
    """ESA 5.0 analysis modes for DOE routing"""
    COMPREHENSIVE = "comprehensive"      # All phases A+B+C+D+E
    # Phase D: Systemic & Temporal
    SYSTEMIC = "systemic"               # Systemic ethics analysis
    TEMPORAL = "temporal"               # Temporal & causal chains
    MORAL_LUCK = "moral_luck"           # Moral luck & counterfactuals
    # Phase E: Critical Context
    POWER = "power"                     # Power dynamics
    IDEOLOGY = "ideology"               # Ideological ethics
    CULTURE = "culture"                 # Cross-cultural ethics
    EMOTION = "emotion"                 # Emotional ethics
    LEGAL = "legal"                     # Legal-ethical fusion
    NEGOTIATION = "negotiation"         # Multi-agent negotiation
    AI_ETHICS = "ai_ethics"             # AI & synthetic agent ethics


class ForensicsModule(Enum):
    """ForensicsModule types"""
    ADVERSARIAL_DETECTION = "adversarial_detection"
    BALLISTICS_EXAMINATION = "ballistics_examination"
    CHAIN_OF_CUSTODY = "chain_of_custody"
    EVIDENCE_PROVENANCE = "evidence_provenance"
    EVIDENCE_TAMPER_SIMULATION = "evidence_tamper_simulation"
    EVIDENTIARY_COMPLIANCE = "evidentiary_compliance"
    FORENSIC_AGENT_SYSTEM = "forensic_agent_system"
    FORENSIC_ARCHIVAL = "forensic_archival"
    FORENSIC_EVIDENCE = "forensic_evidence"
    FORENSIC_GRAPH = "forensic_graph"
    FORENSIC_INTELLIGENCE_SYNTHESIS = "forensic_intelligence_synthesis"
    FORENSIC_REPORT_GENERATOR = "forensic_report_generator"
    FORENSIC_SIMULATION_ENVIRONMENT = "forensic_simulation_environment"
    FORENSIC_TESTING = "forensic_testing"
    FORENSIC_VALIDATION = "forensic_validation"
    FORENSIC_WORKFLOW_ORCHESTRATOR = "forensic_workflow_orchestrator"
    MEDIA_FORENSICS = "media_forensics"
    MODEL_FORENSICS = "model_forensics"
    OSINT_FORENSIC_FUSION = "osint_forensic_fusion"
    SENSOR_SIGNATURE = "sensor_signature"
    TEMPORAL_FORENSIC_REASONING = "temporal_forensic_reasoning"
    TRACE_EVIDENCE = "trace_evidence"
    TRAINING = "training"
    ZERO_TRUST_FORENSIC_ACCESS = "zero_trust_forensic_access"


class GeopoliticsModule(Enum):
    """GeopoliticsModule types"""
    GEOPOLITICAL_RULE_ENGINE = "geopolitical_rule_engine"
    GEOPOLITICAL_SYSTEM_CATALOG = "geopolitical_system_catalog"
    STRATEGIC_POLICY_SIMULATOR = "strategic_policy_simulator"


class NarrativeModule(Enum):
    """NarrativeModule types"""
    ENTROPY_CALCULATOR = "entropy_calculator"
    FALLACY_DETECTOR = "fallacy_detector"
    GSPI_CALCULATOR = "gspi_calculator"
    NPRS_ENGINE = "nprs_engine"
    POSE_ANALYZER = "pose_analyzer"
    TEMPORAL_NARRATIVE = "temporal_narrative"


class NeuralModule(Enum):
    """NeuralModule types"""
    NEURAL_BUILDER = "neural_builder"


class NLPModule(Enum):
    """NLPModule types"""
    FEATURE_EXTRACTOR = "feature_extractor"
    SENTIMENT_ANALYZER = "sentiment_analyzer"
    TEXT_PREPROCESSOR = "text_preprocessor"
    TOKENIZER = "tokenizer"
    WORD_EMBEDDINGS = "word_embeddings"


class ReinforcementLearningModule(Enum):
    """ReinforcementLearningModule types"""
    ADAPTIVE_LEARNING = "adaptive_learning"
    ENVIRONMENT_SIMULATOR = "environment_simulator"
    POLICY_OPTIMIZER = "policy_optimizer"
    Q_LEARNING_AGENT = "q_learning_agent"
    REWARD_ENGINE = "reward_engine"


class CoreModule(Enum):
    """CoreModule types"""
    ALERTING = "alerting"
    ATTACK_SIMULATION = "attack_simulation"
    CONTINUOUS_TIME_DYNAMIC_TOPIC_MODELING = "continuous_time_dynamic_topic_modeling"
    DATA_INGESTION = "data_ingestion"
    DEEP_LEARNING = "deep_learning"
    DYNAMIC_NARRATIVE_TRACKING = "dynamic_narrative_tracking"
    DYNAMIC_TOPIC_MODELING = "dynamic_topic_modeling"
    FORENSIC_ANALYSIS = "forensic_analysis"
    GRAPH_NEURAL_NETWORK = "graph_neural_network"
    HAWKES_PROCESS_MODELING = "hawkes_process_modeling"
    INTRUSION_DETECTION = "intrusion_detection"
    MACHINE_LEARNING = "machine_learning"
    MARKED_POISSON_PROCESS_MODELING = "marked_poisson_process_modeling"
    MULTIVARIATE_HAWKES_PROCESS_MODELING = "multivariate_hawkes_process_modeling"
    NLP = "nlp"
    NETWORK_SCIENCE = "network_science"
    NEURAL_NETWORK = "neural_network"
    POISSON_PROCESS_MODELING = "poisson_process_modeling"
    REPORTING = "reporting"
    TEMPORAL_TOPIC_MODELING = "temporal_topic_modeling"
    ULTIMATE_FORENSIC_COGNITIVE_DISSONANCE = "ultimate_forensic_cognitive_dissonance"
    VISUALIZATION = "visualization"


class TemporalModule(Enum):
    """TemporalModule types"""
    TIME_SERIES_ENGINE = "time_series_engine"


class VisualizationModule(Enum):
    """VisualizationModule types"""
    D3_VISUALIZATION = "d3_visualization"
    DYNAMIC_VISUALIZER = "dynamic_visualizer"
    PLOT_ENGINE = "plot_engine"
    SVG_MAPS = "svg_maps"
    SEABORN_PLOTS = "seaborn_plots"


class InvestigationType(Enum):
    """Investigation type classification"""
    PROPAGANDA_ANALYSIS = "propaganda_analysis"
    BIAS_DETECTION = "bias_detection"
    FACT_CHECK = "fact_check"
    NARRATIVE_FORENSICS = "narrative_forensics"
    SOURCE_CREDIBILITY = "source_credibility"
    CONTRADICTION_ANALYSIS = "contradiction_analysis"
    MANIPULATION_DETECTION = "manipulation_detection"
    COMPREHENSIVE = "comprehensive"


class PriorityLevel(Enum):
    """Investigation priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class SafetyConstraint:
    """Safety and ethical constraints for DOE investigation"""
    constraint_type: str              # "pii_detection", "compliance", "rate_limit", etc.
    threshold: float                  # Numeric threshold (0.0-1.0)
    action: str                       # "block", "warn", "flag"
    description: str


@dataclass
class SuccessCriteria:
    """Success criteria for DOE investigation"""
    min_confidence: float = 0.7       # Minimum confidence score (0.0-1.0)
    min_evidence_count: int = 3       # Minimum evidence pieces required
    max_contradictions: int = 2       # Maximum contradictions allowed
    required_consensus: float = 0.6   # Required agent consensus (0.0-1.0)
    max_runtime_seconds: int = 300    # Maximum execution time


@dataclass
class DOEDirective:
    """
    Complete DOE Directive specification
    
    Parses natural language queries into structured mission specs with:
    - Investigation goals and constraints
    - Module/engine/agent selection
    - Reasoning strategies
    - Success criteria
    - Execution parameters
    """
    
    # Core identification
    directive_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    
    # Mission specification
    mission: str = ""                 # User's investigation goal
    query: str = ""                   # Original query text
    investigation_type: InvestigationType = InvestigationType.COMPREHENSIVE
    priority: PriorityLevel = PriorityLevel.MEDIUM
    
    # Context
    context: Dict[str, Any] = field(default_factory=dict)
    target: Optional[str] = None      # Target entity/narrative
    source_type: Optional[str] = None # "social_media", "news", "document", etc.
    
    # Module selection - Big Seven (original)
    required_engines: List[AnalyticalEngine] = field(default_factory=list)
    reasoning_modes: List[ReasoningStrategy] = field(default_factory=list)
    agents: List[AgentRole] = field(default_factory=list)
    
    # Extended module selection (NEW - all 89 modules)
    analysis_modules: List[AnalysisModule] = field(default_factory=list)
    knowledge_modules: List[KnowledgeModule] = field(default_factory=list)
    rag_modules: List[RAGModule] = field(default_factory=list)
    llm_logic_modules: List[LLMLogicModule] = field(default_factory=list)
    safety_modules: List[SafetyModule] = field(default_factory=list)
    optimization_modules: List[OptimizationModule] = field(default_factory=list)
    learning_modules: List[LearningModule] = field(default_factory=list)
    data_modules: List[DataModule] = field(default_factory=list)
    specialized_modules: List[SpecializedModule] = field(default_factory=list)
    
    # Phase 2: Extended module categories (15 new categories - 243 total modules)
    computer_vision_modules: List[ComputerVisionModule] = field(default_factory=list)
    culturaxis_modules: List[CulturaxisModule] = field(default_factory=list)
    data_science_modules: List[DataScienceModule] = field(default_factory=list)
    deep_learning_modules: List[DeepLearningModule] = field(default_factory=list)
    deployment_modules: List[DeploymentModule] = field(default_factory=list)
    ethics_modules: List[EthicsModule] = field(default_factory=list)
    forensics_modules: List[ForensicsModule] = field(default_factory=list)
    geopolitics_modules: List[GeopoliticsModule] = field(default_factory=list)
    narrative_modules: List[NarrativeModule] = field(default_factory=list)
    neural_modules: List[NeuralModule] = field(default_factory=list)
    nlp_modules: List[NLPModule] = field(default_factory=list)
    reinforcement_learning_modules: List[ReinforcementLearningModule] = field(default_factory=list)
    core_modules: List[CoreModule] = field(default_factory=list)
    temporal_modules: List[TemporalModule] = field(default_factory=list)
    visualization_modules: List[VisualizationModule] = field(default_factory=list)
    
    # Execution parameters
    enable_streaming: bool = True
    enable_multi_agent: bool = True
    enable_rag: bool = True
    max_iterations: int = 1           # Number of investigation cycles
    
    # Constraints & criteria
    safety_constraints: List[SafetyConstraint] = field(default_factory=list)
    success_criteria: SuccessCriteria = field(default_factory=SuccessCriteria)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dict"""
        return {
            "directive_id": self.directive_id,
            "created_at": self.created_at.isoformat(),
            "mission": self.mission,
            "query": self.query,
            "investigation_type": self.investigation_type.value,
            "priority": self.priority.value,
            "context": self.context,
            "target": self.target,
            "source_type": self.source_type,
            # Original modules
            "required_engines": [e.value for e in self.required_engines],
            "reasoning_modes": [r.value for r in self.reasoning_modes],
            "agents": [a.value for a in self.agents],
            # Extended modules (NEW)
            "analysis_modules": [m.value for m in self.analysis_modules],
            "knowledge_modules": [m.value for m in self.knowledge_modules],
            "rag_modules": [m.value for m in self.rag_modules],
            "llm_logic_modules": [m.value for m in self.llm_logic_modules],
            "safety_modules": [m.value for m in self.safety_modules],
            "optimization_modules": [m.value for m in self.optimization_modules],
            "learning_modules": [m.value for m in self.learning_modules],
            "data_modules": [m.value for m in self.data_modules],
            "specialized_modules": [m.value for m in self.specialized_modules],
            # Phase 2 modules (15 new categories)
            "computer_vision_modules": [m.value for m in self.computer_vision_modules],
            "culturaxis_modules": [m.value for m in self.culturaxis_modules],
            "data_science_modules": [m.value for m in self.data_science_modules],
            "deep_learning_modules": [m.value for m in self.deep_learning_modules],
            "deployment_modules": [m.value for m in self.deployment_modules],
            "ethics_modules": [m.value for m in self.ethics_modules],
            "forensics_modules": [m.value for m in self.forensics_modules],
            "geopolitics_modules": [m.value for m in self.geopolitics_modules],
            "narrative_modules": [m.value for m in self.narrative_modules],
            "neural_modules": [m.value for m in self.neural_modules],
            "nlp_modules": [m.value for m in self.nlp_modules],
            "reinforcement_learning_modules": [m.value for m in self.reinforcement_learning_modules],
            "core_modules": [m.value for m in self.core_modules],
            "temporal_modules": [m.value for m in self.temporal_modules],
            "visualization_modules": [m.value for m in self.visualization_modules],
            # Execution params
            "enable_streaming": self.enable_streaming,
            "enable_multi_agent": self.enable_multi_agent,
            "enable_rag": self.enable_rag,
            "max_iterations": self.max_iterations,
            "safety_constraints": [asdict(sc) for sc in self.safety_constraints],
            "success_criteria": asdict(self.success_criteria),
            "metadata": self.metadata
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=indent)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DOEDirective':
        """Load from dict"""
        directive = cls()
        directive.directive_id = data.get("directive_id", str(uuid.uuid4()))
        directive.created_at = datetime.fromisoformat(data.get("created_at", datetime.now().isoformat()))
        directive.mission = data.get("mission", "")
        directive.query = data.get("query", "")
        directive.investigation_type = InvestigationType(data.get("investigation_type", "comprehensive"))
        directive.priority = PriorityLevel(data.get("priority", "medium"))
        directive.context = data.get("context", {})
        directive.target = data.get("target")
        directive.source_type = data.get("source_type")
        # Original modules
        directive.required_engines = [AnalyticalEngine(e) for e in data.get("required_engines", [])]
        directive.reasoning_modes = [ReasoningStrategy(r) for r in data.get("reasoning_modes", [])]
        directive.agents = [AgentRole(a) for a in data.get("agents", [])]
        # Extended modules (NEW)
        directive.analysis_modules = [AnalysisModule(m) for m in data.get("analysis_modules", [])]
        directive.knowledge_modules = [KnowledgeModule(m) for m in data.get("knowledge_modules", [])]
        directive.rag_modules = [RAGModule(m) for m in data.get("rag_modules", [])]
        directive.llm_logic_modules = [LLMLogicModule(m) for m in data.get("llm_logic_modules", [])]
        directive.safety_modules = [SafetyModule(m) for m in data.get("safety_modules", [])]
        directive.optimization_modules = [OptimizationModule(m) for m in data.get("optimization_modules", [])]
        directive.learning_modules = [LearningModule(m) for m in data.get("learning_modules", [])]
        directive.data_modules = [DataModule(m) for m in data.get("data_modules", [])]
        directive.specialized_modules = [SpecializedModule(m) for m in data.get("specialized_modules", [])]
        # Phase 2 modules (15 new categories)
        directive.computer_vision_modules = [ComputerVisionModule(m) for m in data.get("computer_vision_modules", [])]
        directive.culturaxis_modules = [CulturaxisModule(m) for m in data.get("culturaxis_modules", [])]
        directive.data_science_modules = [DataScienceModule(m) for m in data.get("data_science_modules", [])]
        directive.deep_learning_modules = [DeepLearningModule(m) for m in data.get("deep_learning_modules", [])]
        directive.deployment_modules = [DeploymentModule(m) for m in data.get("deployment_modules", [])]
        directive.ethics_modules = [EthicsModule(m) for m in data.get("ethics_modules", [])]
        directive.forensics_modules = [ForensicsModule(m) for m in data.get("forensics_modules", [])]
        directive.geopolitics_modules = [GeopoliticsModule(m) for m in data.get("geopolitics_modules", [])]
        directive.narrative_modules = [NarrativeModule(m) for m in data.get("narrative_modules", [])]
        directive.neural_modules = [NeuralModule(m) for m in data.get("neural_modules", [])]
        directive.nlp_modules = [NLPModule(m) for m in data.get("nlp_modules", [])]
        directive.reinforcement_learning_modules = [ReinforcementLearningModule(m) for m in data.get("reinforcement_learning_modules", [])]
        directive.core_modules = [CoreModule(m) for m in data.get("core_modules", [])]
        directive.temporal_modules = [TemporalModule(m) for m in data.get("temporal_modules", [])]
        directive.visualization_modules = [VisualizationModule(m) for m in data.get("visualization_modules", [])]
        # Execution params
        directive.enable_streaming = data.get("enable_streaming", True)
        directive.enable_multi_agent = data.get("enable_multi_agent", True)
        directive.enable_rag = data.get("enable_rag", True)
        directive.max_iterations = data.get("max_iterations", 1)
        directive.safety_constraints = [
            SafetyConstraint(**sc) for sc in data.get("safety_constraints", [])
        ]
        directive.success_criteria = SuccessCriteria(**data.get("success_criteria", {}))
        directive.metadata = data.get("metadata", {})
        return directive
    
    @classmethod
    async def from_query(
        cls,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        use_llm_classification: bool = True
    ) -> 'DOEDirective':
        """
        Parse natural language query into DOE directive
        
        Uses:
        - Keyword matching for investigation type
        - LLM intent classification (optional)
        - Heuristics for engine/agent selection
        
        Args:
            query: Natural language investigation query
            context: Additional context (source_type, urgency, etc.)
            use_llm_classification: Use LLM for intent classification
            
        Returns:
            DOEDirective with populated fields
        """
        directive = cls()
        directive.query = query
        directive.context = context or {}
        
        # Extract mission (cleaned query)
        directive.mission = query.strip()
        
        # Classify investigation type
        directive.investigation_type = cls._classify_investigation_type(query)
        
        # Extract target if mentioned
        directive.target = cls._extract_target(query)
        
        # Determine source type from context or query
        directive.source_type = context.get("source_type") if context else None
        if not directive.source_type:
            directive.source_type = cls._infer_source_type(query)
        
        # Determine priority
        directive.priority = cls._determine_priority(query, context)
        
        # Select required engines based on investigation type
        directive.required_engines = cls._select_engines(directive.investigation_type, query)
        
        # Select reasoning modes
        directive.reasoning_modes = cls._select_reasoning_modes(directive.investigation_type, query)
        
        # Select agents
        directive.agents = cls._select_agents(directive.investigation_type, query)
        
        # Auto-detect culturaxis modules based on keywords
        directive.culturaxis_modules = cls._select_culturaxis_modules(directive.investigation_type, query)
        
        # Add safety constraints
        directive.safety_constraints = cls._default_safety_constraints()
        
        # Set success criteria based on priority
        directive.success_criteria = cls._success_criteria_for_priority(directive.priority)
        
        # Optional: Use LLM for intent classification
        if use_llm_classification:
            try:
                await directive._enhance_with_llm_classification()
            except Exception as e:
                logger.warning(f"LLM classification failed: {e}")
        
        logger.info(f"Created DOE directive: {directive.investigation_type.value} with {len(directive.required_engines)} engines, culturaxis={len(directive.culturaxis_modules) > 0}")
        
        return directive
    
    @staticmethod
    def _classify_investigation_type(query: str) -> InvestigationType:
        """Classify investigation type from query keywords"""
        query_lower = query.lower()
        
        # Keyword mapping
        type_keywords = {
            InvestigationType.PROPAGANDA_ANALYSIS: ["propaganda", "disinformation", "misinformation", "fake news"],
            InvestigationType.BIAS_DETECTION: ["bias", "partisan", "slant", "framing"],
            InvestigationType.FACT_CHECK: ["fact check", "verify", "validate", "true", "false"],
            InvestigationType.NARRATIVE_FORENSICS: ["narrative", "story", "campaign", "coordinated"],
            InvestigationType.SOURCE_CREDIBILITY: ["source", "credibility", "reliable", "trustworthy"],
            InvestigationType.CONTRADICTION_ANALYSIS: ["contradiction", "inconsistent", "flip-flop"],
            InvestigationType.MANIPULATION_DETECTION: ["manipulation", "exploit", "deceive", "gaslight"],
        }
        
        # Score each type
        scores = {}
        for inv_type, keywords in type_keywords.items():
            score = sum(1 for kw in keywords if kw in query_lower)
            if score > 0:
                scores[inv_type] = score
        
        # Return highest scoring type, default to COMPREHENSIVE
        if scores:
            return max(scores, key=scores.get)
        return InvestigationType.COMPREHENSIVE
    
    @staticmethod
    def _extract_target(query: str) -> Optional[str]:
        """Extract target entity/narrative from query"""
        # Look for quoted strings as targets
        quoted = re.findall(r'"([^"]+)"', query)
        if quoted:
            return quoted[0]
        
        # Look for "about X" or "regarding X"
        about_match = re.search(r'\b(?:about|regarding|concerning)\s+([A-Z][^,.]+)', query)
        if about_match:
            return about_match.group(1).strip()
        
        return None
    
    @staticmethod
    def _infer_source_type(query: str) -> Optional[str]:
        """Infer source type from query"""
        query_lower = query.lower()
        
        if any(kw in query_lower for kw in ["twitter", "tweet", "social media", "facebook", "instagram"]):
            return "social_media"
        elif any(kw in query_lower for kw in ["news", "article", "report", "media"]):
            return "news"
        elif any(kw in query_lower for kw in ["document", "pdf", "paper", "study"]):
            return "document"
        elif any(kw in query_lower for kw in ["video", "youtube", "visual"]):
            return "video"
        
        return None
    
    @staticmethod
    def _determine_priority(query: str, context: Optional[Dict]) -> PriorityLevel:
        """Determine investigation priority"""
        query_lower = query.lower()
        
        # Check context first
        if context and "urgency" in context:
            urgency_map = {
                "critical": PriorityLevel.CRITICAL,
                "high": PriorityLevel.HIGH,
                "medium": PriorityLevel.MEDIUM,
                "low": PriorityLevel.LOW
            }
            return urgency_map.get(context["urgency"], PriorityLevel.MEDIUM)
        
        # Check query for urgency indicators
        if any(kw in query_lower for kw in ["urgent", "immediate", "emergency", "critical"]):
            return PriorityLevel.CRITICAL
        elif any(kw in query_lower for kw in ["important", "serious", "significant"]):
            return PriorityLevel.HIGH
        elif any(kw in query_lower for kw in ["routine", "standard", "regular"]):
            return PriorityLevel.LOW
        
        return PriorityLevel.MEDIUM
    
    @staticmethod
    def _select_engines(inv_type: InvestigationType, query: str) -> List[AnalyticalEngine]:
        """Select analytical engines based on investigation type"""
        # Base engine sets per investigation type
        engine_map = {
            InvestigationType.PROPAGANDA_ANALYSIS: [
                AnalyticalEngine.NPRS,
                AnalyticalEngine.FALLAXCORE,
                AnalyticalEngine.BIASCORE,
                AnalyticalEngine.DARKPSYCH
            ],
            InvestigationType.BIAS_DETECTION: [
                AnalyticalEngine.BIASCORE,
                AnalyticalEngine.ESA,
                AnalyticalEngine.NPRS,
                AnalyticalEngine.POLITIGON
            ],
            InvestigationType.FACT_CHECK: [
                AnalyticalEngine.NPRS,
                AnalyticalEngine.ASPI,
                AnalyticalEngine.FALLAXCORE
            ],
            InvestigationType.NARRATIVE_FORENSICS: [
                AnalyticalEngine.NPRS,
                AnalyticalEngine.POLITIGON,
                AnalyticalEngine.FALLAXCORE
            ],
            InvestigationType.SOURCE_CREDIBILITY: [
                AnalyticalEngine.ASPI,
                AnalyticalEngine.BIASCORE,
                AnalyticalEngine.ESA
            ],
            InvestigationType.CONTRADICTION_ANALYSIS: [
                AnalyticalEngine.FALLAXCORE,
                AnalyticalEngine.NPRS
            ],
            InvestigationType.MANIPULATION_DETECTION: [
                AnalyticalEngine.DARKPSYCH,
                AnalyticalEngine.FALLAXCORE,
                AnalyticalEngine.BIASCORE
            ],
            InvestigationType.COMPREHENSIVE: [
                AnalyticalEngine.ESA,
                AnalyticalEngine.NPRS,
                AnalyticalEngine.POLITIGON,
                AnalyticalEngine.FALLAXCORE,
                AnalyticalEngine.BIASCORE,
                AnalyticalEngine.ASPI,
                AnalyticalEngine.DARKPSYCH
            ]
        }
        
        return engine_map.get(inv_type, [])
    
    @staticmethod
    def _select_reasoning_modes(inv_type: InvestigationType, query: str) -> List[ReasoningStrategy]:
        """Select reasoning strategies based on investigation type"""
        query_lower = query.lower()
        modes = []
        
        # Always include MULTI_AGENT for complex investigations
        if inv_type in [InvestigationType.COMPREHENSIVE, InvestigationType.NARRATIVE_FORENSICS]:
            modes.append(ReasoningStrategy.MULTI_AGENT)
        
        # Temporal analysis for narratives/campaigns
        if any(kw in query_lower for kw in ["timeline", "over time", "evolution", "campaign"]):
            modes.append(ReasoningStrategy.TEMPORAL)
            modes.append(ReasoningStrategy.TEMPORAL_GRAPH)
        
        # Causal analysis for cause-effect claims
        if any(kw in query_lower for kw in ["cause", "because", "due to", "reason"]):
            modes.append(ReasoningStrategy.CAUSAL)
        
        # Forensic for evidence-based analysis
        if any(kw in query_lower for kw in ["evidence", "proof", "investigate", "forensic"]):
            modes.append(ReasoningStrategy.FORENSIC)
        
        # Network forensics for bot/propaganda detection
        if any(kw in query_lower for kw in ["bot", "propaganda", "coordinated", "synthetic"]):
            modes.append(ReasoningStrategy.NETWORK_FORENSICS)
        
        # OSINT for external intelligence
        if any(kw in query_lower for kw in ["threat", "intelligence", "osint", "external"]):
            modes.append(ReasoningStrategy.OSINT_INTELLIGENCE)
        
        # Default to CHAIN_OF_THOUGHT if no specific modes
        if not modes:
            modes.append(ReasoningStrategy.CHAIN_OF_THOUGHT)
        
        return modes
    
    @staticmethod
    def _select_agents(inv_type: InvestigationType, query: str) -> List[AgentRole]:
        """Select agents from 7-agent system based on investigation type"""
        # For comprehensive or high-complexity investigations, use all 7 agents
        if inv_type == InvestigationType.COMPREHENSIVE:
            return list(AgentRole)
        
        # Subset selection for specific investigation types
        agent_map = {
            InvestigationType.PROPAGANDA_ANALYSIS: [
                AgentRole.EVIDENCE_COLLECTOR,
                AgentRole.PATTERN_DETECTOR,
                AgentRole.INTELLIGENCE_COLLECTOR,
                AgentRole.CASE_SYNTHESIZER
            ],
            InvestigationType.BIAS_DETECTION: [
                AgentRole.EVIDENCE_COLLECTOR,
                AgentRole.TECHNICAL_ANALYST,
                AgentRole.CASE_SYNTHESIZER
            ],
            InvestigationType.FACT_CHECK: [
                AgentRole.EVIDENCE_COLLECTOR,
                AgentRole.INTELLIGENCE_COLLECTOR,
                AgentRole.CASE_SYNTHESIZER
            ],
            InvestigationType.NARRATIVE_FORENSICS: [
                AgentRole.EVIDENCE_COLLECTOR,
                AgentRole.PATTERN_DETECTOR,
                AgentRole.TIMELINE_ANALYST,
                AgentRole.CASE_SYNTHESIZER
            ],
            InvestigationType.SOURCE_CREDIBILITY: [
                AgentRole.EVIDENCE_COLLECTOR,
                AgentRole.INTELLIGENCE_COLLECTOR,
                AgentRole.CASE_SYNTHESIZER
            ],
            InvestigationType.CONTRADICTION_ANALYSIS: [
                AgentRole.EVIDENCE_COLLECTOR,
                AgentRole.PATTERN_DETECTOR,
                AgentRole.TIMELINE_ANALYST,
                AgentRole.CASE_SYNTHESIZER
            ],
            InvestigationType.MANIPULATION_DETECTION: [
                AgentRole.EVIDENCE_COLLECTOR,
                AgentRole.PATTERN_DETECTOR,
                AgentRole.TECHNICAL_ANALYST,
                AgentRole.LEGAL_ADVISOR,
                AgentRole.CASE_SYNTHESIZER
            ]
        }
        
        return agent_map.get(inv_type, list(AgentRole))
    
    @staticmethod
    def _select_culturaxis_modules(inv_type: InvestigationType, query: str) -> List[CulturaxisModule]:
        """
        Auto-detect culturaxis modules based on keywords
        
        Triggers:
        - "fallacy", "fallacies" - logical fallacy detection
        - "propaganda" - propaganda technique detection
        - "manipulation", "manipulate" - manipulation tactic analysis
        - "discourse", "rhetoric" - discourse analysis
        - "culturaxis" - direct module reference
        - Investigation types: PROPAGANDA_ANALYSIS, MANIPULATION_DETECTION, NARRATIVE_FORENSICS
        
        Note: COMPREHENSIVE type only activates if keywords present (prevents false positives)
        
        Returns:
            List of CulturaxisModule to activate
        """
        query_lower = query.lower()
        
        # Keyword triggers for culturaxis
        culturaxis_keywords = [
            "fallacy", "fallacies", "logical fallacy",
            "propaganda", "disinformation", "misinformation",
            "manipulation", "manipulate", "manipulative",
            "discourse", "rhetoric", "rhetorical",
            "culturaxis", "narrative forensics",
            "cultural", "culture war", "discourse analysis",
            "debate tactics", "argument", "sophistry"
        ]
        
        # Check if any keywords match
        keyword_match = any(kw in query_lower for kw in culturaxis_keywords)
        
        # For COMPREHENSIVE type, only activate if keywords present (avoid false positives)
        if inv_type == InvestigationType.COMPREHENSIVE:
            if keyword_match:
                return [CulturaxisModule.CULTURAXIS_CORE]
            else:
                return []
        
        # Check if investigation type requires culturaxis (non-COMPREHENSIVE)
        type_match = inv_type in [
            InvestigationType.PROPAGANDA_ANALYSIS,
            InvestigationType.MANIPULATION_DETECTION,
            InvestigationType.NARRATIVE_FORENSICS
        ]
        
        # Activate culturaxis if keywords or investigation type match
        if keyword_match or type_match:
            return [CulturaxisModule.CULTURAXIS_CORE]
        
        return []
    
    @staticmethod
    def _default_safety_constraints() -> List[SafetyConstraint]:
        """Default safety constraints for all DOE investigations"""
        return [
            SafetyConstraint(
                constraint_type="pii_detection",
                threshold=0.8,
                action="warn",
                description="Flag potential PII in analysis"
            ),
            SafetyConstraint(
                constraint_type="content_moderation",
                threshold=0.9,
                action="flag",
                description="Flag harmful content"
            ),
            SafetyConstraint(
                constraint_type="rate_limit",
                threshold=100.0,
                action="block",
                description="Block if >100 API calls"
            )
        ]
    
    @staticmethod
    def _success_criteria_for_priority(priority: PriorityLevel) -> SuccessCriteria:
        """Generate success criteria based on priority level"""
        criteria_map = {
            PriorityLevel.LOW: SuccessCriteria(
                min_confidence=0.6,
                min_evidence_count=2,
                max_contradictions=3,
                required_consensus=0.5,
                max_runtime_seconds=600
            ),
            PriorityLevel.MEDIUM: SuccessCriteria(
                min_confidence=0.7,
                min_evidence_count=3,
                max_contradictions=2,
                required_consensus=0.6,
                max_runtime_seconds=300
            ),
            PriorityLevel.HIGH: SuccessCriteria(
                min_confidence=0.8,
                min_evidence_count=5,
                max_contradictions=1,
                required_consensus=0.7,
                max_runtime_seconds=180
            ),
            PriorityLevel.CRITICAL: SuccessCriteria(
                min_confidence=0.9,
                min_evidence_count=7,
                max_contradictions=0,
                required_consensus=0.8,
                max_runtime_seconds=120
            )
        }
        return criteria_map.get(priority, SuccessCriteria())
    
    async def _enhance_with_llm_classification(self):
        """Enhance directive with LLM intent classification (optional)"""
        # TODO: Integrate with production_llm_logic_service.py
        # For now, this is a placeholder for future LLM enhancement
        pass
    
    def validate(self) -> List[str]:
        """
        Validate directive completeness and feasibility
        
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        # Check required fields
        if not self.mission:
            errors.append("Mission statement is required")
        
        if not self.query:
            errors.append("Original query is required")
        
        # Check module selection
        if not self.required_engines and not self.agents:
            errors.append("At least one engine or agent must be selected")
        
        # Check success criteria
        if self.success_criteria.min_confidence < 0 or self.success_criteria.min_confidence > 1:
            errors.append("min_confidence must be between 0 and 1")
        
        if self.success_criteria.min_evidence_count < 1:
            errors.append("min_evidence_count must be at least 1")
        
        if self.success_criteria.max_runtime_seconds < 10:
            errors.append("max_runtime_seconds must be at least 10")
        
        # Check for conflicting configurations
        if self.enable_multi_agent and not self.agents:
            errors.append("enable_multi_agent is True but no agents selected")
        
        return errors
    
    def get_summary(self) -> str:
        """Generate human-readable summary of directive"""
        lines = [
            f"DOE Directive: {self.directive_id}",
            f"Investigation Type: {self.investigation_type.value}",
            f"Priority: {self.priority.value}",
            f"",
            f"Mission: {self.mission}",
            f"Target: {self.target or 'N/A'}",
            f"Source Type: {self.source_type or 'N/A'}",
            f"",
            f"Selected Modules:",
            f"  Engines: {', '.join([e.value for e in self.required_engines])}",
            f"  Reasoning: {', '.join([r.value for r in self.reasoning_modes])}",
            f"  Agents: {', '.join([a.value for a in self.agents])}",
            f"",
            f"Success Criteria:",
            f"  Min Confidence: {self.success_criteria.min_confidence}",
            f"  Min Evidence: {self.success_criteria.min_evidence_count}",
            f"  Max Runtime: {self.success_criteria.max_runtime_seconds}s",
            f"",
            f"Safety Constraints: {len(self.safety_constraints)}",
            f"Streaming: {self.enable_streaming}",
            f"RAG: {self.enable_rag}"
        ]
        return "\n".join(lines)


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

async def main():
    """Example DOE directive creation"""
    
    # Example 1: Propaganda analysis
    directive1 = await DOEDirective.from_query(
        query="Analyze this social media campaign for propaganda and bias manipulation",
        context={"source_type": "social_media", "urgency": "high"}
    )
    
    print("=== Example 1: Propaganda Analysis ===")
    print(directive1.get_summary())
    print()
    
    validation_errors = directive1.validate()
    if validation_errors:
        print("Validation Errors:")
        for error in validation_errors:
            print(f"  - {error}")
    else:
        print("✅ Directive is valid")
    
    print("\n" + "="*80 + "\n")
    
    # Example 2: Fact checking
    directive2 = await DOEDirective.from_query(
        query='Fact check: "Climate change is a hoax"',
        context={"source_type": "claim"}
    )
    
    print("=== Example 2: Fact Checking ===")
    print(directive2.get_summary())
    print()
    
    # Example 3: Comprehensive analysis
    directive3 = await DOEDirective.from_query(
        query="Investigate this document for bias, contradictions, and manipulation techniques",
        context={"source_type": "document", "urgency": "critical"}
    )
    
    print("\n" + "="*80 + "\n")
    print("=== Example 3: Comprehensive Analysis ===")
    print(directive3.get_summary())
    print()
    
    # Export to JSON
    print("\n" + "="*80 + "\n")
    print("=== JSON Export ===")
    print(directive3.to_json())


if __name__ == "__main__":
    asyncio.run(main())
