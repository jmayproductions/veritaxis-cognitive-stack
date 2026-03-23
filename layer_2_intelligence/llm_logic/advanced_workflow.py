"""
Advanced Workflow Orchestrator - Multi-step LLM flows and query optimization

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Multi-turn flows (AlphaCodium: 19% → 44% accuracy with workflow)
- Query rewriting and decomposition
- Explicit planning steps with predefined plans
- DAG/State-Machine orchestration
- Deterministic workflows over non-deterministic agents
- Planning validation and error recovery
- Step-by-step decomposition for complex tasks

Key insights:
- Decompose single complex prompt into multiple simple prompts
- Small tasks with clear objectives make best prompts
- Explicit planning step (tightly specified)
- Rewrite user prompts into agent prompts (but lossy!)
- Agent behaviors as DAGs/State-Machines for different scales
- Non-deterministic agents fail exponentially with more steps
- Prioritize deterministic workflows
- AlphaCodium pattern: Reflect → Reason → Generate → Rank → Test → Iterate
"""

import json
from typing import Dict, List, Any, Optional, Callable, Tuple, Set
from datetime import datetime
from enum import Enum

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ..base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            pass


class WorkflowType(Enum):
    """Workflow execution patterns"""
    LINEAR = "linear"  # Sequential chain
    DAG = "dag"  # Directed acyclic graph
    STATE_MACHINE = "state_machine"  # Conditional transitions
    ITERATIVE = "iterative"  # Loop with condition


class StepStatus(Enum):
    """Step execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class AdvancedWorkflowModule(BaseModule):
    """
    Advanced workflow orchestrator for multi-step LLM processes
    
    Implements proven patterns for complex task decomposition
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Workflow storage
        self._workflows = {}  # workflow_id -> workflow_definition
        self._executions = {}  # execution_id -> execution_state
        
        # Configuration
        self.max_retries = self.config.get('max_retries', 3)
        self.enable_planning = self.config.get('enable_planning', True)
        self.prefer_deterministic = self.config.get('prefer_deterministic', True)
        
        # Predefined plans library
        self._plan_library = self._initialize_plan_library()
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for workflow results"""
        return {
            "type": "object",
            "properties": {
                "workflow_id": {"type": "string"},
                "execution_id": {"type": "string"},
                "status": {"type": "string"},
                "steps_completed": {"type": "number"},
                "total_steps": {"type": "number"},
                "results": {"type": "object"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute workflow (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            Execution result
        """
        command = input_data.get('command', 'run_workflow')
        
        if command == 'run_workflow':
            return self.run_workflow(
                input_data.get('workflow_id', ''),
                input_data.get('input', {})
            )
        elif command == 'create_workflow':
            return self.create_workflow(
                input_data.get('steps', []),
                input_data.get('workflow_type', 'linear')
            )
        elif command == 'rewrite_query':
            return self.rewrite_user_query(
                input_data.get('query', ''),
                input_data.get('task_type', 'general')
            )
        else:
            return {'error': f'Unknown command: {command}'}
    
    def _initialize_plan_library(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Initialize library of predefined plans
        
        Pattern: Predefined plans to choose from (more reliable than dynamic)
        """
        return {
            'code_generation': [
                {'step': 'reflect', 'description': 'Analyze problem requirements'},
                {'step': 'reason', 'description': 'Reason about public test cases'},
                {'step': 'generate', 'description': 'Generate possible solutions'},
                {'step': 'rank', 'description': 'Rank solutions by quality'},
                {'step': 'test', 'description': 'Generate synthetic tests'},
                {'step': 'iterate', 'description': 'Refine on all tests'}
            ],
            'summarization': [
                {'step': 'extract', 'description': 'Extract key points to sketchpad'},
                {'step': 'validate', 'description': 'Check factual consistency'},
                {'step': 'synthesize', 'description': 'Generate concise summary'}
            ],
            'question_answering': [
                {'step': 'decompose', 'description': 'Break into sub-questions'},
                {'step': 'retrieve', 'description': 'Retrieve relevant context'},
                {'step': 'answer', 'description': 'Answer with context'},
                {'step': 'verify', 'description': 'Verify answer accuracy'}
            ],
            'data_extraction': [
                {'step': 'identify', 'description': 'Identify entities/fields'},
                {'step': 'extract', 'description': 'Extract to structured format'},
                {'step': 'validate', 'description': 'Validate against schema'},
                {'step': 'correct', 'description': 'Correct validation errors'}
            ],
            'content_generation': [
                {'step': 'plan', 'description': 'Create content outline'},
                {'step': 'draft', 'description': 'Generate draft content'},
                {'step': 'review', 'description': 'Review for quality'},
                {'step': 'refine', 'description': 'Refine based on review'}
            ]
        }
    
    def select_plan(self, task_type: str, custom_plan: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
        """
        Select predefined plan or use custom
        
        Pattern: Predefined plans are more reliable than dynamic planning
        
        Args:
            task_type: Type of task
            custom_plan: Optional custom plan
        
        Returns:
            Plan steps
        """
        if custom_plan:
            return custom_plan
        
        return self._plan_library.get(task_type, self._plan_library['question_answering'])
    
    def create_workflow(self, 
                       steps: List[Dict[str, Any]], 
                       workflow_type: str = "linear",
                       workflow_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Create workflow definition
        
        Args:
            steps: List of step definitions with 'id', 'prompt', 'dependencies'
            workflow_type: Type of workflow (linear, dag, state_machine, iterative)
            workflow_name: Optional workflow name
        
        Returns:
            Workflow ID and definition
        """
        import hashlib
        
        workflow_id = hashlib.md5(
            f"{datetime.now().isoformat()}{json.dumps(steps)}".encode()
        ).hexdigest()[:16]
        
        # Validate workflow
        validation = self._validate_workflow(steps, workflow_type)
        if not validation['valid']:
            return {
                'created': False,
                'error': validation['error']
            }
        
        workflow = {
            'workflow_id': workflow_id,
            'name': workflow_name or f'workflow_{workflow_id}',
            'type': workflow_type,
            'steps': steps,
            'created_at': datetime.now().isoformat(),
            'total_steps': len(steps)
        }
        
        self._workflows[workflow_id] = workflow
        
        return {
            'created': True,
            'workflow_id': workflow_id,
            'workflow': workflow
        }
    
    def _validate_workflow(self, steps: List[Dict[str, Any]], workflow_type: str) -> Dict[str, Any]:
        """Validate workflow definition"""
        # Check for required fields
        for i, step in enumerate(steps):
            if 'id' not in step:
                return {'valid': False, 'error': f'Step {i} missing id'}
            if 'prompt' not in step and 'action' not in step:
                return {'valid': False, 'error': f'Step {step["id"]} missing prompt/action'}
        
        # Check for cycles in DAG
        if workflow_type == 'dag':
            if self._has_cycle(steps):
                return {'valid': False, 'error': 'DAG has cycle'}
        
        return {'valid': True}
    
    def _has_cycle(self, steps: List[Dict[str, Any]]) -> bool:
        """Check for cycles in DAG"""
        # Build adjacency list
        graph = {step['id']: step.get('dependencies', []) for step in steps}
        
        visited = set()
        rec_stack = set()
        
        def has_cycle_util(node):
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if has_cycle_util(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for node in graph:
            if node not in visited:
                if has_cycle_util(node):
                    return True
        
        return False
    
    def run_workflow(self, workflow_id: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute workflow
        
        Pattern: Deterministic execution with explicit planning
        
        Args:
            workflow_id: ID of workflow to run
            input_data: Input data for workflow
        
        Returns:
            Execution result
        """
        if workflow_id not in self._workflows:
            return {'error': f'Workflow {workflow_id} not found'}
        
        workflow = self._workflows[workflow_id]
        execution_id = f"{workflow_id}_{datetime.now().timestamp()}"
        
        # Initialize execution state
        execution = {
            'execution_id': execution_id,
            'workflow_id': workflow_id,
            'status': 'running',
            'started_at': datetime.now().isoformat(),
            'input': input_data,
            'step_results': {},
            'step_status': {step['id']: StepStatus.PENDING for step in workflow['steps']}
        }
        
        self._executions[execution_id] = execution
        
        # Execute based on workflow type
        if workflow['type'] == 'linear':
            result = self._execute_linear(execution, workflow)
        elif workflow['type'] == 'dag':
            result = self._execute_dag(execution, workflow)
        elif workflow['type'] == 'iterative':
            result = self._execute_iterative(execution, workflow)
        else:
            result = {'error': f"Unsupported workflow type: {workflow['type']}"}
        
        execution['status'] = 'completed' if result.get('success') else 'failed'
        execution['completed_at'] = datetime.now().isoformat()
        
        return result
    
    def _execute_linear(self, execution: Dict[str, Any], workflow: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute linear workflow (sequential chain)
        
        Pattern: Simple, deterministic, easy to debug
        """
        results = {}
        
        for step in workflow['steps']:
            step_id = step['id']
            execution['step_status'][step_id] = StepStatus.RUNNING
            
            # Execute step
            step_result = self._execute_step(step, results, execution['input'])
            
            if step_result['success']:
                execution['step_status'][step_id] = StepStatus.SUCCESS
                results[step_id] = step_result['output']
            else:
                execution['step_status'][step_id] = StepStatus.FAILED
                return {
                    'success': False,
                    'error': f"Step {step_id} failed: {step_result.get('error')}",
                    'completed_steps': len([s for s in execution['step_status'].values() if s == StepStatus.SUCCESS]),
                    'total_steps': len(workflow['steps'])
                }
        
        return {
            'success': True,
            'results': results,
            'completed_steps': len(workflow['steps']),
            'total_steps': len(workflow['steps'])
        }
    
    def _execute_dag(self, execution: Dict[str, Any], workflow: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute DAG workflow (parallel where possible)
        
        Pattern: Better performance for independent steps
        """
        results = {}
        completed = set()
        
        # Topological sort for execution order
        steps_by_id = {step['id']: step for step in workflow['steps']}
        
        while len(completed) < len(workflow['steps']):
            # Find steps ready to execute (all dependencies completed)
            ready = []
            for step in workflow['steps']:
                step_id = step['id']
                if step_id in completed:
                    continue
                
                dependencies = step.get('dependencies', [])
                if all(dep in completed for dep in dependencies):
                    ready.append(step)
            
            if not ready:
                return {
                    'success': False,
                    'error': 'Deadlock detected or cycle in DAG',
                    'completed_steps': len(completed),
                    'total_steps': len(workflow['steps'])
                }
            
            # Execute ready steps
            for step in ready:
                step_id = step['id']
                execution['step_status'][step_id] = StepStatus.RUNNING
                
                step_result = self._execute_step(step, results, execution['input'])
                
                if step_result['success']:
                    execution['step_status'][step_id] = StepStatus.SUCCESS
                    results[step_id] = step_result['output']
                    completed.add(step_id)
                else:
                    execution['step_status'][step_id] = StepStatus.FAILED
                    return {
                        'success': False,
                        'error': f"Step {step_id} failed",
                        'completed_steps': len(completed),
                        'total_steps': len(workflow['steps'])
                    }
        
        return {
            'success': True,
            'results': results,
            'completed_steps': len(workflow['steps']),
            'total_steps': len(workflow['steps'])
        }
    
    def _execute_iterative(self, execution: Dict[str, Any], workflow: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute iterative workflow (loop with condition)
        
        Pattern: Refine solutions iteratively (like AlphaCodium)
        """
        results = {}
        iteration = 0
        max_iterations = workflow.get('max_iterations', 5)
        
        while iteration < max_iterations:
            iteration += 1
            iteration_results = {}
            
            for step in workflow['steps']:
                step_id = step['id']
                execution['step_status'][step_id] = StepStatus.RUNNING
                
                step_result = self._execute_step(step, results, execution['input'])
                
                if step_result['success']:
                    execution['step_status'][step_id] = StepStatus.SUCCESS
                    iteration_results[step_id] = step_result['output']
                else:
                    execution['step_status'][step_id] = StepStatus.FAILED
                    return {
                        'success': False,
                        'error': f"Step {step_id} failed in iteration {iteration}",
                        'iterations': iteration,
                        'max_iterations': max_iterations
                    }
            
            results = iteration_results
            
            # Check termination condition
            if workflow.get('condition_step'):
                condition_result = results.get(workflow['condition_step'])
                if condition_result and condition_result.get('terminate'):
                    break
        
        return {
            'success': True,
            'results': results,
            'iterations': iteration,
            'max_iterations': max_iterations
        }
    
    def _execute_step(self, 
                     step: Dict[str, Any], 
                     previous_results: Dict[str, Any],
                     workflow_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute single workflow step
        
        Args:
            step: Step definition
            previous_results: Results from previous steps
            workflow_input: Original workflow input
        
        Returns:
            Step execution result
        """
        # Simulate step execution (in production, call actual LLM/function)
        # Build context from dependencies
        context = {'workflow_input': workflow_input}
        for dep_id in step.get('dependencies', []):
            if dep_id in previous_results:
                context[dep_id] = previous_results[dep_id]
        
        # Mock execution (would call LLM in production)
        output = {
            'step_id': step['id'],
            'context': context,
            'prompt': step.get('prompt', ''),
            'result': f"Result from {step['id']}"
        }
        
        return {
            'success': True,
            'output': output
        }
    
    def rewrite_user_query(self, query: str, task_type: str) -> Dict[str, Any]:
        """
        Rewrite user query into agent prompt
        
        Pattern: Rewriting can improve clarity but is lossy - be careful!
        
        Args:
            query: Original user query
            task_type: Type of task
        
        Returns:
            Rewritten query with warning if lossy
        """
        # Analyze query
        is_complex = len(query.split()) > 50 or '?' in query or 'and' in query.lower()
        has_context = any(word in query.lower() for word in ['this', 'that', 'above', 'previous'])
        
        rewritten = {
            'original': query,
            'rewritten': query,  # Would use LLM in production
            'task_type': task_type,
            'is_lossy': False,
            'warnings': []
        }
        
        # Add task-specific structure
        if task_type == 'code_generation':
            rewritten['rewritten'] = f"Generate code that: {query}"
        elif task_type == 'summarization':
            rewritten['rewritten'] = f"Summarize the following: {query}"
        elif task_type == 'question_answering':
            rewritten['rewritten'] = f"Answer this question: {query}"
        
        # Check for information loss
        if has_context:
            rewritten['is_lossy'] = True
            rewritten['warnings'].append('Query contains contextual references that may be lost')
        
        if is_complex:
            rewritten['warnings'].append('Complex query may benefit from decomposition')
        
        return rewritten
    
    def decompose_complex_task(self, task: str) -> Dict[str, Any]:
        """
        Decompose complex task into simple subtasks
        
        Pattern: Small tasks with clear objectives make best prompts
        
        Args:
            task: Complex task description
        
        Returns:
            Decomposed subtasks
        """
        # Identify task complexity
        words = task.split()
        has_multiple_steps = any(word in task.lower() for word in ['then', 'after', 'next', 'finally'])
        has_multiple_objectives = task.count('and') > 2
        
        subtasks = []
        
        if has_multiple_steps or has_multiple_objectives:
            # Split by common connectors
            sentences = task.replace(' then ', '. ').replace(' after ', '. ').replace(' and ', '. ').split('.')
            
            for i, sentence in enumerate(sentences):
                if sentence.strip():
                    subtasks.append({
                        'id': f'subtask_{i+1}',
                        'description': sentence.strip(),
                        'dependencies': [f'subtask_{i}'] if i > 0 else []
                    })
        else:
            # Single task
            subtasks.append({
                'id': 'subtask_1',
                'description': task,
                'dependencies': []
            })
        
        return {
            'original_task': task,
            'complexity': 'high' if len(subtasks) > 1 else 'low',
            'subtasks': subtasks,
            'recommended_workflow': 'linear' if len(subtasks) <= 3 else 'dag'
        }
