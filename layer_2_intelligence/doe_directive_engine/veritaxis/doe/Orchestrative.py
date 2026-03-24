# -*- coding: utf-8 -*-
"""
Orchestrative Layer - Veritaxis DOE Integration
Builds DAG execution plans, manages agent assignment, and optimizes resource allocation
"""

import json
import hashlib
import time
import uuid
from typing import Dict, List, Any, Optional, Set, Tuple
from pathlib import Path
from collections import defaultdict, deque
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DAGNode:
    """Represents a node in the execution DAG"""
    
    def __init__(self, node_id: str, module_name: str, agent_assignment: str):
        self.node_id = node_id
        self.module_name = module_name
        self.agent_assignment = agent_assignment
        self.dependencies: List[str] = []
        self.estimated_time_sec: float = 0.0
        self.resource_allocation = {
            'cpu_limit': 0.40,
            'memory_limit_mb': 300
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'node_id': self.node_id,
            'module_name': self.module_name,
            'agent_assignment': self.agent_assignment,
            'dependencies': self.dependencies,
            'estimated_time_sec': self.estimated_time_sec,
            'resource_allocation': self.resource_allocation
        }


class OrchestrativeLayer:
    """
    Orchestrative Layer: Constructs DAG execution plans and manages agent orchestration
    
    Responsibilities:
    - Build DAG from Directive output
    - Assign agents to modules
    - Enforce resource constraints (CPU, memory, timeouts)
    - Implement plan caching and reuse
    - Provide merge operators for combining module outputs
    - Calculate critical path and execution order
    """
    
    # Module execution time estimates (seconds)
    MODULE_TIME_ESTIMATES = {
        'SecurityGateway': 0.2,
        'VeritaxisRAG': 0.8,
        'NPRS': 1.2,
        'ESA-100+': 1.0,
        'Politigon': 0.9,
        'FallaxCore': 1.5,
        'TemporalNarrative': 1.3,
        'KnowledgeGraph': 1.1,
        'TemporalKnowledgeGraph': 1.4,
        'SharedReality': 1.0,
        'AnomalyDetection': 0.8,
        'ChainMesh': 1.2,
        'ARC': 1.6,
        'GraphInvestigation': 1.0
    }
    
    # Module dependencies (modules that must run before others)
    MODULE_DEPENDENCIES = {
        'NPRS': ['VeritaxisRAG'],
        'ESA-100+': ['VeritaxisRAG'],
        'Politigon': ['ESA-100+'],
        'FallaxCore': ['NPRS'],
        'TemporalNarrative': ['NPRS'],
        'TemporalKnowledgeGraph': ['KnowledgeGraph'],
        'GraphInvestigation': ['KnowledgeGraph']
    }
    
    # Resource constraints
    DEFAULT_CONSTRAINTS = {
        'max_cpu_per_agent': 0.40,
        'max_memory_per_agent_mb': 300,
        'timeout_per_module_sec': 2.5,
        'max_total_time_sec': 9.0
    }
    
    def __init__(self, 
                 agent_pool_path: Optional[str] = None,
                 cache_dir: Optional[str] = None):
        """
        Initialize Orchestrative Layer
        
        Args:
            agent_pool_path: Path to available agents
            cache_dir: Directory for caching execution plans
        """
        self.agent_pool_path = agent_pool_path or "veritaxis/agents/"
        self.cache_dir = Path(cache_dir or "veritaxis/cache/doe/")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.agent_pool = self._discover_agents()
        
        logger.info("[OK] Orchestrative Layer initialized")
        logger.info(f"[INFO] Agent pool size: {len(self.agent_pool)}")
    
    def _discover_agents(self) -> List[str]:
        """Discover available agents"""
        # Placeholder - actual implementation would scan agent directory
        agents = [
            'CoordinatorAgent',
            'AnalysisAgent',
            'NPRSAgent',
            'BiasDetectionAgent',
            'TemporalAgent',
            'GraphAgent',
            'ReasoningAgent',
            'MergeAgent'
        ]
        
        logger.info(f"[OK] Discovered {len(agents)} agents")
        return agents
    
    def build_plan(self,
                   directive_output: Dict[str, Any],
                   resource_constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Build execution plan from Directive output
        
        Args:
            directive_output: Output from Directive layer
            resource_constraints: Optional resource constraints
            
        Returns:
            Orchestrative plan matching orchestrative_schema.json
        """
        start_time = time.time()
        logger.info("[INFO] Building orchestrative plan...")
        
        # Check cache
        plan_hash = self._generate_plan_hash(directive_output)
        cached_plan = self._check_plan_cache(plan_hash)
        if cached_plan:
            logger.info("[OK] Orchestrative plan cache hit")
            return cached_plan
        
        # Extract required modules
        required_modules = directive_output.get('required_modules', [])
        logger.info(f"[INFO] Planning execution for {len(required_modules)} modules")
        
        # Build DAG nodes
        dag_nodes = self._build_dag_nodes(required_modules)
        
        # Assign agents
        self._assign_agents(dag_nodes)
        
        # Apply resource constraints
        constraints = resource_constraints or self.DEFAULT_CONSTRAINTS
        self._apply_resource_constraints(dag_nodes, constraints)
        
        # Calculate execution order (topological sort)
        execution_order = self._topological_sort(dag_nodes)
        
        # Calculate critical path
        critical_path = self._calculate_critical_path(dag_nodes, execution_order)
        
        # Estimate total time
        estimated_total_time = self._estimate_total_time(execution_order, dag_nodes)
        
        # Build merge operations
        merge_operations = self._build_merge_operations(required_modules)
        
        # Construct plan
        plan = {
            'plan_id': str(uuid.uuid4()),
            'plan_hash': plan_hash,
            'dag_nodes': [node.to_dict() for node in dag_nodes],
            'execution_order': execution_order,
            'cache_strategy': {
                'reuse_threshold': 0.88,
                'cache_dir': str(self.cache_dir),
                'enable_caching': True
            },
            'merge_operations': merge_operations,
            'estimated_total_time': estimated_total_time,
            'critical_path': critical_path,
            'resource_constraints': constraints,
            'timestamp': time.time(),
            'build_time_sec': time.time() - start_time
        }
        
        # Cache plan
        self._cache_plan(plan_hash, plan)
        
        logger.info(f"[OK] Orchestrative plan built in {plan['build_time_sec']:.3f}s")
        logger.info(f"[INFO] Estimated execution time: {estimated_total_time:.2f}s")
        logger.info(f"[INFO] Critical path length: {len(critical_path)}")
        
        return plan
    
    def _build_dag_nodes(self, required_modules: List[str]) -> List[DAGNode]:
        """
        Build DAG nodes from required modules
        
        Args:
            required_modules: List of module names
            
        Returns:
            List of DAGNode objects
        """
        nodes = []
        node_map = {}
        
        for module_name in required_modules:
            node_id = f"node_{module_name.lower()}_{uuid.uuid4().hex[:8]}"
            node = DAGNode(node_id, module_name, agent_assignment="")
            
            # Set estimated time
            node.estimated_time_sec = self.MODULE_TIME_ESTIMATES.get(module_name, 1.0)
            
            # Add to map
            node_map[module_name] = node
            nodes.append(node)
        
        # Add dependencies
        for module_name, deps in self.MODULE_DEPENDENCIES.items():
            if module_name in node_map:
                for dep in deps:
                    if dep in node_map:
                        node_map[module_name].dependencies.append(node_map[dep].node_id)
        
        logger.info(f"[OK] Built {len(nodes)} DAG nodes")
        return nodes
    
    def _assign_agents(self, dag_nodes: List[DAGNode]):
        """
        Assign agents to DAG nodes
        
        Args:
            dag_nodes: List of DAG nodes
        """
        # Simple round-robin assignment
        # Production implementation would use sophisticated scheduling
        
        agent_idx = 0
        for node in dag_nodes:
            # Skip coordinator agent (reserved)
            available_agents = [a for a in self.agent_pool if a != 'CoordinatorAgent']
            
            # Assign based on module type
            if 'NPRS' in node.module_name:
                node.agent_assignment = 'NPRSAgent'
            elif 'ESA' in node.module_name or 'Politigon' in node.module_name:
                node.agent_assignment = 'BiasDetectionAgent'
            elif 'Temporal' in node.module_name:
                node.agent_assignment = 'TemporalAgent'
            elif 'Graph' in node.module_name:
                node.agent_assignment = 'GraphAgent'
            elif 'ARC' in node.module_name or 'ChainMesh' in node.module_name:
                node.agent_assignment = 'ReasoningAgent'
            else:
                node.agent_assignment = available_agents[agent_idx % len(available_agents)]
                agent_idx += 1
        
        logger.info("[OK] Agents assigned to all nodes")
    
    def _apply_resource_constraints(self, 
                                    dag_nodes: List[DAGNode],
                                    constraints: Dict[str, Any]):
        """
        Apply resource constraints to DAG nodes
        
        Args:
            dag_nodes: List of DAG nodes
            constraints: Resource constraints
        """
        max_cpu = constraints.get('max_cpu_per_agent', 0.40)
        max_memory = constraints.get('max_memory_per_agent_mb', 300)
        
        for node in dag_nodes:
            node.resource_allocation['cpu_limit'] = max_cpu
            node.resource_allocation['memory_limit_mb'] = max_memory
        
        logger.info("[OK] Resource constraints applied")
    
    def _topological_sort(self, dag_nodes: List[DAGNode]) -> List[List[str]]:
        """
        Perform topological sort to determine execution order
        
        Args:
            dag_nodes: List of DAG nodes
            
        Returns:
            List of execution layers (each layer can execute in parallel)
        """
        # Build adjacency list and in-degree map
        node_map = {node.node_id: node for node in dag_nodes}
        in_degree = {node.node_id: len(node.dependencies) for node in dag_nodes}
        
        # Find nodes with no dependencies
        queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])
        
        execution_order = []
        
        while queue:
            # Process all nodes in current layer (can execute in parallel)
            current_layer = list(queue)
            execution_order.append(current_layer)
            queue.clear()
            
            # Update in-degrees
            for node_id in current_layer:
                node = node_map[node_id]
                
                # Find nodes that depend on this node
                for other_node in dag_nodes:
                    if node_id in other_node.dependencies:
                        in_degree[other_node.node_id] -= 1
                        if in_degree[other_node.node_id] == 0:
                            queue.append(other_node.node_id)
        
        logger.info(f"[OK] Execution order calculated: {len(execution_order)} layers")
        return execution_order
    
    def _calculate_critical_path(self,
                                 dag_nodes: List[DAGNode],
                                 execution_order: List[List[str]]) -> List[str]:
        """
        Calculate critical path (longest path through DAG)
        
        Args:
            dag_nodes: List of DAG nodes
            execution_order: Execution order from topological sort
            
        Returns:
            List of node IDs on critical path
        """
        node_map = {node.node_id: node for node in dag_nodes}
        
        # Calculate earliest start times
        earliest_start = {node.node_id: 0.0 for node in dag_nodes}
        
        for layer in execution_order:
            for node_id in layer:
                node = node_map[node_id]
                
                # Find maximum end time of dependencies
                max_dep_end = 0.0
                for dep_id in node.dependencies:
                    dep_node = node_map[dep_id]
                    dep_end = earliest_start[dep_id] + dep_node.estimated_time_sec
                    max_dep_end = max(max_dep_end, dep_end)
                
                earliest_start[node_id] = max_dep_end
        
        # Find node with maximum finish time
        max_finish_time = 0.0
        last_node_id = None
        for node in dag_nodes:
            finish_time = earliest_start[node.node_id] + node.estimated_time_sec
            if finish_time > max_finish_time:
                max_finish_time = finish_time
                last_node_id = node.node_id
        
        # Trace back critical path
        critical_path = []
        current_id = last_node_id
        
        while current_id:
            critical_path.insert(0, current_id)
            current_node = node_map[current_id]
            
            # Find critical predecessor
            if not current_node.dependencies:
                break
            
            critical_pred = None
            max_pred_end = 0.0
            
            for dep_id in current_node.dependencies:
                dep_node = node_map[dep_id]
                pred_end = earliest_start[dep_id] + dep_node.estimated_time_sec
                if pred_end > max_pred_end:
                    max_pred_end = pred_end
                    critical_pred = dep_id
            
            current_id = critical_pred
        
        return critical_path
    
    def _estimate_total_time(self,
                            execution_order: List[List[str]],
                            dag_nodes: List[DAGNode]) -> float:
        """
        Estimate total execution time
        
        Args:
            execution_order: Execution order layers
            dag_nodes: List of DAG nodes
            
        Returns:
            Estimated total time in seconds
        """
        node_map = {node.node_id: node for node in dag_nodes}
        total_time = 0.0
        
        for layer in execution_order:
            # Each layer executes in parallel, so time = max time in layer
            layer_time = max(node_map[node_id].estimated_time_sec for node_id in layer)
            total_time += layer_time
        
        return round(total_time, 2)
    
    def _build_merge_operations(self, required_modules: List[str]) -> List[Dict[str, Any]]:
        """
        Build merge operations for combining module outputs
        
        Args:
            required_modules: List of required modules
            
        Returns:
            List of merge operation definitions
        """
        merge_ops = []
        
        # If we have bias modules, merge them
        bias_modules = [m for m in required_modules if m in ['ESA-100+', 'Politigon']]
        if len(bias_modules) > 1:
            merge_ops.append({
                'operation': 'weighted_sum',
                'input_nodes': bias_modules,
                'output_node': 'merged_bias_profile',
                'weights': {'ESA-100+': 0.6, 'Politigon': 0.4}
            })
        
        # If we have contradiction modules, merge them
        contradiction_modules = [m for m in required_modules if m in ['NPRS', 'FallaxCore']]
        if len(contradiction_modules) > 1:
            merge_ops.append({
                'operation': 'union',
                'input_nodes': contradiction_modules,
                'output_node': 'merged_contradictions',
                'weights': {}
            })
        
        # If we have temporal modules, merge them
        temporal_modules = [m for m in required_modules if 'Temporal' in m]
        if len(temporal_modules) > 1:
            merge_ops.append({
                'operation': 'merge',
                'input_nodes': temporal_modules,
                'output_node': 'merged_temporal_analysis',
                'weights': {}
            })
        
        return merge_ops
    
    @staticmethod
    def merge(*module_outputs: Dict[str, Any], 
              operation: str = 'merge',
              weights: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Merge multiple module outputs
        
        Args:
            *module_outputs: Variable number of module output dictionaries
            operation: Merge operation type ('merge', 'union', 'intersect', 'weighted_sum')
            weights: Optional weights for weighted operations
            
        Returns:
            Merged output dictionary
        """
        if not module_outputs:
            return {}
        
        if len(module_outputs) == 1:
            return module_outputs[0]
        
        merged = {}
        
        if operation == 'merge':
            # Simple merge - combine all fields
            for output in module_outputs:
                for key, value in output.items():
                    if key not in merged:
                        merged[key] = value
                    elif isinstance(value, list):
                        merged[key].extend(value)
                    elif isinstance(value, dict):
                        merged[key].update(value)
        
        elif operation == 'union':
            # Union of results
            all_keys = set()
            for output in module_outputs:
                all_keys.update(output.keys())
            
            for key in all_keys:
                values = [output.get(key) for output in module_outputs if key in output]
                if isinstance(values[0], list):
                    merged[key] = list(set(sum(values, [])))  # Flatten and deduplicate
                else:
                    merged[key] = values[0]
        
        elif operation == 'weighted_sum':
            # Weighted sum for numeric values
            weights = weights or {}
            
            for output in module_outputs:
                weight = weights.get(output.get('module_name', ''), 1.0)
                
                for key, value in output.items():
                    if isinstance(value, (int, float)):
                        merged[key] = merged.get(key, 0.0) + (value * weight)
        
        elif operation == 'intersect':
            # Intersection of results
            if not module_outputs:
                return {}
            
            common_keys = set(module_outputs[0].keys())
            for output in module_outputs[1:]:
                common_keys &= set(output.keys())
            
            for key in common_keys:
                merged[key] = module_outputs[0][key]
        
        return merged
    
    def _generate_plan_hash(self, directive_output: Dict[str, Any]) -> str:
        """Generate hash for plan caching"""
        plan_data = {
            'modules': sorted(directive_output.get('required_modules', [])),
            'mission': directive_output.get('mission_intent', ''),
            'temporal': directive_output.get('temporal_window', '')
        }
        plan_str = json.dumps(plan_data, sort_keys=True)
        return hashlib.sha256(plan_str.encode()).hexdigest()
    
    def _check_plan_cache(self, plan_hash: str) -> Optional[Dict[str, Any]]:
        """Check if cached plan exists and is recent"""
        cache_file = self.cache_dir / f"plan_{plan_hash}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_plan = json.load(f)
                
                # Check if cache is recent (< 24 hours)
                cache_age = time.time() - cached_plan.get('timestamp', 0)
                if cache_age < 86400:  # 24 hours
                    return cached_plan
            except Exception as e:
                logger.warning(f"[WARN] Failed to load plan cache: {e}")
        
        return None
    
    def _cache_plan(self, plan_hash: str, plan: Dict[str, Any]):
        """Cache execution plan"""
        cache_file = self.cache_dir / f"plan_{plan_hash}.json"
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(plan, f, indent=2)
            logger.info(f"[OK] Cached execution plan: {plan_hash[:16]}...")
        except Exception as e:
            logger.warning(f"[WARN] Failed to cache plan: {e}")


if __name__ == "__main__":
    # Test the Orchestrative Layer
    print("=" * 80)
    print("VERITAXIS DOE - ORCHESTRATIVE LAYER TEST")
    print("=" * 80)
    
    # Mock directive output
    directive_output = {
        "mission_intent": "Analyze propaganda and bias",
        "required_modules": ["SecurityGateway", "VeritaxisRAG", "NPRS", "ESA-100+", "Politigon", "FallaxCore"],
        "confidence_floor": 0.72,
        "temporal_window": "2015-2023",
        "failsafe_rules": {
            "contradiction_threshold": 0.18,
            "bias_spread_limit": 0.22
        }
    }
    
    # Build plan
    orchestrator = OrchestrativeLayer()
    plan = orchestrator.build_plan(directive_output)
    
    print("\n[PLAN OUTPUT]")
    print(json.dumps(plan, indent=2))
    
    # Test merge operation
    print("\n[TEST MERGE]")
    output1 = {'score': 0.8, 'module_name': 'ESA-100+', 'flags': ['bias_detected']}
    output2 = {'score': 0.6, 'module_name': 'Politigon', 'flags': ['political_lean']}
    
    merged = OrchestrativeLayer.merge(output1, output2, operation='weighted_sum',
                                      weights={'ESA-100+': 0.6, 'Politigon': 0.4})
    print(json.dumps(merged, indent=2))
    
    print("\n[OK] Orchestrative Layer tests complete")
