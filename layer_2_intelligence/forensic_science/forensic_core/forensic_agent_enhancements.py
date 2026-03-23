"""
Forensic Agent Enhancements - Module 86 Extended
Advanced Agent Patterns: ReAct, Tool Use, Reflection, Planning

Based on:
- "What Are AI Agents" (Labaschin, 2024)
- "Building AI Agents with LLMs, RAG, and Knowledge Graphs" (Raieli, 2025)
- Veritaxis Agentic Workflows implementation

New Capabilities:
- ReAct pattern for reasoning + acting loops
- Tool registry for forensic tools
- Reflection loops for self-improvement
- Multi-step planning
- Enhanced memory management
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
import json
import uuid

from core.intelligence.base_module import BaseModule

logger = logging.getLogger(__name__)


# ============================================================================
# ENHANCED ENUMS
# ============================================================================

class ReasoningType(Enum):
    """Types of reasoning steps in ReAct pattern"""
    THOUGHT = "thought"              # Internal reasoning
    ACTION = "action"                # Tool/function call
    OBSERVATION = "observation"       # Action result
    REFLECTION = "reflection"         # Self-critique
    PLAN = "plan"                    # Planning step
    FINAL_ANSWER = "final_answer"    # Conclusion


class ToolCategory(Enum):
    """Categories of forensic tools"""
    EVIDENCE_ANALYSIS = "evidence_analysis"
    HASH_VERIFICATION = "hash_verification"
    TIMELINE_CONSTRUCTION = "timeline_construction"
    PATTERN_DETECTION = "pattern_detection"
    THREAT_INTELLIGENCE = "threat_intelligence"
    LEGAL_COMPLIANCE = "legal_compliance"
    BINARY_ANALYSIS = "binary_analysis"
    NETWORK_FORENSICS = "network_forensics"
    MEDIA_FORENSICS = "media_forensics"
    KNOWLEDGE_GRAPH_QUERY = "knowledge_graph_query"


# ============================================================================
# TOOL SYSTEM
# ============================================================================

@dataclass
class ForensicTool:
    """
    Represents a forensic tool that agents can use
    
    Tools extend agent capabilities beyond RAG and knowledge graphs
    """
    tool_id: str
    name: str
    description: str
    category: ToolCategory
    parameters: Dict[str, Any]
    function: Optional[Callable] = None
    requires_validation: bool = False
    legal_approval_required: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'tool_id': self.tool_id,
            'name': self.name,
            'description': self.description,
            'category': self.category.value,
            'parameters': self.parameters,
            'requires_validation': self.requires_validation,
            'legal_approval_required': self.legal_approval_required
        }


@dataclass
class ToolExecution:
    """Record of a tool execution"""
    execution_id: str
    tool_id: str
    agent_id: str
    inputs: Dict[str, Any]
    output: Any
    success: bool
    timestamp: datetime = field(default_factory=datetime.now)
    execution_time_ms: float = 0.0
    error: Optional[str] = None
    validated: bool = False


# ============================================================================
# REACT PATTERN IMPLEMENTATION
# ============================================================================

@dataclass
class ReActStep:
    """
    Single step in ReAct (Reasoning + Acting) loop
    
    Pattern: Thought → Action → Observation → (optional) Reflection
    """
    step_number: int
    reasoning_type: ReasoningType
    content: str
    tool_name: Optional[str] = None
    tool_args: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    confidence: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    needs_reflection: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'step': self.step_number,
            'type': self.reasoning_type.value,
            'content': self.content,
            'tool': self.tool_name,
            'args': self.tool_args,
            'result': str(self.result)[:500] if self.result else None,
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat(),
            'needs_reflection': self.needs_reflection
        }


@dataclass
class InvestigationPlan:
    """
    Multi-step investigation plan
    
    Enables planning-first approach for complex investigations
    """
    plan_id: str
    case_id: str
    objective: str
    steps: List[Dict[str, Any]]
    dependencies: Dict[str, List[str]]  # step_id → required_step_ids
    estimated_duration_minutes: int
    priority: int = 1
    created_by: str = "orchestrator"
    created_at: datetime = field(default_factory=datetime.now)
    
    def get_next_steps(self, completed_steps: List[str]) -> List[Dict[str, Any]]:
        """Get steps that can be executed next based on dependencies"""
        executable = []
        
        for step in self.steps:
            step_id = step.get('step_id')
            deps = self.dependencies.get(step_id, [])
            
            # Check if all dependencies are completed
            if all(dep in completed_steps for dep in deps):
                if step_id not in completed_steps:
                    executable.append(step)
        
        return executable


# ============================================================================
# ENHANCED AGENT MEMORY
# ============================================================================

@dataclass
class EnhancedAgentMemory:
    """
    Enhanced memory system for forensic agents
    
    Includes:
    - Working memory (current investigation)
    - Episodic memory (past investigation steps)
    - Semantic memory (learned patterns)
    - Procedural memory (successful strategies)
    """
    agent_id: str
    
    # Working memory - current investigation context
    working_memory: Dict[str, Any] = field(default_factory=dict)
    
    # Episodic memory - past investigation steps
    episodic_memory: List[ReActStep] = field(default_factory=list)
    max_episodic: int = 100
    
    # Semantic memory - learned facts and patterns
    semantic_memory: Dict[str, Any] = field(default_factory=dict)
    
    # Procedural memory - successful investigation strategies
    procedural_memory: List[Dict[str, Any]] = field(default_factory=list)
    
    # Tool usage history
    tool_usage: Dict[str, List[ToolExecution]] = field(default_factory=lambda: {})
    
    def add_episodic(self, step: ReActStep):
        """Add step to episodic memory"""
        self.episodic_memory.append(step)
        if len(self.episodic_memory) > self.max_episodic:
            self.episodic_memory.pop(0)
    
    def store_semantic(self, key: str, value: Any):
        """Store learned fact"""
        self.semantic_memory[key] = {
            'value': value,
            'timestamp': datetime.now().isoformat(),
            'access_count': self.semantic_memory.get(key, {}).get('access_count', 0) + 1
        }
    
    def recall_semantic(self, key: str) -> Optional[Any]:
        """Recall learned fact"""
        item = self.semantic_memory.get(key)
        if item:
            item['access_count'] += 1
            item['last_accessed'] = datetime.now().isoformat()
            return item['value']
        return None
    
    def add_procedure(self, procedure: Dict[str, Any]):
        """Store successful investigation procedure"""
        procedure['stored_at'] = datetime.now().isoformat()
        self.procedural_memory.append(procedure)
    
    def record_tool_use(self, execution: ToolExecution):
        """Record tool usage"""
        if execution.tool_id not in self.tool_usage:
            self.tool_usage[execution.tool_id] = []
        self.tool_usage[execution.tool_id].append(execution)


# ============================================================================
# REACT AGENT MIXIN
# ============================================================================

class ReActForensicAgentMixin:
    """
    Mixin to add ReAct capabilities to ForensicAgent
    
    ReAct = Reasoning + Acting in synergistic loops
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # ReAct configuration
        self.max_react_iterations = 10
        self.reflection_threshold = 0.6  # Trigger reflection if confidence < threshold
        
        # Enhanced memory
        self.enhanced_memory = EnhancedAgentMemory(agent_id=self.agent_id)
        
        # Tool registry
        self.available_tools: Dict[str, ForensicTool] = {}
        self._register_forensic_tools()
    
    def _register_forensic_tools(self):
        """Register forensic tools available to this agent"""
        
        # Evidence hash verification tool
        self.available_tools['verify_hash'] = ForensicTool(
            tool_id='verify_hash',
            name='Hash Verification',
            description='Verify file integrity using cryptographic hashes (SHA256, MD5)',
            category=ToolCategory.HASH_VERIFICATION,
            parameters={
                'file_path': {'type': 'string', 'required': True},
                'algorithm': {'type': 'string', 'default': 'sha256'}
            },
            function=self._tool_verify_hash
        )
        
        # Timeline analysis tool
        self.available_tools['analyze_timeline'] = ForensicTool(
            tool_id='analyze_timeline',
            name='Timeline Analysis',
            description='Construct timeline from events and detect temporal patterns',
            category=ToolCategory.TIMELINE_CONSTRUCTION,
            parameters={
                'events': {'type': 'list', 'required': True},
                'time_window': {'type': 'string', 'default': '24h'}
            },
            function=self._tool_analyze_timeline
        )
        
        # Pattern detection tool
        self.available_tools['detect_patterns'] = ForensicTool(
            tool_id='detect_patterns',
            name='Pattern Detection',
            description='Detect anomalies and patterns in evidence data',
            category=ToolCategory.PATTERN_DETECTION,
            parameters={
                'data': {'type': 'list', 'required': True},
                'threshold': {'type': 'float', 'default': 0.7}
            },
            function=self._tool_detect_patterns
        )
        
        # Knowledge graph query tool
        self.available_tools['query_knowledge_graph'] = ForensicTool(
            tool_id='query_knowledge_graph',
            name='Knowledge Graph Query',
            description='Query knowledge graph for entity relationships and paths',
            category=ToolCategory.KNOWLEDGE_GRAPH_QUERY,
            parameters={
                'query': {'type': 'string', 'required': True},
                'max_depth': {'type': 'int', 'default': 3}
            },
            function=self._tool_query_kg
        )
        
        # Threat intelligence lookup
        self.available_tools['check_threat_intel'] = ForensicTool(
            tool_id='check_threat_intel',
            name='Threat Intelligence Lookup',
            description='Check IOCs against threat intelligence databases',
            category=ToolCategory.THREAT_INTELLIGENCE,
            parameters={
                'ioc': {'type': 'string', 'required': True},
                'ioc_type': {'type': 'string', 'required': True}  # ip, hash, domain
            },
            function=self._tool_check_threat_intel
        )
        
        # Legal compliance check
        self.available_tools['check_legal_compliance'] = ForensicTool(
            tool_id='check_legal_compliance',
            name='Legal Compliance Check',
            description='Verify evidence collection compliance with legal standards',
            category=ToolCategory.LEGAL_COMPLIANCE,
            parameters={
                'evidence_type': {'type': 'string', 'required': True},
                'jurisdiction': {'type': 'string', 'default': 'US'}
            },
            function=self._tool_check_legal_compliance,
            legal_approval_required=True
        )
    
    async def react_reasoning_loop(
        self,
        objective: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute ReAct reasoning loop
        
        Pattern:
        1. THOUGHT: Reason about what to do next
        2. ACTION: Execute tool/action
        3. OBSERVATION: Observe result
        4. REFLECTION: (optional) Self-critique
        5. Repeat until objective met or max iterations
        """
        
        react_steps = []
        iteration = 0
        objective_met = False
        
        # Initialize working memory
        self.enhanced_memory.working_memory = {
            'objective': objective,
            'context': context,
            'started_at': datetime.now().isoformat()
        }
        
        while iteration < self.max_react_iterations and not objective_met:
            iteration += 1
            
            try:
                # Step 1: THOUGHT - Reasoning about next action
                thought_step = await self._react_thought(
                    objective, context, react_steps
                )
                react_steps.append(thought_step)
                self.enhanced_memory.add_episodic(thought_step)
                
                # Check if we have final answer
                if thought_step.reasoning_type == ReasoningType.FINAL_ANSWER:
                    objective_met = True
                    break
                
                # Step 2: ACTION - Execute tool or action
                if thought_step.tool_name:
                    action_step = await self._react_action(thought_step)
                    react_steps.append(action_step)
                    self.enhanced_memory.add_episodic(action_step)
                    
                    # Step 3: OBSERVATION - Process result
                    observation_step = self._react_observation(action_step)
                    react_steps.append(observation_step)
                    self.enhanced_memory.add_episodic(observation_step)
                    
                    # Step 4: REFLECTION - Self-critique if needed
                    if observation_step.needs_reflection:
                        reflection_step = await self._react_reflection(
                            thought_step, action_step, observation_step
                        )
                        react_steps.append(reflection_step)
                        self.enhanced_memory.add_episodic(reflection_step)
                
                # Update context with new information
                context = self._update_context(context, react_steps)
                
            except Exception as e:
                logger.error(f"ReAct loop error at iteration {iteration}: {e}")
                # Add error observation
                error_step = ReActStep(
                    step_number=len(react_steps) + 1,
                    reasoning_type=ReasoningType.OBSERVATION,
                    content=f"Error occurred: {str(e)}",
                    confidence=0.0,
                    needs_reflection=True
                )
                react_steps.append(error_step)
        
        # Store successful procedure if objective met
        if objective_met:
            self.enhanced_memory.add_procedure({
                'objective': objective,
                'steps': [step.to_dict() for step in react_steps],
                'iterations': iteration,
                'success': True
            })
        
        return {
            'success': objective_met,
            'iterations': iteration,
            'react_steps': [step.to_dict() for step in react_steps],
            'final_context': context
        }
    
    async def _react_thought(
        self,
        objective: str,
        context: Dict[str, Any],
        previous_steps: List[ReActStep]
    ) -> ReActStep:
        """Generate reasoning about next action"""
        
        # Analyze previous steps
        recent_observations = [
            s for s in previous_steps[-3:]
            if s.reasoning_type == ReasoningType.OBSERVATION
        ]
        
        # Determine if we have enough information
        if len(recent_observations) >= 5 and all(s.confidence > 0.8 for s in recent_observations):
            # We have high-confidence observations - conclude
            thought = f"Based on {len(recent_observations)} high-confidence observations, ready to conclude"
            return ReActStep(
                step_number=len(previous_steps) + 1,
                reasoning_type=ReasoningType.FINAL_ANSWER,
                content=thought,
                confidence=0.9
            )
        
        # Determine next action based on agent role
        next_tool, reasoning = self._select_next_tool(objective, context, previous_steps)
        
        return ReActStep(
            step_number=len(previous_steps) + 1,
            reasoning_type=ReasoningType.THOUGHT,
            content=reasoning,
            tool_name=next_tool,
            confidence=0.7
        )
    
    def _select_next_tool(
        self,
        objective: str,
        context: Dict[str, Any],
        previous_steps: List[ReActStep]
    ) -> Tuple[Optional[str], str]:
        """Select next tool to use based on agent role and context"""
        
        # Get tools already used
        used_tools = {s.tool_name for s in previous_steps if s.tool_name}
        
        # Role-specific tool selection
        role_tools = {
            'evidence_collector': ['verify_hash', 'check_legal_compliance'],
            'timeline_analyst': ['analyze_timeline', 'query_knowledge_graph'],
            'pattern_detector': ['detect_patterns', 'query_knowledge_graph'],
            'threat_hunter': ['check_threat_intel', 'detect_patterns'],
            'technical_analyst': ['verify_hash', 'detect_patterns'],
            'legal_advisor': ['check_legal_compliance'],
        }
        
        # Get role from agent (if available)
        agent_role = getattr(self, 'role', None)
        if agent_role:
            role_name = agent_role.value if hasattr(agent_role, 'value') else str(agent_role)
            preferred_tools = role_tools.get(role_name, [])
            
            # Find first preferred tool not yet used
            for tool in preferred_tools:
                if tool not in used_tools and tool in self.available_tools:
                    reasoning = f"As {role_name}, I should use {tool} to analyze {objective}"
                    return tool, reasoning
        
        # Fallback: use knowledge graph query
        if 'query_knowledge_graph' not in used_tools:
            return 'query_knowledge_graph', "Query knowledge graph for related information"
        
        # No more tools needed
        return None, "Sufficient information gathered, ready to conclude"
    
    async def _react_action(self, thought_step: ReActStep) -> ReActStep:
        """Execute tool action"""
        
        tool_name = thought_step.tool_name
        if not tool_name or tool_name not in self.available_tools:
            return ReActStep(
                step_number=thought_step.step_number + 1,
                reasoning_type=ReasoningType.ACTION,
                content=f"Tool {tool_name} not available",
                confidence=0.0,
                needs_reflection=True
            )
        
        tool = self.available_tools[tool_name]
        
        # Prepare arguments (simplified - would extract from context in real implementation)
        tool_args = {}
        
        # Execute tool
        start_time = datetime.now()
        try:
            if tool.function:
                result = await tool.function(tool_args)
                success = True
                error = None
            else:
                result = f"Simulated execution of {tool_name}"
                success = True
                error = None
        except Exception as e:
            result = None
            success = False
            error = str(e)
        
        execution_time = (datetime.now() - start_time).total_seconds() * 1000
        
        # Record tool execution
        execution = ToolExecution(
            execution_id=uuid.uuid4().hex,
            tool_id=tool.tool_id,
            agent_id=self.agent_id,
            inputs=tool_args,
            output=result,
            success=success,
            execution_time_ms=execution_time,
            error=error
        )
        self.enhanced_memory.record_tool_use(execution)
        
        return ReActStep(
            step_number=thought_step.step_number + 1,
            reasoning_type=ReasoningType.ACTION,
            content=f"Executed {tool_name}",
            tool_name=tool_name,
            tool_args=tool_args,
            result=result,
            confidence=0.8 if success else 0.2
        )
    
    def _react_observation(self, action_step: ReActStep) -> ReActStep:
        """Observe and interpret action result"""
        
        if action_step.result:
            # Successful observation
            observation = f"Observed: {str(action_step.result)[:200]}"
            confidence = action_step.confidence
            needs_reflection = confidence < self.reflection_threshold
        else:
            # Failed observation
            observation = f"No result from {action_step.tool_name}"
            confidence = 0.3
            needs_reflection = True
        
        return ReActStep(
            step_number=action_step.step_number + 1,
            reasoning_type=ReasoningType.OBSERVATION,
            content=observation,
            confidence=confidence,
            needs_reflection=needs_reflection
        )
    
    async def _react_reflection(
        self,
        thought: ReActStep,
        action: ReActStep,
        observation: ReActStep
    ) -> ReActStep:
        """Self-critique and reflection on recent steps"""
        
        # Analyze what went wrong or could be improved
        if observation.confidence < 0.5:
            reflection = f"Low confidence observation. Should try different approach."
            improvement = "Consider using alternative tool or refining parameters"
        elif not observation.result:
            reflection = f"Action {action.tool_name} produced no result"
            improvement = "Verify tool inputs and retry with different parameters"
        else:
            reflection = f"Observation confidence is moderate. Continuing investigation."
            improvement = "Gather additional evidence to increase confidence"
        
        # Store reflection in semantic memory for learning
        self.enhanced_memory.store_semantic(
            f"reflection_{datetime.now().isoformat()}",
            {
                'thought': thought.content,
                'action': action.tool_name,
                'observation_confidence': observation.confidence,
                'reflection': reflection,
                'improvement': improvement
            }
        )
        
        return ReActStep(
            step_number=observation.step_number + 1,
            reasoning_type=ReasoningType.REFLECTION,
            content=f"{reflection} {improvement}",
            confidence=0.7
        )
    
    def _update_context(
        self,
        context: Dict[str, Any],
        react_steps: List[ReActStep]
    ) -> Dict[str, Any]:
        """Update context with new information from ReAct steps"""
        
        # Extract observations
        observations = [
            s.result for s in react_steps
            if s.reasoning_type == ReasoningType.OBSERVATION and s.result
        ]
        
        context['observations'] = observations
        context['step_count'] = len(react_steps)
        context['last_update'] = datetime.now().isoformat()
        
        return context
    
    # ========================================================================
    # TOOL IMPLEMENTATIONS (Simplified)
    # ========================================================================
    
    async def _tool_verify_hash(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Verify file hash"""
        return {
            'verified': True,
            'algorithm': args.get('algorithm', 'sha256'),
            'hash': 'a1b2c3d4e5f6...',
            'integrity': 'intact'
        }
    
    async def _tool_analyze_timeline(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze timeline"""
        events = args.get('events', [])
        return {
            'event_count': len(events),
            'time_window': args.get('time_window', '24h'),
            'patterns_detected': ['sequential_access', 'unusual_timing']
        }
    
    async def _tool_detect_patterns(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Detect patterns"""
        data = args.get('data', [])
        return {
            'data_points': len(data),
            'anomalies_detected': 3,
            'pattern_types': ['frequency_spike', 'outlier_values']
        }
    
    async def _tool_query_kg(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Query knowledge graph"""
        query = args.get('query', '')
        return {
            'query': query,
            'nodes_found': 5,
            'relationships': ['related_to', 'occurred_before'],
            'paths': [['A', 'B', 'C']]
        }
    
    async def _tool_check_threat_intel(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Check threat intelligence"""
        ioc = args.get('ioc', '')
        return {
            'ioc': ioc,
            'threat_level': 'medium',
            'matched_campaigns': ['APT-28'],
            'confidence': 0.75
        }
    
    async def _tool_check_legal_compliance(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Check legal compliance"""
        return {
            'compliant': True,
            'standards': ['ISO 17025', 'NIST 800-86'],
            'jurisdiction': args.get('jurisdiction', 'US'),
            'admissible': True
        }


# ============================================================================
# PLANNING AGENT MIXIN
# ============================================================================

class PlanningForensicAgentMixin:
    """
    Mixin to add planning capabilities to ForensicAgent
    
    Enables upfront planning before execution (Plan-and-Execute pattern)
    """
    
    async def create_investigation_plan(
        self,
        objective: str,
        evidence_items: List[Dict[str, Any]],
        constraints: Optional[Dict[str, Any]] = None
    ) -> InvestigationPlan:
        """
        Create multi-step investigation plan
        
        Uses planning-first approach to decompose complex investigations
        """
        
        constraints = constraints or {}
        
        # Analyze evidence to determine required steps
        steps = []
        dependencies = {}
        
        # Step 1: Evidence collection and validation (always first)
        steps.append({
            'step_id': 'collect_validate',
            'description': 'Collect and validate all evidence items',
            'agent_role': 'evidence_collector',
            'estimated_minutes': 10,
            'priority': 1
        })
        
        # Step 2: Timeline reconstruction (depends on collection)
        steps.append({
            'step_id': 'timeline',
            'description': 'Reconstruct timeline of events',
            'agent_role': 'timeline_analyst',
            'estimated_minutes': 15,
            'priority': 2
        })
        dependencies['timeline'] = ['collect_validate']
        
        # Step 3: Pattern analysis (depends on collection)
        steps.append({
            'step_id': 'patterns',
            'description': 'Detect patterns and anomalies',
            'agent_role': 'pattern_detector',
            'estimated_minutes': 20,
            'priority': 2
        })
        dependencies['patterns'] = ['collect_validate']
        
        # Step 4: Technical analysis (depends on patterns)
        steps.append({
            'step_id': 'technical',
            'description': 'Deep technical forensic analysis',
            'agent_role': 'technical_analyst',
            'estimated_minutes': 30,
            'priority': 3
        })
        dependencies['technical'] = ['patterns']
        
        # Step 5: Legal compliance check (depends on collection)
        steps.append({
            'step_id': 'legal',
            'description': 'Verify legal compliance and admissibility',
            'agent_role': 'legal_advisor',
            'estimated_minutes': 10,
            'priority': 2
        })
        dependencies['legal'] = ['collect_validate']
        
        # Step 6: Synthesis (depends on all analysis)
        steps.append({
            'step_id': 'synthesis',
            'description': 'Synthesize findings across all analyses',
            'agent_role': 'case_synthesizer',
            'estimated_minutes': 20,
            'priority': 4
        })
        dependencies['synthesis'] = ['timeline', 'patterns', 'technical', 'legal']
        
        # Step 7: Report generation (depends on synthesis)
        steps.append({
            'step_id': 'report',
            'description': 'Generate court-ready documentation',
            'agent_role': 'report_generator',
            'estimated_minutes': 15,
            'priority': 5
        })
        dependencies['report'] = ['synthesis']
        
        total_estimated_minutes = sum(s['estimated_minutes'] for s in steps)
        
        plan = InvestigationPlan(
            plan_id=uuid.uuid4().hex,
            case_id=self.case_id if hasattr(self, 'case_id') else 'unknown',
            objective=objective,
            steps=steps,
            dependencies=dependencies,
            estimated_duration_minutes=total_estimated_minutes,
            priority=constraints.get('priority', 1)
        )
        
        return plan


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    'ReActForensicAgentMixin',
    'PlanningForensicAgentMixin',
    'ForensicTool',
    'ToolExecution',
    'ToolCategory',
    'ReActStep',
    'ReasoningType',
    'InvestigationPlan',
    'EnhancedAgentMemory'
]
