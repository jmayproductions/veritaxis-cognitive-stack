"""
Workflow Orchestrator for AST Framework

Coordinates execution of all six prompts:
- PROMPT 1: Extract assumptions
- PROMPT 2: Compile logic
- PROMPT 3: Map failures
- PROMPT 4: Design degradation
- PROMPT 5: Define telemetry
- PROMPT 6: Compile contract

Supports:
- Full pipeline execution (messy idea → contract)
- Partial runs (step-by-step)
- Validation at each stage
- Artifact persistence
- Failure recovery
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional, Dict, List, Any
from datetime import datetime
from enum import Enum

# Configure logging
logger = logging.getLogger(__name__)

from .assumptions import AssumptionExtractor, AssumptionLedger
from .logic import LogicCompiler, LogicLedger
from .failures import FailureClassifier, FailureLedger
from .degradation import DegradationDesigner, DegradationLedger
from .telemetry import TelemetryDesigner, TelemetryLedger
from .contract import SystemContract
from .contract_compiler import ContractCompiler
from .contract_ledger import ContractLedger


class WorkflowStage(Enum):
    """Stages of the AST workflow"""
    INIT = "init"
    ASSUMPTIONS = "extract-assumptions"
    LOGIC = "compile-logic"
    FAILURES = "map-failures"
    DEGRADATION = "design-degradation"
    TELEMETRY = "define-telemetry"
    CONTRACT = "compile-contract"


class WorkflowMode(Enum):
    """Execution modes for workflow"""
    INTERACTIVE = "interactive"  # Stops after each stage, prompts for confirmation
    BATCH = "batch"             # Runs all stages without stopping
    STRICT = "strict"           # Batch mode + fails immediately on validation errors


class WorkflowState:
    """Tracks state of workflow execution"""
    
    def __init__(self, project_dir: str):
        self.project_dir = Path(project_dir)
        self.state_file = self.project_dir / "ast_state.json"
        self.state = self._load_state()
    
    def _load_state(self) -> Dict[str, Any]:
        """Load workflow state from disk"""
        try:
            if self.state_file.exists():
                with open(self.state_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load workflow state: {e}")
        
        return {
            "initialized": False,
            "stages_completed": [],
            "last_stage": None,
            "artifacts": {},
            "created_at": None,
            "updated_at": None
        }
    
    def save_state(self):
        """Save workflow state to disk"""
        try:
            self.state["updated_at"] = datetime.now().isoformat()
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.state_file, 'w') as f:
                json.dump(self.state, f, indent=2)
            logger.debug(f"Workflow state saved to {self.state_file}")
        except Exception as e:
            logger.error(f"Failed to save workflow state: {e}")
            raise ValueError(f"Cannot save workflow state: {e}")
    
    def mark_stage_complete(self, stage: WorkflowStage, artifact_path: str):
        """Mark a stage as completed"""
        if stage.value not in self.state["stages_completed"]:
            self.state["stages_completed"].append(stage.value)
        self.state["last_stage"] = stage.value
        self.state["artifacts"][stage.value] = artifact_path
        self.save_state()
    
    def is_stage_complete(self, stage: WorkflowStage) -> bool:
        """Check if a stage has been completed"""
        return stage.value in self.state["stages_completed"]
    
    def get_artifact_path(self, stage: WorkflowStage) -> Optional[str]:
        """Get path to artifact for a stage"""
        return self.state["artifacts"].get(stage.value)
    
    def reset(self):
        """Reset workflow state (keep directory structure)"""
        self.state = {
            "initialized": True,
            "stages_completed": [],
            "last_stage": None,
            "artifacts": {},
            "created_at": self.state.get("created_at"),
            "updated_at": datetime.now().isoformat()
        }
        self.save_state()


class WorkflowOrchestrator:
    """
    Orchestrates execution of AST pipeline
    
    Manages:
    - Stage execution order
    - Artifact persistence
    - Validation between stages
    - Failure recovery
    """
    
    def __init__(
        self,
        project_dir: str,
        api_key: str,
        mode: WorkflowMode = WorkflowMode.INTERACTIVE
    ):
        self.project_dir = Path(project_dir)
        self.api_key = api_key
        self.mode = mode
        self.state = WorkflowState(project_dir)
        
        # Initialize stage handlers
        self.assumption_extractor = AssumptionExtractor(api_key)
        self.logic_compiler = LogicCompiler(api_key)
        self.failure_classifier = FailureClassifier(api_key)
        self.degradation_designer = DegradationDesigner(api_key)
        self.telemetry_designer = TelemetryDesigner(api_key)
        self.contract_compiler = ContractCompiler()  # No API key - deterministic
    
    def initialize_project(self, force: bool = False) -> bool:
        """
        Initialize AST project directory structure
        
        Creates:
        /inputs         - Raw messy ideas
        /assumptions    - PROMPT 1 outputs
        /logic          - PROMPT 2 outputs
        /failures       - PROMPT 3 outputs
        /degraded_modes - PROMPT 4 outputs
        /telemetry      - PROMPT 5 outputs
        /contracts      - PROMPT 6 outputs
        /schemas        - JSON schemas
        /logs           - Execution logs
        
        Returns:
            bool: True if initialized successfully
        """
        if self.state.state["initialized"] and not force:
            return False
        
        # Create directory structure
        dirs = [
            "inputs",
            "assumptions",
            "logic",
            "failures",
            "degraded_modes",
            "telemetry",
            "contracts",
            "schemas",
            "logs"
        ]
        
        for dir_name in dirs:
            dir_path = self.project_dir / dir_name
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize ledgers
        self._initialize_ledgers()
        
        # Mark as initialized
        self.state.state["initialized"] = True
        self.state.state["created_at"] = datetime.now().isoformat()
        self.state.save_state()
        
        return True
    
    def _initialize_ledgers(self):
        """Initialize empty ledger files"""
        ledgers = {
            "assumptions/assumption_ledger.json": [],
            "logic/logic_ledger.json": [],
            "failures/failure_ledger.json": [],
            "degraded_modes/degradation_ledger.json": [],
            "telemetry/telemetry_ledger.json": [],
            "contracts/contract_ledger.json": []
        }
        
        for ledger_path, initial_value in ledgers.items():
            full_path = self.project_dir / ledger_path
            if not full_path.exists():
                with open(full_path, 'w') as f:
                    json.dump(initial_value, f, indent=2)
    
    def extract_assumptions(
        self,
        idea: str,
        feedback: Optional[str] = None
    ) -> str:
        """
        Run PROMPT 1: Extract assumptions from messy idea
        
        Args:
            idea: Raw product idea or description
            feedback: Optional feedback for refinement
        
        Returns:
            Path to assumption ledger
        """
        # Extract assumptions
        assumptions = self.assumption_extractor.extract_assumptions(idea, feedback)
        
        # Save to ledger
        ledger_path = self.project_dir / "assumptions" / "assumption_ledger.json"
        ledger = AssumptionLedger()
        
        if ledger_path.exists():
            ledger.load(str(ledger_path))
        
        for assumption in assumptions:
            ledger.add_assumption(assumption)
        
        ledger.save(str(ledger_path))
        
        # Mark stage complete
        self.state.mark_stage_complete(WorkflowStage.ASSUMPTIONS, str(ledger_path))
        
        return str(ledger_path)
    
    def compile_logic(self, assumption_ids: Optional[List[str]] = None) -> str:
        """
        Run PROMPT 2: Compile assumptions to executable logic
        
        Args:
            assumption_ids: Optional list of assumption IDs to compile
                           If None, compiles all assumptions
        
        Returns:
            Path to logic ledger
        """
        # Validate previous stage
        if not self.state.is_stage_complete(WorkflowStage.ASSUMPTIONS):
            raise ValueError("Must complete assumption extraction first")
        
        # Load assumptions
        assumption_ledger_path = self.state.get_artifact_path(WorkflowStage.ASSUMPTIONS)
        assumption_ledger = AssumptionLedger()
        assumption_ledger.load(assumption_ledger_path)
        
        # Get assumptions to compile
        if assumption_ids:
            assumptions = [assumption_ledger.get_assumption(aid) for aid in assumption_ids]
        else:
            assumptions = assumption_ledger.list_assumptions()
        
        # Compile to logic
        logic_ledger_path = self.project_dir / "logic" / "logic_ledger.json"
        logic_ledger = LogicLedger()
        
        if logic_ledger_path.exists():
            logic_ledger.load(str(logic_ledger_path))
        
        for assumption in assumptions:
            logic_obj = self.logic_compiler.compile_assumption(assumption)
            logic_ledger.add_logic(logic_obj)
        
        logic_ledger.save(str(logic_ledger_path))
        
        # Mark stage complete
        self.state.mark_stage_complete(WorkflowStage.LOGIC, str(logic_ledger_path))
        
        return str(logic_ledger_path)
    
    def map_failures(self) -> str:
        """
        Run PROMPT 3: Classify failures into taxonomy
        
        Returns:
            Path to failure ledger
        """
        # Validate previous stages
        if not self.state.is_stage_complete(WorkflowStage.LOGIC):
            raise ValueError("Must complete logic compilation first")
        
        # Load logic
        logic_ledger_path = self.state.get_artifact_path(WorkflowStage.LOGIC)
        logic_ledger = LogicLedger()
        logic_ledger.load(logic_ledger_path)
        
        # Classify failures
        failure_ledger_path = self.project_dir / "failures" / "failure_ledger.json"
        failure_ledger = FailureLedger()
        
        if failure_ledger_path.exists():
            failure_ledger.load(str(failure_ledger_path))
        
        for logic in logic_ledger.list_logic():
            taxonomy = self.failure_classifier.classify_failures(logic)
            failure_ledger.add_taxonomy(taxonomy)
        
        failure_ledger.save(str(failure_ledger_path))
        
        # Mark stage complete
        self.state.mark_stage_complete(WorkflowStage.FAILURES, str(failure_ledger_path))
        
        return str(failure_ledger_path)
    
    def design_degradation(self) -> str:
        """
        Run PROMPT 4: Design degradation strategies
        
        Returns:
            Path to degradation ledger
        """
        # Validate previous stages
        if not self.state.is_stage_complete(WorkflowStage.FAILURES):
            raise ValueError("Must complete failure mapping first")
        
        # Load failures
        failure_ledger_path = self.state.get_artifact_path(WorkflowStage.FAILURES)
        failure_ledger = FailureLedger()
        failure_ledger.load(failure_ledger_path)
        
        # Design degradation strategies
        degradation_ledger_path = self.project_dir / "degraded_modes" / "degradation_ledger.json"
        degradation_ledger = DegradationLedger()
        
        if degradation_ledger_path.exists():
            degradation_ledger.load(str(degradation_ledger_path))
        
        for taxonomy in failure_ledger.list_taxonomies():
            strategy = self.degradation_designer.design_strategy(taxonomy)
            degradation_ledger.add_strategy(strategy)
        
        degradation_ledger.save(str(degradation_ledger_path))
        
        # Mark stage complete
        self.state.mark_stage_complete(WorkflowStage.DEGRADATION, str(degradation_ledger_path))
        
        return str(degradation_ledger_path)
    
    def define_telemetry(self) -> str:
        """
        Run PROMPT 5: Define telemetry and observability
        
        Returns:
            Path to telemetry ledger
        """
        # Validate previous stages
        if not self.state.is_stage_complete(WorkflowStage.LOGIC):
            raise ValueError("Must complete logic compilation first")
        if not self.state.is_stage_complete(WorkflowStage.FAILURES):
            raise ValueError("Must complete failure mapping first")
        
        # Load required artifacts
        logic_ledger_path = self.state.get_artifact_path(WorkflowStage.LOGIC)
        logic_ledger = LogicLedger()
        logic_ledger.load(logic_ledger_path)
        
        failure_ledger_path = self.state.get_artifact_path(WorkflowStage.FAILURES)
        failure_ledger = FailureLedger()
        failure_ledger.load(failure_ledger_path)
        
        # Degradation is optional for telemetry
        degradation_strategies = []
        if self.state.is_stage_complete(WorkflowStage.DEGRADATION):
            degradation_ledger_path = self.state.get_artifact_path(WorkflowStage.DEGRADATION)
            degradation_ledger = DegradationLedger()
            degradation_ledger.load(degradation_ledger_path)
            degradation_strategies = degradation_ledger.list_strategies()
        
        # Design telemetry
        telemetry_ledger_path = self.project_dir / "telemetry" / "telemetry_ledger.json"
        telemetry_ledger = TelemetryLedger()
        
        if telemetry_ledger_path.exists():
            telemetry_ledger.load(str(telemetry_ledger_path))
        
        all_logic = logic_ledger.list_logic()
        all_failures = failure_ledger.list_taxonomies()
        
        telemetry = self.telemetry_designer.design_telemetry(
            all_logic,
            all_failures,
            degradation_strategies
        )
        telemetry_ledger.add_telemetry(telemetry)
        
        telemetry_ledger.save(str(telemetry_ledger_path))
        
        # Mark stage complete
        self.state.mark_stage_complete(WorkflowStage.TELEMETRY, str(telemetry_ledger_path))
        
        return str(telemetry_ledger_path)
    
    def compile_contract(
        self,
        system_name: str,
        version: str,
        purpose: str,
        owner: str
    ) -> str:
        """
        Run PROMPT 6: Compile system contract
        
        Args:
            system_name: Name of the system
            version: Semantic version (e.g., "1.0.0")
            purpose: Brief purpose statement
            owner: System owner/team
        
        Returns:
            Path to contract ledger
        """
        # Validate all previous stages
        required_stages = [
            WorkflowStage.ASSUMPTIONS,
            WorkflowStage.LOGIC,
            WorkflowStage.FAILURES
        ]
        
        for stage in required_stages:
            if not self.state.is_stage_complete(stage):
                raise ValueError(f"Must complete {stage.value} first")
        
        # Load all artifacts
        assumption_ledger = AssumptionLedger()
        assumption_ledger.load(self.state.get_artifact_path(WorkflowStage.ASSUMPTIONS))
        
        logic_ledger = LogicLedger()
        logic_ledger.load(self.state.get_artifact_path(WorkflowStage.LOGIC))
        
        failure_ledger = FailureLedger()
        failure_ledger.load(self.state.get_artifact_path(WorkflowStage.FAILURES))
        
        # Optional stages
        degradation_strategies = []
        if self.state.is_stage_complete(WorkflowStage.DEGRADATION):
            degradation_ledger = DegradationLedger()
            degradation_ledger.load(self.state.get_artifact_path(WorkflowStage.DEGRADATION))
            degradation_strategies = degradation_ledger.list_strategies()
        
        telemetry_domains = []
        if self.state.is_stage_complete(WorkflowStage.TELEMETRY):
            telemetry_ledger = TelemetryLedger()
            telemetry_ledger.load(self.state.get_artifact_path(WorkflowStage.TELEMETRY))
            telemetry_domains = telemetry_ledger.list_telemetry()
        
        # Compile contract
        contract = self.contract_compiler.compile(
            system_name=system_name,
            version=version,
            purpose=purpose,
            owner=owner,
            assumptions=assumption_ledger.list_assumptions(),
            logic=logic_ledger.list_logic(),
            failures=failure_ledger.list_taxonomies(),
            degradation_strategies=degradation_strategies,
            telemetry_domains=telemetry_domains
        )
        
        # Validate contract
        validation_errors = self.contract_compiler.validate_contract(contract)
        if validation_errors and self.mode == WorkflowMode.STRICT:
            raise ValueError(f"Contract validation failed: {validation_errors}")
        
        # Save to ledger
        contract_ledger_path = self.project_dir / "contracts" / "contract_ledger.json"
        contract_ledger = ContractLedger(str(contract_ledger_path))
        contract_ledger.add_contract(contract)
        contract_ledger.save()
        
        # Mark stage complete
        self.state.mark_stage_complete(WorkflowStage.CONTRACT, str(contract_ledger_path))
        
        return str(contract_ledger_path)
    
    def validate_stage(self, stage: WorkflowStage) -> List[str]:
        """
        Validate artifacts at a specific stage
        
        Returns:
            List of validation errors (empty if valid)
        """
        if not self.state.is_stage_complete(stage):
            return [f"Stage {stage.value} not complete"]
        
        errors = []
        artifact_path = self.state.get_artifact_path(stage)
        
        if not Path(artifact_path).exists():
            errors.append(f"Artifact not found: {artifact_path}")
            return errors
        
        # Stage-specific validation
        if stage == WorkflowStage.ASSUMPTIONS:
            ledger = AssumptionLedger()
            ledger.load(artifact_path)
            assumptions = ledger.list_assumptions()
            if not assumptions:
                errors.append("No assumptions found in ledger")
        
        elif stage == WorkflowStage.LOGIC:
            ledger = LogicLedger()
            ledger.load(artifact_path)
            logic = ledger.list_logic()
            if not logic:
                errors.append("No logic found in ledger")
        
        elif stage == WorkflowStage.CONTRACT:
            ledger = ContractLedger(artifact_path)
            contract = ledger.get_latest()
            if contract:
                validation_errors = contract.validate_consistency()
                errors.extend(validation_errors)
        
        return errors
    
    def run_full_pipeline(
        self,
        idea: str,
        system_name: str,
        version: str,
        purpose: str,
        owner: str,
        feedback: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Run complete AST pipeline from idea to contract
        
        Returns:
            Dict mapping stage names to artifact paths
        """
        artifacts = {}
        
        # Stage 1: Extract assumptions
        artifacts["assumptions"] = self.extract_assumptions(idea, feedback)
        
        # Stage 2: Compile logic
        artifacts["logic"] = self.compile_logic()
        
        # Stage 3: Map failures
        artifacts["failures"] = self.map_failures()
        
        # Stage 4: Design degradation (optional but recommended)
        try:
            artifacts["degradation"] = self.design_degradation()
        except Exception as e:
            if self.mode == WorkflowMode.STRICT:
                raise
            artifacts["degradation"] = None
        
        # Stage 5: Define telemetry (optional but recommended)
        try:
            artifacts["telemetry"] = self.define_telemetry()
        except Exception as e:
            if self.mode == WorkflowMode.STRICT:
                raise
            artifacts["telemetry"] = None
        
        # Stage 6: Compile contract
        artifacts["contract"] = self.compile_contract(
            system_name=system_name,
            version=version,
            purpose=purpose,
            owner=owner
        )
        
        return artifacts
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current workflow status
        
        Returns:
            Dict with workflow state information
        """
        return {
            "initialized": self.state.state["initialized"],
            "stages_completed": self.state.state["stages_completed"],
            "last_stage": self.state.state["last_stage"],
            "mode": self.mode.value,
            "created_at": self.state.state.get("created_at"),
            "updated_at": self.state.state.get("updated_at"),
            "artifacts": self.state.state["artifacts"]
        }
