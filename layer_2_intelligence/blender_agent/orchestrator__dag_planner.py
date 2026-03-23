"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: DAG Planning Engine
Converts ParsedIntent into executable DAG (Directed Acyclic Graph).

This module handles Phase 2 of orchestration:
- Module dependency resolution
- DAG construction
- Topological sorting
- Cycle detection
- Resource estimation
- Data flow validation
"""

from typing import List, Dict, Optional, Set, Tuple
from orchestrator_schemas import (
    ParsedIntent, ExecutionPlan, DAGNode, ActionType, PipelineType
)
from collections import defaultdict, deque
import uuid


# ============================================================================
# MODULE REGISTRY
# ============================================================================

class ModuleRegistry:
    """
    Registry of all available modules with their metadata.
    
    Tracks:
    - Module inputs/outputs schemas
    - Estimated resource costs
    - Dependencies
    - Availability status
    """
    
    def __init__(self):
        self.modules = {
            "ExternalMeshIngestModule": {
                "inputs": {"file_path": "str"},
                "outputs": {"sanitized_object": "bpy.types.Object"},
                "estimated_runtime_seconds": 5.0,
                "estimated_memory_mb": 256,
                "depends_on": [],
            },
            "AssetQALintModule": {
                "inputs": {"object": "bpy.types.Object"},
                "outputs": {"qa_report": "dict"},
                "estimated_runtime_seconds": 2.0,
                "estimated_memory_mb": 128,
                "depends_on": [],
            },
            "GameEngineValidationAgent": {
                "inputs": {"object": "bpy.types.Object"},
                "outputs": {"validation_report": "dict"},
                "estimated_runtime_seconds": 3.0,
                "estimated_memory_mb": 256,
                "depends_on": [],
            },
            "PixelSynthCaptureModule": {
                "inputs": {"object": "bpy.types.Object"},
                "outputs": {"sprite_sheet": "str"},
                "estimated_runtime_seconds": 15.0,
                "estimated_memory_mb": 512,
                "depends_on": [],
            },
            "ExportModule": {
                "inputs": {"object": "bpy.types.Object", "format": "str"},
                "outputs": {"file_path": "str"},
                "estimated_runtime_seconds": 1.0,
                "estimated_memory_mb": 128,
                "depends_on": [],
            },
            "MeshOptimizerModule": {
                "inputs": {"object": "bpy.types.Object", "target_poly_count": "int"},
                "outputs": {"optimized_object": "bpy.types.Object"},
                "estimated_runtime_seconds": 5.0,
                "estimated_memory_mb": 256,
                "depends_on": [],
            },
        }
    
    def is_available(self, module_name: str) -> bool:
        """Check if module is registered and available"""
        return module_name in self.modules
    
    def get_metadata(self, module_name: str) -> Dict:
        """Get module metadata"""
        if not self.is_available(module_name):
            raise ValueError(f"Module not found: {module_name}")
        return self.modules[module_name]
    
    def register_module(
        self,
        name: str,
        inputs: Dict[str, str],
        outputs: Dict[str, str],
        estimated_runtime_seconds: float = 10.0,
        estimated_memory_mb: int = 256,
        depends_on: Optional[List[str]] = None
    ):
        """Register a new module"""
        self.modules[name] = {
            "inputs": inputs,
            "outputs": outputs,
            "estimated_runtime_seconds": estimated_runtime_seconds,
            "estimated_memory_mb": estimated_memory_mb,
            "depends_on": depends_on or [],
        }


# ============================================================================
# DAG PLANNER
# ============================================================================

class DAGPlanner:
    """
    Builds execution DAG from ParsedIntent.
    
    Responsibilities:
    - Module selection
    - Dependency resolution
    - Topological ordering
    - Cycle detection
    - Data flow validation
    """
    
    def __init__(self, registry: Optional[ModuleRegistry] = None):
        self.registry = registry or ModuleRegistry()
    
    def plan(self, intent: ParsedIntent) -> ExecutionPlan:
        """
        Create execution plan (DAG) from parsed intent.
        
        Args:
            intent: ParsedIntent object
        
        Returns:
            ExecutionPlan with DAG nodes and edges
        """
        plan = ExecutionPlan(intent_id=intent.intent_id)
        
        # Step 1: Select modules
        modules = self._select_modules(intent)
        
        # Step 2: Build DAG nodes
        nodes = self._build_nodes(modules, intent)
        plan.nodes = nodes
        
        # Step 3: Resolve dependencies
        edges = self._resolve_dependencies(nodes)
        plan.edges = edges
        
        # Step 4: Topological sort
        topo_order, is_valid, errors = self._topological_sort(nodes, edges)
        plan.topological_order = topo_order
        plan.is_valid = is_valid
        plan.validation_errors = errors
        
        # Step 5: Estimate resources
        plan.estimated_total_runtime_seconds = self._estimate_runtime(nodes, topo_order)
        plan.estimated_peak_memory_mb = self._estimate_memory(nodes)
        
        return plan
    
    def _select_modules(self, intent: ParsedIntent) -> List[str]:
        """
        Select modules based on intent.
        
        Priority:
        1. Explicitly required modules
        2. Action-based defaults
        3. Pipeline-based additions
        """
        modules = []
        
        # Add explicitly required
        if intent.modules_required:
            modules.extend(intent.modules_required)
        else:
            # Use action-based defaults
            modules = self._default_modules_for_action(intent.action, intent.target_pipeline)
        
        # Remove forbidden modules
        modules = [m for m in modules if m not in intent.modules_forbidden]
        
        # Validate availability
        unavailable = [m for m in modules if not self.registry.is_available(m)]
        if unavailable:
            raise ValueError(f"Modules not available: {unavailable}")
        
        return modules
    
    def _default_modules_for_action(
        self,
        action: ActionType,
        pipeline: PipelineType
    ) -> List[str]:
        """Get default module chain for action"""
        
        chains = {
            ActionType.GENERATE_SPRITES: [
                "ExternalMeshIngestModule",
                "AssetQALintModule",
                "GameEngineValidationAgent",
                "PixelSynthCaptureModule",
            ],
            ActionType.INGEST_MESH: [
                "ExternalMeshIngestModule",
                "AssetQALintModule",
            ],
            ActionType.VALIDATE_ASSET: [
                "AssetQALintModule",
            ],
            ActionType.EXPORT_ASSET: [
                "ExportModule",
            ],
            ActionType.OPTIMIZE_MESH: [
                "MeshOptimizerModule",
                "AssetQALintModule",
            ],
        }
        
        return chains.get(action, [])
    
    def _build_nodes(
        self,
        modules: List[str],
        intent: ParsedIntent
    ) -> List[DAGNode]:
        """Build DAG nodes from module list"""
        nodes = []
        
        for i, module_name in enumerate(modules):
            metadata = self.registry.get_metadata(module_name)
            
            # Build node
            node = DAGNode(
                node_id=f"node_{i}_{module_name}",
                module_name=module_name,
                inputs=self._generate_inputs(module_name, i, intent),
                outputs=self._generate_outputs(module_name, i),
                estimated_runtime_seconds=metadata["estimated_runtime_seconds"],
                estimated_memory_mb=metadata["estimated_memory_mb"],
            )
            
            nodes.append(node)
        
        return nodes
    
    def _generate_inputs(
        self,
        module_name: str,
        node_index: int,
        intent: ParsedIntent
    ) -> Dict[str, any]:
        """Generate inputs for node"""
        
        if module_name == "ExternalMeshIngestModule":
            # First node gets file path from intent
            entity = intent.entities[0] if intent.entities else "default"
            return {
                "file_path": f"assets/{entity}.glb",
                "target_pipeline": intent.target_pipeline.value,
            }
        
        elif module_name == "AssetQALintModule":
            # Gets object from previous node
            return {
                "object": f"${{node_{node_index-1}_outputs.sanitized_object}}",
            }
        
        elif module_name == "GameEngineValidationAgent":
            # Gets object from ingest or QA
            return {
                "object": f"${{node_{node_index-1}_outputs.sanitized_object}}",
                "target_engine": self._get_constraint_value(intent, "target_engine", "gamemaker"),
            }
        
        elif module_name == "PixelSynthCaptureModule":
            # Gets object from validation
            return {
                "object": f"${{node_{node_index-1}_outputs.sanitized_object}}",
                "style": self._get_constraint_value(intent, "style", "pixel"),
            }
        
        elif module_name == "ExportModule":
            # Gets object from previous node
            return {
                "object": f"${{node_{node_index-1}_outputs.object}}",
                "format": "png",
            }
        
        else:
            # Generic: pass through from previous
            return {
                "object": f"${{node_{node_index-1}_outputs.object}}",
            }
    
    def _generate_outputs(self, module_name: str, node_index: int) -> Dict[str, str]:
        """Generate output names for node"""
        
        output_mappings = {
            "ExternalMeshIngestModule": {"sanitized_object": f"mesh_{node_index}"},
            "AssetQALintModule": {"qa_report": f"qa_report_{node_index}"},
            "GameEngineValidationAgent": {"validation_report": f"validation_{node_index}"},
            "PixelSynthCaptureModule": {"sprite_sheet": f"sprites_{node_index}.png"},
            "ExportModule": {"file_path": f"output_{node_index}.png"},
            "MeshOptimizerModule": {"optimized_object": f"optimized_mesh_{node_index}"},
        }
        
        return output_mappings.get(module_name, {"object": f"output_{node_index}"})
    
    def _get_constraint_value(
        self,
        intent: ParsedIntent,
        key: str,
        default: any
    ) -> any:
        """Get constraint value by key"""
        for constraint in intent.constraints:
            if constraint.key == key:
                return constraint.value
        return default
    
    def _resolve_dependencies(self, nodes: List[DAGNode]) -> List[Tuple[str, str]]:
        """
        Resolve dependencies between nodes based on data flow.
        
        Returns:
            List of edges (from_node_id, to_node_id)
        """
        edges = []
        
        # Simple sequential dependency (can be enhanced with smarter analysis)
        for i in range(1, len(nodes)):
            # Each node depends on previous node
            edges.append((nodes[i-1].node_id, nodes[i].node_id))
            nodes[i].depends_on.append(nodes[i-1].node_id)
        
        return edges
    
    def _topological_sort(
        self,
        nodes: List[DAGNode],
        edges: List[Tuple[str, str]]
    ) -> Tuple[List[str], bool, List[str]]:
        """
        Topological sort using Kahn's algorithm.
        
        Returns:
            (topological_order, is_valid, errors)
        """
        # Build adjacency list
        graph = defaultdict(list)
        in_degree = defaultdict(int)
        
        # Initialize all nodes
        for node in nodes:
            in_degree[node.node_id] = 0
        
        # Build graph
        for from_node, to_node in edges:
            graph[from_node].append(to_node)
            in_degree[to_node] += 1
        
        # Find nodes with no incoming edges
        queue = deque()
        for node in nodes:
            if in_degree[node.node_id] == 0:
                queue.append(node.node_id)
        
        # Kahn's algorithm
        topo_order = []
        while queue:
            node_id = queue.popleft()
            topo_order.append(node_id)
            
            for neighbor in graph[node_id]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        # Check for cycles
        if len(topo_order) != len(nodes):
            errors = ["Cycle detected in DAG - execution plan is invalid"]
            return [], False, errors
        
        return topo_order, True, []
    
    def _estimate_runtime(
        self,
        nodes: List[DAGNode],
        topo_order: List[str]
    ) -> float:
        """Estimate total runtime (sequential execution)"""
        total = 0.0
        for node_id in topo_order:
            node = next(n for n in nodes if n.node_id == node_id)
            total += node.estimated_runtime_seconds
        return total
    
    def _estimate_memory(self, nodes: List[DAGNode]) -> int:
        """Estimate peak memory (max of all nodes)"""
        return max(n.estimated_memory_mb for n in nodes) if nodes else 0


# ============================================================================
# DEPENDENCY RESOLVER
# ============================================================================

class DependencyResolver:
    """
    Advanced dependency resolution with data flow analysis.
    
    Handles:
    - Implicit dependencies (data flow)
    - Explicit dependencies (user-specified)
    - Parallel execution opportunities
    """
    
    def resolve(
        self,
        nodes: List[DAGNode],
        data_flow: Optional[Dict[str, str]] = None
    ) -> List[Tuple[str, str]]:
        """
        Resolve dependencies with data flow analysis.
        
        Args:
            nodes: List of DAG nodes
            data_flow: Optional explicit data flow mappings
        
        Returns:
            List of edges (from_node_id, to_node_id)
        """
        edges = []
        
        # Build producer/consumer mapping
        producers = {}  # output_name -> node_id
        
        for node in nodes:
            # Register producers
            for output_name in node.outputs.values():
                producers[output_name] = node.node_id
        
        # Find dependencies
        for node in nodes:
            for input_name, input_value in node.inputs.items():
                # Check if input references another node's output
                if isinstance(input_value, str) and "${" in input_value:
                    # Parse reference: ${node_X_outputs.sanitized_object}
                    referenced_node = self._extract_node_reference(input_value)
                    if referenced_node:
                        edges.append((referenced_node, node.node_id))
                        if referenced_node not in node.depends_on:
                            node.depends_on.append(referenced_node)
        
        return edges
    
    def _extract_node_reference(self, value: str) -> Optional[str]:
        """Extract node ID from reference string"""
        import re
        match = re.search(r'\$\{(node_\d+_[^.]+)', value)
        if match:
            return match.group(1)
        return None


# ============================================================================
# DATA FLOW VALIDATOR
# ============================================================================

class DataFlowValidator:
    """Validates data flow compatibility between nodes"""
    
    def __init__(self, registry: ModuleRegistry):
        self.registry = registry
    
    def validate(self, plan: ExecutionPlan) -> Tuple[bool, List[str]]:
        """
        Validate data flow in execution plan.
        
        Checks:
        - Output types match input types
        - All inputs are satisfied
        - No orphaned outputs
        
        Returns:
            (is_valid, errors)
        """
        errors = []
        
        # Build output registry
        outputs = {}  # output_name -> (node_id, type)
        
        for node in plan.nodes:
            metadata = self.registry.get_metadata(node.module_name)
            for output_name, output_value in node.outputs.items():
                output_type = metadata["outputs"].get(output_name, "any")
                outputs[output_value] = (node.node_id, output_type)
        
        # Validate inputs
        for node in plan.nodes:
            metadata = self.registry.get_metadata(node.module_name)
            
            for input_name, input_value in node.inputs.items():
                expected_type = metadata["inputs"].get(input_name, "any")
                
                # Check if input is a reference
                if isinstance(input_value, str) and "${" in input_value:
                    # Extract referenced output
                    referenced_output = self._extract_output_reference(input_value)
                    
                    if referenced_output not in outputs:
                        errors.append(
                            f"Node {node.node_id}: Input '{input_name}' references unknown output '{referenced_output}'"
                        )
                    else:
                        _, actual_type = outputs[referenced_output]
                        if not self._types_compatible(expected_type, actual_type):
                            errors.append(
                                f"Node {node.node_id}: Type mismatch - expected {expected_type}, got {actual_type}"
                            )
        
        return len(errors) == 0, errors
    
    def _extract_output_reference(self, value: str) -> Optional[str]:
        """Extract output name from reference string"""
        import re
        match = re.search(r'\$\{node_\d+_[^.]+\.([^}]+)\}', value)
        if match:
            return match.group(1)
        return None
    
    def _types_compatible(self, expected: str, actual: str) -> bool:
        """Check if types are compatible"""
        if expected == "any" or actual == "any":
            return True
        return expected == actual


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_execution_plan(intent: ParsedIntent) -> ExecutionPlan:
    """Quick plan creation"""
    planner = DAGPlanner()
    return planner.plan(intent)


def validate_plan(plan: ExecutionPlan) -> Tuple[bool, List[str]]:
    """Validate execution plan"""
    registry = ModuleRegistry()
    validator = DataFlowValidator(registry)
    return validator.validate(plan)
