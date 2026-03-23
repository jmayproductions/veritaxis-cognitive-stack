"""
🤖 XCODER Autonomous Agent
===========================

The intelligent agent that orchestrates the complete Windows-to-iOS/Mac
porting pipeline autonomously.

PIPELINE:
    ANALYZE → PLAN → TRANSLATE → GENERATE → BUILD → TEST → REFINE

This agent can:
    ✅ Analyze Windows source projects automatically
    ✅ Create intelligent porting plans
    ✅ Translate code with pattern matching + LLM
    ✅ Generate complete Xcode projects
    ✅ Build and test on simulators
    ✅ Iterate on failures with self-healing
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable, Set
from pathlib import Path
from datetime import datetime
from enum import Enum
import time
import json
import logging

from .models import (
    SourceProject, TargetProject, CodeUnit, PortingPlan, PortingStep,
    PortingResult, PortingStatus, PortingConfig, XcodeConfig, BuildConfig,
    PlatformType, LanguageType, UIFramework, ComplexityLevel, Dependency
)
from .analyzer import (
    SourceAnalyzer, DependencyMapper, CodePatternDetector, ComplexityEstimator
)
from .translator import (
    CodeTranslator, SwiftTranslator, UITranslator, APITranslator
)
from .generator import (
    XcodeProjectGenerator, SwiftCodeGenerator, UICodeGenerator,
    AssetCatalogGenerator, InfoPlistGenerator
)
from .builder import (
    XcodeBuildManager, SimulatorManager, TestRunner, BuildResult, BuildStatus
)
from .debug_harness import (
    DebugLogger, DebugLevel, TestHarness, Validator, SafeExecutor,
    ValidationError, TestFailureError
)


logger = logging.getLogger(__name__)


# =============================================================================
# AGENT STATE
# =============================================================================

class AgentPhase(Enum):
    """Current phase of the porting agent."""
    IDLE = "idle"
    ANALYZING = "analyzing"
    PLANNING = "planning"
    TRANSLATING = "translating"
    GENERATING = "generating"
    BUILDING = "building"
    TESTING = "testing"
    REFINING = "refining"
    COMPLETED = "completed"
    FAILED = "failed"


class ExitReason(Enum):
    """Why the agent stopped."""
    COMPLETED = "completed"
    MAX_ITERATIONS = "max_iterations"
    BUILD_SUCCESS = "build_success"
    HUMAN_APPROVAL = "human_approval_required"
    UNRECOVERABLE_ERROR = "unrecoverable_error"
    USER_CANCELLED = "user_cancelled"


@dataclass
class AgentState:
    """Complete state of the porting agent."""
    # Goal
    source_path: Path = field(default_factory=Path)
    output_path: Path = field(default_factory=Path)
    target_platform: PlatformType = PlatformType.IOS
    
    # Phase tracking
    phase: AgentPhase = AgentPhase.IDLE
    current_step: int = 0
    total_steps: int = 0
    
    # Projects
    source_project: Optional[SourceProject] = None
    target_project: Optional[TargetProject] = None
    porting_plan: Optional[PortingPlan] = None
    
    # Translation state
    translated_units: List[CodeUnit] = field(default_factory=list)
    translation_errors: List[str] = field(default_factory=list)
    
    # Build state
    build_attempts: int = 0
    max_build_attempts: int = 5
    last_build_result: Optional[BuildResult] = None
    
    # Iteration tracking
    iteration: int = 0
    max_iterations: int = 20
    
    # Completion
    done: bool = False
    exit_reason: Optional[ExitReason] = None
    
    # History
    action_history: List[Dict[str, Any]] = field(default_factory=list)
    
    # Timestamps
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    def log_action(self, action: str, result: str, data: Any = None):
        """Log an agent action."""
        self.action_history.append({
            "iteration": self.iteration,
            "phase": self.phase.value,
            "action": action,
            "result": result,
            "data": data,
            "timestamp": datetime.now().isoformat(),
        })
    
    @property
    def duration_seconds(self) -> float:
        """Get agent run duration."""
        end = self.completed_at or datetime.now()
        return (end - self.started_at).total_seconds()


# =============================================================================
# PORTING PLANNER
# =============================================================================

class PortingPlanner:
    """
    Creates intelligent porting plans based on source analysis.
    """
    
    def __init__(
        self,
        llm_func: Optional[Callable[[str], str]] = None,
    ):
        self.llm_func = llm_func
        self.pattern_detector = CodePatternDetector()
        self.complexity_estimator = ComplexityEstimator()
    
    def create_plan(
        self,
        source: SourceProject,
        config: PortingConfig,
    ) -> PortingPlan:
        """
        Create a porting plan for the source project.
        
        Args:
            source: Analyzed source project
            config: Porting configuration
        """
        plan = PortingPlan(
            source=source,
            target_platform=config.target_platform,
            target_ui=config.target_ui,
        )
        
        # Detect patterns
        detected_patterns = self.pattern_detector.detect_patterns(source)
        
        # Map dependencies
        dep_mapper = DependencyMapper()
        resolved_deps, unresolved_deps = dep_mapper.map_all_dependencies(
            source.dependencies, source.primary_language
        )
        plan.required_packages = resolved_deps
        
        # Add unresolved dependencies to high-risk items
        for dep in unresolved_deps:
            plan.high_risk_items.append(
                f"No Apple equivalent for dependency: {dep.name}"
            )
        
        # Generate steps
        plan.steps = self._generate_steps(source, config, detected_patterns)
        
        # Estimate time
        effort = self.complexity_estimator.estimate_effort(source)
        plan.total_estimated_minutes = int(effort["total_hours"] * 60)
        
        # Get porting notes from patterns
        for note in self.pattern_detector.get_porting_notes(detected_patterns):
            if "NATIVE_APIS" in note or "EXTREME" in note:
                plan.high_risk_items.append(note)
            else:
                plan.manual_review_items.append(note)
        
        return plan
    
    def _generate_steps(
        self,
        source: SourceProject,
        config: PortingConfig,
        patterns: Dict[str, List[str]],
    ) -> List[PortingStep]:
        """Generate ordered porting steps."""
        steps = []
        step_id = 1
        
        # Step 1: Project Setup
        steps.append(PortingStep(
            id=step_id,
            name="Project Setup",
            description="Create Xcode project structure and configure build settings",
            estimated_time_minutes=5,
        ))
        step_id += 1
        
        # Step 2: Data Models
        model_files = [u for u in source.code_units if u.classes and "model" in str(u.path).lower()]
        if model_files or any(u.classes for u in source.code_units):
            steps.append(PortingStep(
                id=step_id,
                name="Translate Data Models",
                description="Convert data classes/models to Swift structs/classes with Codable",
                source_files=[str(u.path) for u in model_files] if model_files else [],
                estimated_time_minutes=len(model_files) * 10 + 10,
            ))
            step_id += 1
        
        # Step 3: Core Logic
        logic_files = [u for u in source.code_units 
                       if u.functions and "test" not in str(u.path).lower()]
        if logic_files:
            steps.append(PortingStep(
                id=step_id,
                name="Translate Core Logic",
                description="Convert business logic and algorithms to Swift",
                source_files=[str(u.path) for u in logic_files[:10]],  # Limit for display
                estimated_time_minutes=len(logic_files) * 15,
            ))
            step_id += 1
        
        # Step 4: Networking (if detected)
        if "networking" in patterns:
            steps.append(PortingStep(
                id=step_id,
                name="Implement Networking",
                description="Convert network calls to URLSession with async/await",
                source_files=patterns["networking"],
                estimated_time_minutes=30,
            ))
            step_id += 1
        
        # Step 5: Database (if detected)
        if "database" in patterns:
            steps.append(PortingStep(
                id=step_id,
                name="Implement Data Persistence",
                description="Convert database operations to SwiftData or Core Data",
                source_files=patterns["database"],
                estimated_time_minutes=45,
            ))
            step_id += 1
        
        # Step 6: UI
        if source.ui_framework:
            steps.append(PortingStep(
                id=step_id,
                name="Translate UI",
                description=f"Convert {source.ui_framework.value} UI to {config.target_ui.value}",
                estimated_time_minutes=60,
            ))
            step_id += 1
        
        # Step 7: Asset Migration
        if source.assets:
            steps.append(PortingStep(
                id=step_id,
                name="Migrate Assets",
                description="Import and organize images, sounds, and other assets",
                source_files=[str(a) for a in source.assets[:10]],
                estimated_time_minutes=15,
            ))
            step_id += 1
        
        # Step 8: Tests (if translating tests)
        if config.translate_tests:
            test_files = [u for u in source.code_units if "test" in str(u.path).lower()]
            if test_files:
                steps.append(PortingStep(
                    id=step_id,
                    name="Translate Tests",
                    description="Convert tests to XCTest",
                    source_files=[str(u.path) for u in test_files],
                    estimated_time_minutes=len(test_files) * 10,
                ))
                step_id += 1
        
        # Step 9: Build & Fix
        steps.append(PortingStep(
            id=step_id,
            name="Build & Fix Errors",
            description="Attempt build and fix any compilation errors",
            estimated_time_minutes=30,
        ))
        step_id += 1
        
        # Step 10: Final Verification
        steps.append(PortingStep(
            id=step_id,
            name="Final Verification",
            description="Run tests and verify functionality",
            estimated_time_minutes=15,
        ))
        
        return steps
    
    def replan_from_errors(
        self,
        plan: PortingPlan,
        errors: List[str],
    ) -> PortingPlan:
        """
        Update plan based on build errors.
        
        Args:
            plan: Current plan
            errors: Build/test errors
        """
        if not self.llm_func:
            return plan
        
        # Use LLM to suggest fixes
        prompt = f"""A Windows to iOS porting project has the following build errors:

Errors:
{chr(10).join(errors[:10])}

Current plan steps:
{chr(10).join(f"{s.id}. {s.name}" for s in plan.steps)}

Suggest additional steps or modifications to fix these errors.
Return a JSON array of new steps to add, each with "name" and "description".
"""
        
        try:
            response = self.llm_func(prompt)
            # Parse and add new steps (simplified)
            # In production, properly parse JSON response
        except Exception:
            pass
        
        return plan


# =============================================================================
# XCODER AGENT
# =============================================================================

class XcoderAgent:
    """
    🤖 Autonomous Xcode Porting Agent
    
    The intelligent agent that handles the complete porting pipeline
    from Windows source to iOS/macOS Xcode project.
    
    Example:
        agent = XcoderAgent(
            llm_func=my_llm,
            config=PortingConfig(target_platform=PlatformType.IOS)
        )
        
        result = agent.port(
            source_path=Path("./windows_app"),
            output_path=Path("./ios_app")
        )
    """
    
    def __init__(
        self,
        llm_func: Optional[Callable[[str], str]] = None,
        config: Optional[PortingConfig] = None,
        xcode_config: Optional[XcodeConfig] = None,
        verbose: bool = True,
        auto_build: bool = True,
        auto_fix: bool = True,
        debug_level: DebugLevel = DebugLevel.INFO,
    ):
        """
        Initialize the Xcode porting agent.
        
        Args:
            llm_func: LLM function for intelligent translation
            config: Porting configuration
            xcode_config: Xcode project configuration
            verbose: Print progress messages
            auto_build: Automatically attempt builds
            auto_fix: Automatically attempt to fix errors
            debug_level: Debug verbosity level
        """
        self.llm_func = llm_func
        self.config = config or PortingConfig()
        self.xcode_config = xcode_config or XcodeConfig()
        self.verbose = verbose
        self.auto_build = auto_build
        self.auto_fix = auto_fix
        
        # Debug and testing
        self.debug = DebugLogger(level=debug_level)
        self.tests = TestHarness(self.debug)
        self.validator = Validator(self.debug)
        self.executor = SafeExecutor(self.debug)
        
        # Components
        self.analyzer = SourceAnalyzer()
        self.planner = PortingPlanner(llm_func)
        self.dep_mapper = DependencyMapper()
        
        # State
        self.state: Optional[AgentState] = None
    
    def port(
        self,
        source_path: Path,
        output_path: Path,
        project_name: Optional[str] = None,
    ) -> PortingResult:
        """
        Port a Windows project to iOS/macOS.
        
        Args:
            source_path: Path to Windows source project
            output_path: Output path for Xcode project
            project_name: Optional project name (defaults to source folder name)
        
        Returns:
            PortingResult with status and details
        """
        source_path = Path(source_path).resolve()
        output_path = Path(output_path).resolve()
        
        # Initialize state
        self.state = AgentState(
            source_path=source_path,
            output_path=output_path,
            target_platform=self.config.target_platform,
        )
        
        # Set project name
        if project_name:
            self.xcode_config.project_name = project_name
        elif not self.xcode_config.project_name:
            self.xcode_config.project_name = source_path.name.replace("-", "").replace("_", "")
        
        self._log(f"🚀 XCODER Agent Starting")
        self._log(f"   Source: {source_path}")
        self._log(f"   Output: {output_path}")
        self._log(f"   Target: {self.config.target_platform.value}")
        self._log("")
        
        result = PortingResult(
            started_at=datetime.now(),
        )
        
        try:
            # Phase 1: Analyze
            self._phase_analyze()
            
            # Phase 2: Plan
            self._phase_plan()
            
            # Phase 3: Translate
            self._phase_translate()
            
            # Phase 4: Generate
            self._phase_generate()
            
            # Phase 5: Build (if enabled)
            if self.auto_build:
                self._phase_build()
            
            # Phase 6: Refine (if errors and auto_fix enabled)
            while (
                self.auto_fix and 
                self.state.phase == AgentPhase.REFINING and
                self.state.iteration < self.state.max_iterations
            ):
                self._phase_refine()
            
            # Complete
            self.state.phase = AgentPhase.COMPLETED
            self.state.exit_reason = ExitReason.COMPLETED
            self.state.done = True
            
            result.success = True
            result.status = PortingStatus.COMPLETED
            
        except KeyboardInterrupt:
            self._log("\n⏸️  Porting interrupted by user")
            self.state.exit_reason = ExitReason.USER_CANCELLED
            result.status = PortingStatus.FAILED
            
        except Exception as e:
            self._log(f"\n❌ Porting failed: {e}")
            self.state.exit_reason = ExitReason.UNRECOVERABLE_ERROR
            result.errors.append(str(e))
            result.status = PortingStatus.FAILED
        
        # Finalize
        self.state.completed_at = datetime.now()
        result.completed_at = datetime.now()
        result.duration_seconds = self.state.duration_seconds
        
        result.source_project = self.state.source_project
        result.target_project = self.state.target_project
        result.files_translated = len(self.state.translated_units)
        result.lines_translated = sum(u.line_count for u in self.state.translated_units)
        
        if self.state.last_build_result:
            result.build_successful = self.state.last_build_result.success
        
        self._log_summary(result)
        
        return result
    
    def _phase_analyze(self):
        """Analyze the source project."""
        self.state.phase = AgentPhase.ANALYZING
        self._log("📊 PHASE 1: Analyzing source project...")
        
        # Analyze source
        self.state.source_project = self.analyzer.analyze_project(self.state.source_path)
        source = self.state.source_project
        
        self._log(f"   ✓ Found {source.total_files} files ({source.total_lines} lines)")
        self._log(f"   ✓ Primary language: {source.primary_language.value}")
        if source.ui_framework:
            self._log(f"   ✓ UI framework: {source.ui_framework.value}")
        self._log(f"   ✓ Dependencies: {len(source.dependencies)}")
        self._log(f"   ✓ Complexity: {source.estimated_complexity.name}")
        self._log("")
        
        self.state.log_action("analyze", "success", {
            "files": source.total_files,
            "lines": source.total_lines,
            "language": source.primary_language.value,
        })
    
    def _phase_plan(self):
        """Create porting plan."""
        self.state.phase = AgentPhase.PLANNING
        self._log("📋 PHASE 2: Creating porting plan...")
        
        # Create plan
        self.state.porting_plan = self.planner.create_plan(
            self.state.source_project,
            self.config
        )
        plan = self.state.porting_plan
        
        self.state.total_steps = len(plan.steps)
        
        self._log(f"   ✓ Created {len(plan.steps)} steps")
        self._log(f"   ✓ Estimated time: {plan.total_estimated_minutes} minutes")
        
        if plan.high_risk_items:
            self._log(f"   ⚠️  High-risk items: {len(plan.high_risk_items)}")
            for item in plan.high_risk_items[:3]:
                self._log(f"      - {item[:80]}...")
        
        self._log("")
        for step in plan.steps:
            self._log(f"   {step.id}. {step.name}")
        self._log("")
        
        self.state.log_action("plan", "success", {
            "steps": len(plan.steps),
            "estimated_minutes": plan.total_estimated_minutes,
        })
    
    def _phase_translate(self):
        """Translate source code with testing and validation."""
        self.state.phase = AgentPhase.TRANSLATING
        self._log("🔄 PHASE 3: Translating code...")
        self.debug.info("Starting code translation phase", category="translate")
        
        source = self.state.source_project
        
        # Create translator
        translator = CodeTranslator(
            source_language=source.primary_language,
            target_language=self.config.target_language,
            source_ui=source.ui_framework,
            target_ui=self.config.target_ui,
            llm_func=self.llm_func,
            target_ios_version=self.config.deployment_target,
        )
        
        # Translate each code unit with validation and testing
        translation_failures = []
        
        for i, unit in enumerate(source.code_units):
            try:
                self._log(f"   [{i+1}/{len(source.code_units)}] {unit.path}")
                self.debug.debug(f"Translating {unit.name}", category="translate", file=unit.path)
                
                # Validate source code
                is_valid, errors = self.validator.validate_code_unit(unit)
                if not is_valid:
                    self.debug.warning(
                        f"Source validation failed for {unit.name}",
                        category="validation",
                        errors=errors
                    )
                    self.state.translation_errors.append(f"{unit.path}: validation failed")
                    continue
                
                # Translate
                success, translated, error = self.executor.execute(
                    translator.translate,
                    args=(unit,),
                    retry_count=2
                )
                
                if not success:
                    self.state.translation_errors.append(f"{unit.path}: {error}")
                    translation_failures.append((unit.name, error))
                    self.debug.error(
                        f"Translation failed for {unit.name}",
                        category="translate",
                        error=error
                    )
                    continue
                
                # Validate translated code
                is_valid, errors = self.validator.validate_translated_code(
                    translated.translated_code,
                    self.config.target_language
                )
                if not is_valid:
                    self.debug.warning(
                        f"Translated code validation failed",
                        category="validation",
                        errors=errors
                    )
                
                # Run tests on translated code
                tests_passed = self.tests.run_all_tests(
                    translated.translated_code,
                    self.config.target_language
                )
                
                if tests_passed:
                    self.debug.info(
                        f"All tests passed for {unit.name}",
                        category="testing"
                    )
                    self._log(f"      ✓ Tests passed")
                else:
                    self.debug.warning(
                        f"Some tests failed for {unit.name}",
                        category="testing"
                    )
                    self._log(f"      ⚠️  Tests failed")
                
                self.state.translated_units.append(translated)
                
            except Exception as e:
                self._log(f"   ❌ Error translating {unit.path}: {e}")
                self.debug.error(
                    f"Exception during translation",
                    category="translate",
                    file=str(unit.path),
                    error=str(e)
                )
                self.state.translation_errors.append(f"{unit.path}: {e}")
                translation_failures.append((unit.name, str(e)))
        
        self._log("")
        self._log(f"   ✓ Translated {len(self.state.translated_units)} files")
        if self.state.translation_errors:
            self._log(f"   ⚠️  {len(self.state.translation_errors)} translation errors")
        self._log("")
        
        # Log translation summary
        self.debug.info(
            f"Translation complete: {len(self.state.translated_units)} success, "
            f"{len(translation_failures)} failures",
            category="translate",
            successes=len(self.state.translated_units),
            failures=len(translation_failures)
        )
        
        self.state.log_action("translate", "success", {
            "translated": len(self.state.translated_units),
            "errors": len(self.state.translation_errors),
        })
    
    def _phase_generate(self):
        """Generate Xcode project."""
        self.state.phase = AgentPhase.GENERATING
        self._log("🔧 PHASE 4: Generating Xcode project...")
        
        # Configure Xcode project
        if not self.xcode_config.bundle_identifier:
            self.xcode_config.bundle_identifier = (
                f"{self.xcode_config.organization_identifier or 'com.example'}."
                f"{self.xcode_config.project_name.lower()}"
            )
        
        # Create generator
        generator = XcodeProjectGenerator(
            output_path=self.state.output_path,
            config=self.xcode_config,
            porting_config=self.config,
        )
        
        # Map dependencies
        spm_packages = []
        for dep in self.state.porting_plan.required_packages:
            if dep.target_package:
                spm_packages.append({
                    "name": dep.name,
                    "repo": dep.target_package,
                    "version": dep.version or "1.0.0",
                })
        
        # Generate project
        self.state.target_project = generator.generate(
            code_units=self.state.translated_units,
            dependencies=spm_packages if spm_packages else None,
        )
        
        target = self.state.target_project
        
        self._log(f"   ✓ Created project: {target.name}")
        self._log(f"   ✓ Bundle ID: {target.bundle_identifier}")
        self._log(f"   ✓ Path: {target.path}")
        self._log(f"   ✓ Files: {len(target.code_units)}")
        self._log("")
        
        self.state.log_action("generate", "success", {
            "project": target.name,
            "files": len(target.code_units),
        })
    
    def _phase_build(self):
        """Attempt to build the project with testing and debug."""
        self.state.phase = AgentPhase.BUILDING
        self._log("🔨 PHASE 5: Building and testing project...")
        self.debug.info("Starting build and test phase", category="build")
        
        target = self.state.target_project
        
        # Create build manager
        builder = XcodeBuildManager(
            project_path=target.path,
            scheme=target.name,
        )
        
        # Attempt build
        self.state.build_attempts += 1
        
        self.debug.debug(
            f"Build attempt {self.state.build_attempts}",
            category="build",
            attempt=self.state.build_attempts
        )
        
        success, build_result, error = self.executor.execute(
            builder.build,
            kwargs={
                "config": BuildConfig(
                    destination=f"platform=iOS Simulator,name=iPhone 15 Pro"
                )
            },
            retry_count=1
        )
        
        if not success:
            self.debug.error(
                f"Build execution failed",
                category="build",
                error=error
            )
            build_result = BuildResult(success=False, errors=[error] if error else [])
        
        self.state.last_build_result = build_result
        
        # Run tests on built project
        if success and build_result.success:
            self._log(f"   ✓ Build succeeded!")
            self.debug.info("Build successful", category="build")
            self.state.exit_reason = ExitReason.BUILD_SUCCESS
            
            # Run unit tests if available
            self._phase_test()
            
        else:
            self._log(f"   ❌ Build failed with {len(build_result.errors) if build_result else 0} errors")
            self.debug.warning(
                f"Build failed",
                category="build",
                error_count=len(build_result.errors) if build_result else 0
            )
            
            for error in (build_result.errors[:5] if build_result else []):
                self._log(f"      - {error[:100]}")
            
            if self.auto_fix and self.state.build_attempts < self.state.max_build_attempts:
                self.state.phase = AgentPhase.REFINING
                self.debug.info(
                    "Entering refine phase for auto-fix",
                    category="build"
                )
        
        self._log("")
        
        self.state.log_action("build", "success" if build_result.success else "failed", {
            "errors": len(build_result.errors) if build_result else 0,
            "warnings": len(build_result.warnings) if build_result else 0,
        })
    
    def _phase_test(self):
        """Run tests on the generated project."""
        self.state.phase = AgentPhase.TESTING
        self._log("✅ PHASE 5b: Running tests...")
        self.debug.info("Starting test phase", category="testing")
        
        target = self.state.target_project
        
        try:
            runner = TestRunner(
                project_path=target.path,
                scheme=target.name,
            )
            
            success, result, error = self.executor.execute(
                runner.run_tests,
                kwargs={
                    "config": BuildConfig(
                        destination=f"platform=iOS Simulator,name=iPhone 15 Pro"
                    )
                },
                retry_count=1
            )
            
            if success and result:
                self._log(f"   ✓ Tests passed: {result.get('passed', 0)}/{result.get('total', 0)}")
                self.debug.info(
                    f"Tests completed",
                    category="testing",
                    passed=result.get('passed', 0),
                    total=result.get('total', 0)
                )
            else:
                self._log(f"   ⚠️  Tests failed or inconclusive")
                self.debug.warning(
                    f"Tests failed",
                    category="testing",
                    error=error
                )
            
        except Exception as e:
            self.debug.warning(
                f"Test execution failed",
                category="testing",
                error=str(e)
            )
            self._log(f"   ⚠️  Could not run tests: {e}")
        
        self._log("")
        self.debug.info("Test phase complete", category="testing")
    
    def _phase_refine(self):
        """Attempt to fix build errors with validation and testing."""
        self.state.phase = AgentPhase.REFINING
        self.state.iteration += 1
        
        self._log(f"🔧 PHASE 6: Refining (iteration {self.state.iteration})...")
        self.debug.info(
            f"Starting refinement iteration {self.state.iteration}",
            category="refine",
            iteration=self.state.iteration
        )
        
        if not self.llm_func:
            self._log("   ⚠️  No LLM available for auto-fix")
            self.debug.warning("No LLM available for auto-fix", category="refine")
            self.state.phase = AgentPhase.COMPLETED
            return
        
        errors = self.state.last_build_result.errors if self.state.last_build_result else []
        
        if not errors:
            self._log("   ✓ No errors to fix")
            self.state.phase = AgentPhase.COMPLETED
            return
        
        # Use LLM to suggest fixes
        fixes_applied = 0
        fixes_tested = 0
        
        for error in errors[:5]:  # Limit to first 5 errors
            self.debug.debug(
                f"Processing error: {error[:80]}",
                category="refine",
                error=error[:100]
            )
            
            try:
                fix = self._suggest_fix(error)
                
                if fix:
                    # Test the fix before applying
                    fix_code_snippet = fix.get("code_snippet", "")
                    
                    if fix_code_snippet:
                        # Validate and test the fix
                        is_valid, validation_errors = self.validator.validate_translated_code(
                            fix_code_snippet,
                            self.config.target_language
                        )
                        
                        tests_passed = False
                        if is_valid:
                            tests_passed = self.tests.run_all_tests(
                                fix_code_snippet,
                                self.config.target_language
                            )
                        
                        self.debug.debug(
                            f"Fix validation: valid={is_valid}, tests={tests_passed}",
                            category="refine",
                            valid=is_valid,
                            tests_passed=tests_passed
                        )
                        
                        if tests_passed:
                            if self._apply_fix(fix):
                                fixes_applied += 1
                                self.debug.info(
                                    f"Fix applied successfully",
                                    category="refine"
                                )
                        else:
                            self.debug.warning(
                                f"Fix failed tests",
                                category="refine",
                                validation_errors=validation_errors
                            )
                        
                        fixes_tested += 1
            
            except Exception as e:
                self.debug.error(
                    f"Error processing fix",
                    category="refine",
                    error=str(e)
                )
        
        self._log(f"   ✓ Tested {fixes_tested} fixes, applied {fixes_applied}")
        self.debug.info(
            f"Refinement iteration complete",
            category="refine",
            fixes_tested=fixes_tested,
            fixes_applied=fixes_applied
        )
        
        # Rebuild
        if fixes_applied > 0:
            self._phase_build()
        else:
            self._log("   ⚠️  Could not generate fixes")
            self.state.phase = AgentPhase.COMPLETED
        
        self.state.log_action("refine", f"applied_{fixes_applied}_fixes", {
            "iteration": self.state.iteration,
        })
    
    def _suggest_fix(self, error: str) -> Optional[Dict[str, Any]]:
        """Use LLM to suggest a fix for an error."""
        if not self.llm_func:
            return None
        
        prompt = f"""Fix this Swift compilation error:

Error: {error}

Provide a JSON response with:
- "file": the file to modify
- "old_code": the code to replace
- "new_code": the corrected code
- "explanation": why this fixes the error

JSON response:"""
        
        try:
            response = self.llm_func(prompt)
            # Parse JSON from response (simplified)
            if "{" in response:
                start = response.index("{")
                end = response.rindex("}") + 1
                return json.loads(response[start:end])
        except Exception:
            pass
        
        return None
    
    def _apply_fix(self, fix: Dict[str, Any]) -> bool:
        """Apply a suggested fix."""
        try:
            file_path = self.state.target_project.path / fix.get("file", "")
            if not file_path.exists():
                return False
            
            content = file_path.read_text()
            old_code = fix.get("old_code", "")
            new_code = fix.get("new_code", "")
            
            if old_code and old_code in content:
                content = content.replace(old_code, new_code)
                file_path.write_text(content)
                self._log(f"   ✓ Fixed: {fix.get('explanation', 'Applied fix')}")
                return True
                
        except Exception as e:
            self._log(f"   ⚠️  Could not apply fix: {e}")
        
        return False
    
    def _log(self, message: str):
        """Log a message if verbose mode is enabled."""
        if self.verbose:
            print(message)
        logger.info(message)
    
    def _log_summary(self, result: PortingResult):
        """Log porting summary."""
        self._log("")
        self._log("=" * 60)
        self._log("📊 PORTING SUMMARY")
        self._log("=" * 60)
        self._log(f"   Status: {'✅ SUCCESS' if result.success else '❌ FAILED'}")
        self._log(f"   Duration: {result.duration_seconds:.1f} seconds")
        self._log(f"   Files translated: {result.files_translated}")
        self._log(f"   Lines translated: {result.lines_translated}")
        
        if result.target_project:
            self._log(f"   Output: {result.target_project.path}")
        
        if result.errors:
            self._log(f"   Errors: {len(result.errors)}")
        if result.warnings:
            self._log(f"   Warnings: {len(result.warnings)}")
        
        self._log("=" * 60)


# =============================================================================
# PORTING ORCHESTRATOR
# =============================================================================

class PortingOrchestrator:
    """
    High-level orchestrator for batch porting operations.
    
    Example:
        orchestrator = PortingOrchestrator(llm_func=my_llm)
        
        results = orchestrator.port_batch([
            ("./project1", "./output1"),
            ("./project2", "./output2"),
        ])
    """
    
    def __init__(
        self,
        llm_func: Optional[Callable[[str], str]] = None,
        default_config: Optional[PortingConfig] = None,
    ):
        self.llm_func = llm_func
        self.default_config = default_config or PortingConfig()
        self.results: List[PortingResult] = []
    
    def port_single(
        self,
        source_path: Path,
        output_path: Path,
        config: Optional[PortingConfig] = None,
    ) -> PortingResult:
        """Port a single project."""
        agent = XcoderAgent(
            llm_func=self.llm_func,
            config=config or self.default_config,
        )
        
        result = agent.port(source_path, output_path)
        self.results.append(result)
        
        return result
    
    def port_batch(
        self,
        projects: List[tuple],
        parallel: bool = False,
    ) -> List[PortingResult]:
        """
        Port multiple projects.
        
        Args:
            projects: List of (source_path, output_path) tuples
            parallel: Run in parallel (not implemented yet)
        """
        results = []
        
        for source, output in projects:
            result = self.port_single(Path(source), Path(output))
            results.append(result)
        
        return results
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of all porting operations."""
        return {
            "total": len(self.results),
            "successful": sum(1 for r in self.results if r.success),
            "failed": sum(1 for r in self.results if not r.success),
            "total_files": sum(r.files_translated for r in self.results),
            "total_lines": sum(r.lines_translated for r in self.results),
            "total_duration": sum(r.duration_seconds for r in self.results),
        }


# =============================================================================
# CONVENIENCE FUNCTION
# =============================================================================

def autonomous_port(
    source_path: str,
    output_path: str,
    llm_func: Optional[Callable[[str], str]] = None,
    target_platform: PlatformType = PlatformType.IOS,
    target_ui: UIFramework = UIFramework.SWIFTUI,
    verbose: bool = True,
) -> PortingResult:
    """
    Convenience function for autonomous porting.
    
    Example:
        result = autonomous_port(
            source_path="./my_windows_app",
            output_path="./my_ios_app",
            llm_func=lambda p: openai.chat(p),
        )
    """
    config = PortingConfig(
        target_platform=target_platform,
        target_ui=target_ui,
    )
    
    agent = XcoderAgent(
        llm_func=llm_func,
        config=config,
        verbose=verbose,
    )
    
    return agent.port(Path(source_path), Path(output_path))
