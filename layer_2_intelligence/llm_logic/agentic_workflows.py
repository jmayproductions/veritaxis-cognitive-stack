"""
Module 23: Agentic Workflows
Extracted from: Building AI Agents with LLMs, RAG, and Knowledge Graphs (2025)

Key capabilities:
- ReAct (Reasoning + Acting) pattern implementation
- Multi-step task planning and decomposition
- Tool calling and execution
- Self-reflection and error correction
- Agent memory and state management

Integration points:
- IntentRouter: Task decomposition
- PromptEngineering: ReAct prompt templates
- KnowledgeGraph: Action planning with graph context
- ContextManager: Agent memory persistence
- Guardrails: Safe tool execution
"""

from typing import Dict, List, Any, Optional, Callable, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime
import traceback

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            pass


class AgentType(Enum):
    """Types of agent architectures"""
    REACT = "react"  # Reasoning + Acting
    PLAN_AND_EXECUTE = "plan_and_execute"  # Upfront planning
    REFLEXION = "reflexion"  # Self-reflection loops
    TOOL_CALLING = "tool_calling"  # Function calling focused
    MULTI_AGENT = "multi_agent"  # Coordinated agents


class ActionStatus(Enum):
    """Status of agent actions"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


class ReasoningType(Enum):
    """Types of reasoning steps"""
    THOUGHT = "thought"  # Internal reasoning
    ACTION = "action"  # Tool/function call
    OBSERVATION = "observation"  # Action result
    REFLECTION = "reflection"  # Self-critique
    FINAL_ANSWER = "final_answer"  # Conclusion


@dataclass
class Tool:
    """Represents a tool/function available to the agent"""
    name: str
    description: str
    parameters: Dict[str, Any]
    function: Optional[Callable] = None
    requires_confirmation: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'description': self.description,
            'parameters': self.parameters,
            'requires_confirmation': self.requires_confirmation
        }


@dataclass
class AgentAction:
    """Represents a single agent action"""
    step_number: int
    reasoning_type: ReasoningType
    content: str
    tool_name: Optional[str] = None
    tool_args: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    status: ActionStatus = ActionStatus.PENDING
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'step': self.step_number,
            'type': self.reasoning_type.value,
            'content': self.content,
            'tool': self.tool_name,
            'args': self.tool_args,
            'result': str(self.result)[:200] if self.result else None,
            'status': self.status.value,
            'timestamp': self.timestamp,
            'error': self.error
        }


@dataclass
class TaskPlan:
    """Multi-step task plan"""
    task: str
    subtasks: List[str]
    dependencies: Dict[str, List[str]]  # subtask -> required subtasks
    estimated_steps: int
    priority: int = 1


@dataclass
class AgentMemory:
    """Agent's working and long-term memory"""
    short_term: List[AgentAction]  # Recent actions
    long_term: Dict[str, Any]  # Persistent facts/learnings
    max_short_term: int = 10
    
    def add_action(self, action: AgentAction):
        """Add action to short-term memory"""
        self.short_term.append(action)
        if len(self.short_term) > self.max_short_term:
            self.short_term.pop(0)
    
    def store_fact(self, key: str, value: Any):
        """Store in long-term memory"""
        self.long_term[key] = value
    
    def recall(self, key: str) -> Optional[Any]:
        """Recall from long-term memory"""
        return self.long_term.get(key)


class AgenticWorkflowsModule(BaseModule):
    """
    Agentic Workflows Module
    
    Implements autonomous agent patterns including ReAct, planning,
    tool calling, and self-reflection for complex task solving.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        # Initialize config before calling super().__init__
        self.config = config or {}
        super().__init__(config)
        self.module_name = "AgenticWorkflowsModule"
        
        # Agent configuration
        self.max_iterations = self.config.get('max_iterations', 15)
        self.enable_reflection = self.config.get('enable_reflection', True)
        self.enable_planning = self.config.get('enable_planning', True)
        
        # Tool registry
        self.tools: Dict[str, Tool] = {}
        self._register_default_tools()
        
        # Agent memory
        self.memory = AgentMemory(short_term=[], long_term={})
        
        # Execution statistics
        self.stats = {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'avg_iterations': 0.0,
            'tools_called': {},
            'reflection_count': 0
        }
    
    def _register_default_tools(self):
        """Register default tools available to agents"""
        
        # Search tool
        self.register_tool(Tool(
            name='search',
            description='Search for information on a topic',
            parameters={
                'query': {'type': 'string', 'description': 'Search query'},
                'max_results': {'type': 'int', 'default': 5}
            },
            function=self._tool_search
        ))
        
        # Calculate tool
        self.register_tool(Tool(
            name='calculate',
            description='Perform mathematical calculations',
            parameters={
                'expression': {'type': 'string', 'description': 'Math expression'}
            },
            function=self._tool_calculate
        ))
        
        # Retrieve tool (knowledge base)
        self.register_tool(Tool(
            name='retrieve',
            description='Retrieve information from knowledge base',
            parameters={
                'topic': {'type': 'string', 'description': 'Topic to retrieve'}
            },
            function=self._tool_retrieve
        ))
        
        # Code execution tool
        self.register_tool(Tool(
            name='execute_code',
            description='Execute Python code snippet',
            parameters={
                'code': {'type': 'string', 'description': 'Python code to execute'}
            },
            function=self._tool_execute_code,
            requires_confirmation=True
        ))
    
    def _tool_search(self, query: str, max_results: int = 5) -> str:
        """Simulate search tool"""
        # In production, would call actual search API
        return f"Search results for '{query}': Found {max_results} relevant articles about {query}."
    
    def _tool_calculate(self, expression: str) -> str:
        """Calculate mathematical expression"""
        try:
            # Safe eval for demo (production would use safer parser)
            result = eval(expression, {"__builtins__": {}}, {})
            return f"Result: {result}"
        except Exception as e:
            return f"Calculation error: {str(e)}"
    
    def _tool_retrieve(self, topic: str) -> str:
        """Retrieve from knowledge base"""
        # Check long-term memory
        fact = self.memory.recall(topic)
        if fact:
            return f"Retrieved: {fact}"
        return f"No information found for '{topic}'"
    
    def _tool_execute_code(self, code: str) -> str:
        """Execute code (with safety checks)"""
        # Simplified for demo - production needs sandboxing
        try:
            # Very restricted execution
            allowed_globals = {'print': print, 'len': len, 'str': str, 'int': int}
            exec(code, allowed_globals, {})
            return "Code executed successfully"
        except Exception as e:
            return f"Execution error: {str(e)}"
    
    def register_tool(self, tool: Tool):
        """Register a tool for agent use"""
        self.tools[tool.name] = tool
    
    def react_loop(
        self,
        task: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        ReAct (Reasoning + Acting) loop
        
        Pattern from PDF: "ReAct interleaves reasoning and action steps"
        Flow: Thought -> Action -> Observation -> repeat until answer
        """
        actions: List[AgentAction] = []
        iteration = 0
        
        while iteration < self.max_iterations:
            iteration += 1
            
            # 1. THOUGHT: Reasoning step
            thought_action = self._generate_thought(task, actions, context)
            actions.append(thought_action)
            self.memory.add_action(thought_action)
            
            # Check if we have final answer
            if thought_action.reasoning_type == ReasoningType.FINAL_ANSWER:
                break
            
            # 2. ACTION: Decide on tool to use
            if thought_action.tool_name:
                action_action = AgentAction(
                    step_number=len(actions) + 1,
                    reasoning_type=ReasoningType.ACTION,
                    content=f"Calling tool: {thought_action.tool_name}",
                    tool_name=thought_action.tool_name,
                    tool_args=thought_action.tool_args,
                    status=ActionStatus.RUNNING
                )
                actions.append(action_action)
                
                # 3. OBSERVATION: Execute tool and observe result
                observation = self._execute_tool(
                    thought_action.tool_name,
                    thought_action.tool_args or {}
                )
                
                action_action.result = observation
                action_action.status = ActionStatus.SUCCESS if observation else ActionStatus.FAILED
                
                obs_action = AgentAction(
                    step_number=len(actions) + 1,
                    reasoning_type=ReasoningType.OBSERVATION,
                    content=f"Observation: {observation}",
                    result=observation
                )
                actions.append(obs_action)
                self.memory.add_action(obs_action)
                
                # 4. REFLECTION: Self-critique (if enabled)
                if self.enable_reflection and iteration % 3 == 0:
                    reflection = self._generate_reflection(task, actions)
                    if reflection:
                        actions.append(reflection)
                        self.stats['reflection_count'] += 1
        
        # Extract final answer
        final_answer = next(
            (a.content for a in reversed(actions) if a.reasoning_type == ReasoningType.FINAL_ANSWER),
            "No answer generated"
        )
        
        # Update stats
        self.stats['total_executions'] += 1
        if any(a.status == ActionStatus.SUCCESS for a in actions):
            self.stats['successful_executions'] += 1
        else:
            self.stats['failed_executions'] += 1
        
        total_iters = self.stats['total_executions']
        self.stats['avg_iterations'] = (
            (self.stats['avg_iterations'] * (total_iters - 1) + iteration) / total_iters
        )
        
        return {
            'task': task,
            'final_answer': final_answer,
            'actions': [a.to_dict() for a in actions],
            'iterations': iteration,
            'success': iteration < self.max_iterations,
            'tools_used': list(set(a.tool_name for a in actions if a.tool_name))
        }
    
    def _generate_thought(
        self,
        task: str,
        previous_actions: List[AgentAction],
        context: Optional[str]
    ) -> AgentAction:
        """
        Generate reasoning thought
        
        In production, this calls LLM with ReAct prompt template
        """
        # Simplified simulation of LLM reasoning
        step_num = len(previous_actions) + 1
        
        # Check if we can answer based on observations
        observations = [a for a in previous_actions if a.reasoning_type == ReasoningType.OBSERVATION]
        
        if len(observations) >= 2:
            # Have enough information to answer
            return AgentAction(
                step_number=step_num,
                reasoning_type=ReasoningType.FINAL_ANSWER,
                content=f"Based on the observations, the answer to '{task}' is: [synthesized answer from tools]",
                status=ActionStatus.SUCCESS
            )
        
        # Need more information - decide on tool
        if 'calculate' in task.lower() or any(c in task for c in '+-*/'):
            return AgentAction(
                step_number=step_num,
                reasoning_type=ReasoningType.THOUGHT,
                content="I need to perform a calculation",
                tool_name='calculate',
                tool_args={'expression': '2+2'}  # Simplified
            )
        elif 'search' in task.lower() or 'find' in task.lower():
            return AgentAction(
                step_number=step_num,
                reasoning_type=ReasoningType.THOUGHT,
                content="I need to search for information",
                tool_name='search',
                tool_args={'query': task[:50]}
            )
        else:
            return AgentAction(
                step_number=step_num,
                reasoning_type=ReasoningType.THOUGHT,
                content="I need to retrieve relevant information",
                tool_name='retrieve',
                tool_args={'topic': task[:30]}
            )
    
    def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> str:
        """Execute a tool with given arguments"""
        if tool_name not in self.tools:
            return f"Error: Tool '{tool_name}' not found"
        
        tool = self.tools[tool_name]
        
        # Update stats
        self.stats['tools_called'][tool_name] = self.stats['tools_called'].get(tool_name, 0) + 1
        
        try:
            if tool.function:
                result = tool.function(**args)
                return str(result)
            else:
                return f"Tool {tool_name} has no implementation"
        except Exception as e:
            return f"Tool execution error: {str(e)}"
    
    def _generate_reflection(
        self,
        task: str,
        actions: List[AgentAction]
    ) -> Optional[AgentAction]:
        """
        Generate self-reflection on progress
        
        Pattern from PDF: "Reflexion enables agents to learn from mistakes"
        """
        # Check if making progress
        recent_actions = actions[-3:] if len(actions) >= 3 else actions
        
        failed_actions = [a for a in recent_actions if a.status == ActionStatus.FAILED]
        
        if failed_actions:
            return AgentAction(
                step_number=len(actions) + 1,
                reasoning_type=ReasoningType.REFLECTION,
                content=f"Reflection: {len(failed_actions)} recent actions failed. I should try a different approach.",
                status=ActionStatus.SUCCESS
            )
        
        return None
    
    def plan_and_execute(
        self,
        task: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Plan-and-Execute pattern
        
        Pattern from PDF: "Decompose complex task into subtasks upfront, then execute"
        Flow: Planning -> Execution -> Verification
        """
        # 1. PLANNING PHASE
        plan = self._create_task_plan(task)
        
        # 2. EXECUTION PHASE
        results = []
        for i, subtask in enumerate(plan.subtasks):
            # Check dependencies
            deps_satisfied = all(
                any(r['subtask'] == dep and r['success'] for r in results)
                for dep in plan.dependencies.get(subtask, [])
            )
            
            if not deps_satisfied:
                results.append({
                    'subtask': subtask,
                    'success': False,
                    'reason': 'Dependencies not satisfied'
                })
                continue
            
            # Execute subtask using ReAct
            result = self.react_loop(subtask, context)
            results.append({
                'subtask': subtask,
                'success': result['success'],
                'answer': result['final_answer'],
                'iterations': result['iterations']
            })
        
        # 3. VERIFICATION PHASE
        all_success = all(r['success'] for r in results)
        
        return {
            'task': task,
            'plan': {
                'subtasks': plan.subtasks,
                'dependencies': plan.dependencies,
                'estimated_steps': plan.estimated_steps
            },
            'results': results,
            'success': all_success,
            'total_subtasks': len(plan.subtasks),
            'completed_subtasks': sum(1 for r in results if r['success'])
        }
    
    def _create_task_plan(self, task: str) -> TaskPlan:
        """
        Decompose task into subtasks
        
        In production, uses LLM to intelligently decompose
        """
        # Simplified decomposition
        if 'and' in task.lower():
            parts = task.split(' and ')
            subtasks = [p.strip() for p in parts]
        else:
            # Default: single task
            subtasks = [task]
        
        return TaskPlan(
            task=task,
            subtasks=subtasks,
            dependencies={},  # Simplified: no dependencies
            estimated_steps=len(subtasks) * 3  # Estimate 3 steps per subtask
        )
    
    def multi_agent_coordination(
        self,
        task: str,
        agent_roles: List[str]
    ) -> Dict[str, Any]:
        """
        Multi-agent coordination pattern
        
        Pattern from PDF: "Multiple specialized agents collaborate on complex tasks"
        Example: Research agent + Writing agent + Review agent
        """
        agent_results = []
        
        for role in agent_roles:
            # Each agent processes task from their perspective
            role_task = f"As a {role}, {task}"
            result = self.react_loop(role_task)
            
            agent_results.append({
                'role': role,
                'response': result['final_answer'],
                'success': result['success']
            })
        
        # Synthesize multi-agent results
        synthesis = self._synthesize_multi_agent(task, agent_results)
        
        return {
            'task': task,
            'agents': agent_roles,
            'individual_results': agent_results,
            'synthesized_answer': synthesis,
            'consensus': len([r for r in agent_results if r['success']]) / len(agent_results)
        }
    
    def _synthesize_multi_agent(
        self,
        task: str,
        agent_results: List[Dict[str, Any]]
    ) -> str:
        """Synthesize multiple agent perspectives"""
        # In production, uses LLM to combine perspectives
        responses = [r['response'] for r in agent_results if r['success']]
        return f"Synthesized from {len(responses)} agents: [Combined insights]"
    
    # ============================================================================
    # CROSS-MODULE INTEGRATIONS
    # ============================================================================
    
    def integrate_with_knowledge_graph(self, kg_module) -> Dict[str, Any]:
        """
        Use knowledge graph for action planning
        
        Integration with Module 22 (KnowledgeGraph)
        Pattern: Graph informs agent what actions are possible
        """
        return {
            'integration': 'graph_guided_planning',
            'benefits': [
                'Entity-aware action selection',
                'Relationship-based task decomposition',
                'Graph-informed tool choices',
                'Historical action patterns from graph'
            ],
            'workflow': [
                '1. Extract entities from task',
                '2. Query graph for relevant actions/tools',
                '3. Plan based on graph structure',
                '4. Execute with graph context',
                '5. Store results back in graph'
            ]
        }
    
    def integrate_with_context_manager(self, context_module) -> Dict[str, Any]:
        """
        Persistent agent memory
        
        Integration with Module 7 (ContextManager)
        Pattern: Long-term memory across sessions
        """
        return {
            'integration': 'persistent_memory',
            'capabilities': [
                'Cross-session task continuity',
                'Learned strategies persisted',
                'Failed action tracking',
                'Tool usage patterns stored'
            ],
            'memory_types': {
                'episodic': 'Past action sequences',
                'semantic': 'Learned facts/strategies',
                'procedural': 'Optimized tool combinations'
            }
        }
    
    def integrate_with_guardrails(self, guardrails_module) -> Dict[str, Any]:
        """
        Safe tool execution
        
        Integration with Module 8 (Guardrails)
        Pattern: Validate actions before execution
        """
        return {
            'integration': 'safe_tool_execution',
            'safety_checks': [
                'Tool parameter validation',
                'Output content filtering',
                'Rate limiting on dangerous tools',
                'Confirmation for high-risk actions'
            ],
            'workflow': [
                '1. Agent selects tool',
                '2. Guardrails validate parameters',
                '3. Check tool against safety policy',
                '4. Execute if safe',
                '5. Filter/validate output'
            ]
        }
    
    def integrate_with_prompt_engineering(self, prompt_module) -> Dict[str, Any]:
        """
        ReAct prompt templates
        
        Integration with Module 1 (PromptEngineering)
        Pattern: Structured prompts for agent reasoning
        """
        react_template = """Answer the following question by reasoning step-by-step.

You have access to these tools:
{tools}

Use this format:
Thought: [your reasoning]
Action: [tool name]
Action Input: [tool parameters]
Observation: [tool result]
... (repeat Thought/Action/Observation as needed)
Thought: I now know the final answer
Final Answer: [your answer]

Question: {task}
"""
        
        return {
            'integration': 'react_prompting',
            'template': react_template,
            'benefits': [
                'Structured reasoning format',
                'Clear action/observation separation',
                'Tool descriptions in context',
                'Few-shot examples support'
            ]
        }
    
    def integrate_with_structured_query(self, query_module) -> Dict[str, Any]:
        """
        Database access tools
        
        Integration with Module 20 (StructuredQuery)
        Pattern: SQL/Cypher as agent tools
        """
        # Register database query as tool
        if 'query_database' not in self.tools:
            self.register_tool(Tool(
                name='query_database',
                description='Query database using natural language',
                parameters={
                    'query': {'type': 'string', 'description': 'Natural language query'}
                }
            ))
        
        return {
            'integration': 'database_tool',
            'capabilities': [
                'Natural language to SQL translation',
                'Multi-step database queries',
                'Result interpretation',
                'Schema-aware queries'
            ]
        }
    
    # ============================================================================
    # MODULE INTERFACE IMPLEMENTATION
    # ============================================================================
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute agentic workflow
        
        Supported patterns:
        - react: ReAct reasoning loop
        - plan_execute: Plan-and-execute pattern
        - multi_agent: Multi-agent coordination
        """
        pattern = inputs.get('pattern', 'react')
        task = inputs.get('task', '')
        context = inputs.get('context')
        
        if pattern == 'react':
            return self.react_loop(task, context)
        
        elif pattern == 'plan_execute':
            return self.plan_and_execute(task, context)
        
        elif pattern == 'multi_agent':
            agent_roles = inputs.get('agent_roles', ['researcher', 'analyst'])
            return self.multi_agent_coordination(task, agent_roles)
        
        elif pattern == 'register_tool':
            tool_data = inputs.get('tool')
            if tool_data:
                tool = Tool(**tool_data)
                self.register_tool(tool)
                return {'success': True, 'tool': tool.name}
        
        elif pattern == 'stats':
            return {
                'statistics': self.stats,
                'registered_tools': list(self.tools.keys()),
                'memory_size': len(self.memory.short_term)
            }
        
        return {'error': f'Unknown pattern: {pattern}'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema for agentic workflows"""
        return {
            'react': {
                'task': 'str',
                'final_answer': 'str',
                'actions': 'list[dict]',
                'iterations': 'int',
                'success': 'bool',
                'tools_used': 'list[str]'
            },
            'plan_execute': {
                'task': 'str',
                'plan': 'dict',
                'results': 'list[dict]',
                'success': 'bool',
                'total_subtasks': 'int',
                'completed_subtasks': 'int'
            },
            'multi_agent': {
                'task': 'str',
                'agents': 'list[str]',
                'individual_results': 'list[dict]',
                'synthesized_answer': 'str',
                'consensus': 'float'
            }
        }
