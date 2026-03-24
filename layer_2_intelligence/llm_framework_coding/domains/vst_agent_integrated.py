"""VST Agent - JUCE audio plugin development (integrated with core framework)."""

import sys
from pathlib import Path

# Add parent directory to path for core framework access
sys.path.insert(0, str(Path(__file__).parent.parent))

from ..core import (
    AgentCapability,
    AgentDomain,
    BaseAgent,
    CodeAnalysisResult,
    CodeGenerationRequest,
    GenerationResult,
    ValidationLevel,
)

# Import existing VST agent components
from vst_agent.core import VSTAgent as OriginalVSTAgent
from vst_agent.core import VSTAgentConfig
from vst_agent.validators import RealtimeSafetyValidator


class VSTAgent(BaseAgent):
    """
    VST/Audio plugin development agent.

    Integrated with core framework while preserving existing functionality.
    """

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize VST agent."""
        super().__init__(config_path)

        # Use existing VST agent config
        if config_path:
            self.vst_config = VSTAgentConfig.from_yaml(config_path)
        else:
            self.vst_config = VSTAgentConfig()

        self.vst_agent = OriginalVSTAgent(self.vst_config)
        self.validator = RealtimeSafetyValidator()

    async def initialize(self) -> None:
        """Initialize VST agent resources."""
        await self.vst_agent.initialize()
        self.initialized = True

    async def generate_code(self, request: CodeGenerationRequest) -> GenerationResult:
        """Generate JUCE plugin code."""
        try:
            # Infer plugin type from description
            desc_lower = request.description.lower()

            if any(kw in desc_lower for kw in ["synth", "synthesizer", "oscillator"]):
                plugin_type = "synth"
            elif any(kw in desc_lower for kw in ["analyzer", "meter", "visualizer"]):
                plugin_type = "analyzer"
            else:
                plugin_type = "effect"

            # Extract plugin name from description
            # TODO: Use LLM to extract proper name
            plugin_name = "GeneratedPlugin"

            # Generate using existing VST agent
            output_path = await self.vst_agent.generate_plugin(
                description=request.description,
                plugin_name=plugin_name,
                plugin_type=plugin_type,
                output_dir=request.output_path or self.vst_config.output_dir,
            )

            # Find all generated files
            generated_files = list(output_path.rglob("*.cpp")) + list(
                output_path.rglob("*.h")
            )

            return GenerationResult(
                success=True,
                output_path=output_path,
                files_generated=generated_files,
                warnings=[],
                errors=[],
                metadata={"plugin_type": plugin_type, "plugin_name": plugin_name},
            )

        except Exception as e:
            return GenerationResult(
                success=False,
                output_path=None,
                files_generated=[],
                warnings=[],
                errors=[str(e)],
            )

    async def analyze_code(self, file_path: Path) -> CodeAnalysisResult:
        """Analyze JUCE code for real-time safety violations."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            violations = self.validator.validate_file(str(file_path), content)

            # Convert violations to standard format
            violation_dicts = [
                {
                    "line": v.line_number,
                    "severity": v.severity.value,
                    "category": v.category,
                    "message": v.description,
                    "code": v.code_snippet,
                    "suggestion": v.suggestion,
                }
                for v in violations
            ]

            # Separate by severity
            critical_violations = [
                v for v in violation_dicts if v["severity"] == "critical"
            ]
            warnings = [
                v
                for v in violation_dicts
                if v["severity"] in ["high", "medium"]
            ]
            suggestions = [v for v in violation_dicts if v["severity"] == "low"]

            return CodeAnalysisResult(
                file_path=file_path,
                language="C++",
                violations=critical_violations,
                warnings=warnings,
                suggestions=suggestions,
                metrics={
                    "total_violations": len(violations),
                    "critical": len(critical_violations),
                    "warnings": len(warnings),
                },
                passed=len(critical_violations) == 0,
            )

        except Exception as e:
            return CodeAnalysisResult(
                file_path=file_path,
                language="C++",
                violations=[{"message": f"Analysis failed: {e}"}],
                warnings=[],
                suggestions=[],
                metrics={},
                passed=False,
            )

    async def validate_code(
        self, code: str, language: str, level: ValidationLevel = ValidationLevel.STANDARD
    ) -> list[dict]:
        """Validate C++ code for real-time safety."""
        violations = self.validator.validate_file("inline_code.cpp", code)

        # Filter by validation level
        if level == ValidationLevel.PERMISSIVE:
            # Only critical
            violations = [v for v in violations if v.severity.value == "critical"]
        elif level == ValidationLevel.STRICT:
            # Critical + high
            violations = [
                v
                for v in violations
                if v.severity.value in ["critical", "high"]
            ]
        elif level == ValidationLevel.PARANOID:
            # All violations
            pass

        return [
            {
                "line": v.line_number,
                "severity": v.severity.value,
                "message": v.description,
                "suggestion": v.suggestion,
            }
            for v in violations
        ]

    def get_capabilities(self) -> AgentCapability:
        """Report VST agent capabilities."""
        return AgentCapability(
            name="VST Audio Plugin Development",
            description="JUCE-based audio plugin creation with real-time safety validation",
            languages=["C++", "C++17", "C++20"],
            frameworks=["JUCE", "VST3", "AU", "AAX"],
            can_generate=True,
            can_analyze=True,
            can_optimize=True,
            can_test=True,
        )

    def get_domain(self) -> AgentDomain:
        """Get agent domain."""
        return AgentDomain.VST_AUDIO

    async def close(self) -> None:
        """Clean up resources."""
        await self.vst_agent.close()
