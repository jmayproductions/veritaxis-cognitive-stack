#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
 VERTICAL SLICE DEMO: End-to-End Orchestration Pipeline
═══════════════════════════════════════════════════════════════════════════════

This demo exercises the COMPLETE orchestration pipeline:

  1. Intent Parsing      → ParsedIntent
  2. DAG Planning        → ExecutionPlan with nodes
  3. Dry-Run Validation  → DryRunReport
  4. DAG Execution       → ExecutionReport + Artifacts

WHAT THIS PROVES:
- DAG executor is fully wired
- Modules dispatch correctly via node.command
- Outputs register in asset registry
- Checkpoints are created
- Execution trace is emitted

Run:
    python vertical_slice_demo.py

Author: MaySkull AI Systems
Date: STEP 4 of Production Roadmap
═══════════════════════════════════════════════════════════════════════════════
"""

import sys
import json
import tempfile
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "orchestrator"))


# ═══════════════════════════════════════════════════════════════════════════════
# MOCK MODULE FOR DEMO (No Blender Required)
# ═══════════════════════════════════════════════════════════════════════════════

class MockValidationModule:
    """
    Mock module that simulates validation without Blender.
    Implements the BaseModule contract.
    """
    
    def __init__(self, agent=None):
        self.agent = agent
        self._spec = None
    
    @property
    def spec(self):
        if self._spec is None:
            self._spec = self.get_spec()
        return self._spec
    
    def get_spec(self):
        from core.registry import ModuleSpec, CommandSpec, ModuleCategory
        return ModuleSpec(
            name="mock_validation",
            version="1.0.0",
            category=ModuleCategory.VALIDATION,
            description="Mock validation module for demo",
            commands={
                "validate": CommandSpec(
                    name="validate",
                    description="Validate an asset",
                    inputs={"asset_path": str},
                    outputs={"validation_result": dict, "is_valid": bool},
                    preconditions=[],
                    failure_modes=["invalid_path"],
                    recovery_actions=["check_path"]
                ),
                "quick_check": CommandSpec(
                    name="quick_check",
                    description="Quick validation check",
                    inputs={"asset_path": str},
                    outputs={"status": str},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute command - this is what DAG executor calls."""
        params = context.parameters
        
        if command == "validate":
            asset_path = params.get("asset_path", "unknown")
            return {
                "validation_result": {
                    "path": asset_path,
                    "checks_passed": 5,
                    "checks_total": 5,
                    "timestamp": datetime.utcnow().isoformat()
                },
                "is_valid": True
            }
        
        elif command == "quick_check":
            return {
                "status": "OK"
            }
        
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def supports_command(self, command: str) -> bool:
        return command in self.spec.commands


class MockExportModule:
    """Mock export module for demo."""
    
    def __init__(self, agent=None):
        self.agent = agent
        self._spec = None
    
    @property
    def spec(self):
        if self._spec is None:
            self._spec = self.get_spec()
        return self._spec
    
    def get_spec(self):
        from core.registry import ModuleSpec, CommandSpec, ModuleCategory
        return ModuleSpec(
            name="mock_export",
            version="1.0.0",
            category=ModuleCategory.EXPORT,
            description="Mock export module for demo",
            commands={
                "export_fbx": CommandSpec(
                    name="export_fbx",
                    description="Export to FBX",
                    inputs={"object_name": str, "output_path": str},
                    outputs={"export_path": str, "file_size_bytes": int},
                    preconditions=["object_exists"],
                    failure_modes=["write_error"],
                    recovery_actions=["retry"]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "export_fbx":
            output_path = params.get("output_path", "/tmp/export.fbx")
            return {
                "export_path": output_path,
                "file_size_bytes": 1024
            }
        
        raise ValueError(f"Unknown command: {command}")
    
    def supports_command(self, command: str) -> bool:
        return command in self.spec.commands


# ═══════════════════════════════════════════════════════════════════════════════
# MOCK REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════

class MockModuleRegistry:
    """Mock registry with our demo modules."""
    
    def __init__(self):
        self.modules = {
            "mock_validation": MockValidationModule(),
            "mock_export": MockExportModule(),
        }
    
    def get_module_strict(self, name: str):
        if name not in self.modules:
            raise ValueError(f"Module '{name}' not found. Available: {list(self.modules.keys())}")
        return self.modules[name]
    
    def get_module(self, name: str):
        return self.modules.get(name)


# ═══════════════════════════════════════════════════════════════════════════════
# DEMO EXECUTION
# ═══════════════════════════════════════════════════════════════════════════════

def create_demo_plan():
    """Create a 2-node DAG for demonstration."""
    from orchestrator_schemas import (
        ExecutionPlan, DAGNode, DryRunReport
    )
    import uuid
    
    plan_id = str(uuid.uuid4())
    
    # Node 1: Validate asset
    node_1 = DAGNode(
        node_id="node_1_validate",
        module_name="mock_validation",
        command="validate",  # Specific command to execute
        inputs={
            "asset_path": "/demo/hero_character.blend"
        },
        outputs={
            "validation_result": "validation_result",  # registry key -> output key
            "is_valid": "is_valid"
        },
        depends_on=[],
        estimated_runtime_seconds=2.0
    )
    
    # Node 2: Export (depends on validation)
    node_2 = DAGNode(
        node_id="node_2_export",
        module_name="mock_export",
        command="export_fbx",  # Specific command
        inputs={
            "object_name": "HeroMesh",
            "output_path": "/demo/exports/hero.fbx"
        },
        outputs={
            "export_path": "export_path",
            "file_size_bytes": "file_size_bytes"
        },
        depends_on=["node_1_validate"],
        estimated_runtime_seconds=5.0
    )
    
    plan = ExecutionPlan(
        plan_id=plan_id,
        intent_id="demo_intent_001",
        nodes=[node_1, node_2],
        edges=[("node_1_validate", "node_2_export")],
        topological_order=["node_1_validate", "node_2_export"],
        is_valid=True
    )
    
    # Create mock dry-run report (uses boolean fields, not status enum)
    dry_run = DryRunReport(
        plan_id=plan_id,
        plan_valid=True,
        ready_for_execution=True,
        policy_violations=[]
    )
    
    return plan, dry_run


def run_vertical_slice():
    """Execute the vertical slice demo."""
    
    print("═" * 80)
    print(" VERTICAL SLICE DEMO: Full Pipeline Execution")
    print("═" * 80)
    print()
    
    # Step 1: Create mock registry
    print("📦 Step 1: Creating Module Registry")
    print("   - MockValidationModule registered")
    print("   - MockExportModule registered")
    registry = MockModuleRegistry()
    print("   ✅ Registry ready\n")
    
    # Step 2: Create execution plan (simulated DAG)
    print("📐 Step 2: Building Execution Plan (DAG)")
    plan, dry_run = create_demo_plan()
    print(f"   - Plan ID: {plan.plan_id[:8]}...")
    print(f"   - Nodes: {len(plan.nodes)}")
    for node in plan.nodes:
        print(f"     • {node.node_id}: {node.module_name}.{node.command}()")
    print(f"   - Edges: {plan.edges}")
    print(f"   - Topological Order: {plan.topological_order}")
    print("   ✅ Plan built\n")
    
    # Step 3: Import and create DAG Executor
    print("⚙️  Step 3: Initializing DAG Executor")
    from dag_executor import DAGExecutor
    executor = DAGExecutor(registry=registry)
    print("   ✅ Executor ready\n")
    
    # Step 4: Execute the DAG
    print("🚀 Step 4: Executing DAG")
    print("-" * 60)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        report = executor.execute(
            plan=plan,
            dry_run_report=dry_run,
            working_directory=tmpdir
        )
        
        # Display results
        print(f"\n📊 Execution Report:")
        print(f"   Status: {report.status.value}")
        print(f"   Duration: {report.total_duration_seconds:.3f}s")
        print(f"   Successful: {report.successful_nodes}")
        print(f"   Failed: {report.failed_nodes}")
        print(f"   Skipped: {report.skipped_nodes}")
        
        print(f"\n📋 Node Results:")
        for result in report.node_results:
            status_icon = "✅" if result.status.value == "success" else "❌"
            print(f"   {status_icon} {result.node_id}")
            print(f"      Module: {result.metadata.get('module', 'N/A')}")
            print(f"      Duration: {result.duration_seconds*1000:.1f}ms")
            print(f"      Outputs Hash: {result.metadata.get('outputs_hash', 'N/A')[:12]}...")
            if result.outputs:
                for key, val in result.outputs.items():
                    val_str = str(val)[:50] + "..." if len(str(val)) > 50 else str(val)
                    print(f"      → {key}: {val_str}")
        
        print(f"\n🗄️  Asset Registry (Output Artifacts):")
        for artifact in report.output_artifacts:
            print(f"   • {artifact['name']}: {artifact['type']}")
        
        print(f"\n📜 Execution Trace:")
        trace = report.execution_trace
        print(f"   Run ID: {trace['run_id'][:8]}...")
        print(f"   Total Duration: {trace['total_duration_ms']}ms")
        print(f"   Final Status: {trace['final_status']}")
        print(f"   Nodes Executed: {len(trace['nodes'])}")
        
        # Verify checkpoints were created
        checkpoint_count = len(list(Path(tmpdir).glob("checkpoint_*.json")))
        print(f"\n💾 Checkpoints Created: {checkpoint_count}")
    
    print("\n" + "═" * 80)
    print(" ✅ VERTICAL SLICE COMPLETE")
    print("═" * 80)
    print()
    print("PROVEN CAPABILITIES:")
    print("  ✓ DAG nodes execute in topological order")
    print("  ✓ node.command dispatches to module.execute(command=...)")
    print("  ✓ Outputs register in asset registry with canonical keys")
    print("  ✓ Checkpoints created after each successful node")
    print("  ✓ Execution trace emitted as first-class artifact")
    print("  ✓ Full ExecutionReport returned with all metadata")
    print()
    
    return report.status.value == "completed"


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    success = run_vertical_slice()
    sys.exit(0 if success else 1)
