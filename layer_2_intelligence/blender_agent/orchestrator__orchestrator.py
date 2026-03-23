"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: Main Orchestrator Class
Production-grade orchestration control plane for Blender pipeline.

This is the main entry point that coordinates all 6 phases:
1. Intent Parsing
2. DAG Planning
3. Dry-Run Validation
4. Deterministic Execution
5. Failure Handling
6. Audit Reporting
"""

from typing import Optional, Dict, Any
from orchestrator_schemas import (
    ParsedIntent, ExecutionPlan, DryRunReport, ExecutionReport, AuditReport
)
from intent_parser import IntentParser
from dag_planner import DAGPlanner, ModuleRegistry
from dry_run_validator import DryRunValidator, PolicyEnforcer
from dag_executor import DAGExecutor, ExecutionContext, CheckpointManager
from failure_handler import FailureHandler
from audit_reporter import AuditReportGenerator
from pathlib import Path


# ============================================================================
# MAIN ORCHESTRATOR
# ============================================================================

class IntentPlanExecuteOrchestrator:
    """
    Main orchestrator for Intent-Plan-Execute workflow.
    
    Philosophy:
    - LLMs interpret intent → produce plan
    - Orchestrator validates → executes deterministically
    - Failures are structured and auditable
    - Determinism by default
    
    Usage:
        orchestrator = IntentPlanExecuteOrchestrator()
        result = orchestrator.orchestrate("Create pixel sprites for hero")
    """
    
    def __init__(
        self,
        working_directory: str = "/tmp/orchestrator",
        registry: Optional[ModuleRegistry] = None,
        enforcer: Optional[PolicyEnforcer] = None
    ):
        """
        Initialize orchestrator.
        
        Args:
            working_directory: Directory for checkpoints and outputs
            registry: Optional custom module registry
            enforcer: Optional custom policy enforcer
        """
        self.working_directory = Path(working_directory)
        self.working_directory.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.intent_parser = IntentParser()
        self.dag_planner = DAGPlanner(registry)
        self.dry_run_validator = DryRunValidator(registry, enforcer)
        self.dag_executor = DAGExecutor()
        
        self.checkpoint_manager = CheckpointManager(
            str(self.working_directory / "checkpoints")
        )
        self.failure_handler = FailureHandler(self.checkpoint_manager)
        self.audit_generator = AuditReportGenerator()
        
        # Configuration
        self.auto_dry_run = True  # Always dry-run before execution
        self.determinism_mode = True
    
    def orchestrate(
        self,
        raw_intent: str,
        runtime_budget: Optional[int] = None,
        memory_budget: Optional[int] = None,
        dry_run_only: bool = False
    ) -> Dict[str, Any]:
        """
        Complete orchestration workflow from intent to audit.
        
        Args:
            raw_intent: Natural language intent or JSON string
            runtime_budget: Optional runtime limit (seconds)
            memory_budget: Optional memory limit (MB)
            dry_run_only: If True, stop after dry-run validation
        
        Returns:
            Dict with all phases: {
                "parsed_intent": ParsedIntent,
                "execution_plan": ExecutionPlan,
                "dry_run_report": DryRunReport,
                "execution_report": ExecutionReport,  # if executed
                "audit_report": AuditReport,  # if executed
                "success": bool
            }
        """
        result = {
            "success": False,
            "parsed_intent": None,
            "execution_plan": None,
            "dry_run_report": None,
            "execution_report": None,
            "audit_report": None,
        }
        
        try:
            # PHASE 1: Intent Parsing
            print("🔍 Phase 1: Parsing intent...")
            parsed_intent = self.intent_parser.parse(raw_intent)
            result["parsed_intent"] = parsed_intent
            
            print(f"   ✓ Action: {parsed_intent.action.value}")
            print(f"   ✓ Pipeline: {parsed_intent.target_pipeline.value}")
            print(f"   ✓ Entities: {', '.join(parsed_intent.entities)}")
            print(f"   ✓ Confidence: {parsed_intent.confidence:.2f}")
            
            if parsed_intent.ambiguities:
                print(f"   ⚠️  Ambiguities: {len(parsed_intent.ambiguities)}")
                for amb in parsed_intent.ambiguities:
                    print(f"      - {amb}")
            
            # PHASE 2: Execution Planning
            print("\n📐 Phase 2: Building execution plan (DAG)...")
            execution_plan = self.dag_planner.plan(parsed_intent)
            result["execution_plan"] = execution_plan
            
            print(f"   ✓ Nodes: {len(execution_plan.nodes)}")
            print(f"   ✓ Edges: {len(execution_plan.edges)}")
            print(f"   ✓ Valid: {execution_plan.is_valid}")
            print(f"   ✓ Estimated runtime: {execution_plan.estimated_total_runtime_seconds:.1f}s")
            print(f"   ✓ Estimated memory: {execution_plan.estimated_peak_memory_mb}MB")
            
            if not execution_plan.is_valid:
                print(f"   ❌ Validation errors:")
                for error in execution_plan.validation_errors:
                    print(f"      - {error}")
                return result
            
            # PHASE 3: Dry-Run Validation (MANDATORY)
            print("\n✅ Phase 3: Dry-run validation (mandatory)...")
            dry_run_report = self.dry_run_validator.validate(
                execution_plan,
                runtime_budget,
                memory_budget
            )
            result["dry_run_report"] = dry_run_report
            
            print(f"   ✓ Plan valid: {dry_run_report.plan_valid}")
            print(f"   ✓ Ready for execution: {dry_run_report.ready_for_execution}")
            print(f"   ✓ Blocking issues: {len(dry_run_report.blocking_issues)}")
            print(f"   ✓ Warnings: {len(dry_run_report.warnings)}")
            
            if dry_run_report.blocking_issues:
                print(f"   ❌ Blocking issues detected:")
                for issue in dry_run_report.blocking_issues:
                    print(f"      - [{issue.severity}] {issue.message}")
                    if issue.remediation:
                        print(f"        → {issue.remediation}")
                return result
            
            if dry_run_report.warnings:
                print(f"   ⚠️  Warnings:")
                for warning in dry_run_report.warnings:
                    print(f"      - {warning.message}")
            
            if dry_run_only:
                print("\n🏁 Dry-run complete (execution skipped)")
                result["success"] = True
                return result
            
            if not dry_run_report.ready_for_execution:
                print("\n❌ Not ready for execution (see dry-run report)")
                return result
            
            # PHASE 4: Deterministic Execution
            print("\n⚙️  Phase 4: Executing DAG...")
            execution_report = self.dag_executor.execute(
                execution_plan,
                dry_run_report,
                str(self.working_directory)
            )
            result["execution_report"] = execution_report
            
            print(f"   ✓ Status: {execution_report.status.value}")
            print(f"   ✓ Successful nodes: {execution_report.successful_nodes}")
            print(f"   ✓ Failed nodes: {execution_report.failed_nodes}")
            print(f"   ✓ Total duration: {execution_report.total_duration_seconds:.1f}s")
            
            if execution_report.failure_diagnostic:
                print(f"\n   ❌ Execution failed:")
                diag = execution_report.failure_diagnostic
                print(f"      Type: {diag.failure_type.value}")
                print(f"      Node: {diag.failed_node_id} ({diag.failed_module})")
                print(f"      Root cause: {diag.root_cause}")
                print(f"      Remediation:")
                for step in diag.remediation_steps:
                    print(f"         - {step}")
                
                if diag.rollback_succeeded:
                    print(f"      ✓ Rollback succeeded to {diag.rollback_checkpoint_id}")
                
                return result
            
            # PHASE 5: Audit Reporting
            print("\n📊 Phase 6: Generating audit report...")
            
            # Create execution context for audit
            context = ExecutionContext(
                execution_id=execution_report.execution_id,
                working_directory=str(self.working_directory)
            )
            
            audit_report = self.audit_generator.generate(
                execution_report,
                execution_plan,
                context
            )
            result["audit_report"] = audit_report
            
            print(f"   ✓ Audit ID: {audit_report.audit_id}")
            print(f"   ✓ Asset lineage entries: {len(audit_report.asset_lineage)}")
            print(f"   ✓ Output artifacts: {len(audit_report.output_artifacts)}")
            print(f"   ✓ Determinism verified: {audit_report.determinism_verified}")
            print(f"   ✓ Determinism hash: {audit_report.determinism_hash[:24]}...")
            
            # Success!
            result["success"] = True
            print("\n✅ Orchestration complete!")
            
        except Exception as e:
            print(f"\n❌ Orchestration failed: {str(e)}")
            import traceback
            traceback.print_exc()
        
        return result
    
    def parse_only(self, raw_intent: str) -> ParsedIntent:
        """Parse intent without planning or execution"""
        return self.intent_parser.parse(raw_intent)
    
    def plan_only(
        self,
        parsed_intent: ParsedIntent
    ) -> ExecutionPlan:
        """Create execution plan without validation or execution"""
        return self.dag_planner.plan(parsed_intent)
    
    def dry_run_only(
        self,
        execution_plan: ExecutionPlan,
        runtime_budget: Optional[int] = None,
        memory_budget: Optional[int] = None
    ) -> DryRunReport:
        """Validate plan without execution"""
        return self.dry_run_validator.validate(
            execution_plan,
            runtime_budget,
            memory_budget
        )
    
    def execute_only(
        self,
        execution_plan: ExecutionPlan,
        dry_run_report: DryRunReport
    ) -> ExecutionReport:
        """Execute plan (assumes already validated)"""
        if not dry_run_report.ready_for_execution:
            raise ValueError("Plan not ready for execution - check dry-run report")
        
        return self.dag_executor.execute(
            execution_plan,
            dry_run_report,
            str(self.working_directory)
        )


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def orchestrate(
    raw_intent: str,
    runtime_budget: Optional[int] = None,
    memory_budget: Optional[int] = None
) -> Dict[str, Any]:
    """Quick orchestration"""
    orchestrator = IntentPlanExecuteOrchestrator()
    return orchestrator.orchestrate(raw_intent, runtime_budget, memory_budget)


def dry_run(raw_intent: str) -> DryRunReport:
    """Quick dry-run validation"""
    orchestrator = IntentPlanExecuteOrchestrator()
    result = orchestrator.orchestrate(raw_intent, dry_run_only=True)
    return result["dry_run_report"]
