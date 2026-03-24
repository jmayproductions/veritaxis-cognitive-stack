"""Configuration system for VST Agent."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, Optional

import yaml


@dataclass
class LLMConfig:
    """LLM backend configuration."""

    provider: Literal["anthropic", "openai"] = "anthropic"
    model: str = "claude-sonnet-4-20250514"
    api_key: Optional[str] = None
    temperature: float = 0.1  # Low temperature for deterministic code generation
    max_tokens: int = 8000


@dataclass
class JUCEConfig:
    """JUCE framework configuration."""

    juce_path: Optional[Path] = None
    projucer_path: Optional[Path] = None
    cmake_generator: str = "Visual Studio 17 2022"
    supported_formats: list[str] = field(
        default_factory=lambda: ["VST3", "AU", "Standalone"]
    )
    cpp_standard: str = "20"


@dataclass
class DSPConfig:
    """DSP validation and testing configuration."""

    sample_rates: list[int] = field(default_factory=lambda: [44100, 48000, 96000])
    buffer_sizes: list[int] = field(default_factory=lambda: [64, 128, 256, 512])
    enable_denormal_checks: bool = True
    enable_thread_safety_checks: bool = True
    max_cpu_threshold_percent: float = 25.0  # Maximum CPU usage per voice


@dataclass
class ValidationConfig:
    """Code validation configuration."""

    enable_realtime_checks: bool = True
    enable_memory_allocation_checks: bool = True
    enable_thread_safety_checks: bool = True
    enable_host_compatibility_checks: bool = True
    strict_mode: bool = True  # Fail on warnings


@dataclass
class VSTAgentConfig:
    """Main configuration container."""

    llm: LLMConfig = field(default_factory=LLMConfig)
    juce: JUCEConfig = field(default_factory=JUCEConfig)
    dsp: DSPConfig = field(default_factory=DSPConfig)
    validation: ValidationConfig = field(default_factory=ValidationConfig)

    output_dir: Path = field(default_factory=lambda: Path("./generated_plugins"))
    templates_dir: Path = field(default_factory=lambda: Path("./templates"))
    knowledge_base_dir: Path = field(default_factory=lambda: Path("./knowledge"))

    @classmethod
    def from_yaml(cls, path: Path) -> "VSTAgentConfig":
        """Load configuration from YAML file."""
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        return cls(
            llm=LLMConfig(**data.get("llm", {})),
            juce=JUCEConfig(**data.get("juce", {})),
            dsp=DSPConfig(**data.get("dsp", {})),
            validation=ValidationConfig(**data.get("validation", {})),
            output_dir=Path(data.get("output_dir", "./generated_plugins")),
            templates_dir=Path(data.get("templates_dir", "./templates")),
            knowledge_base_dir=Path(data.get("knowledge_base_dir", "./knowledge")),
        )

    def to_yaml(self, path: Path) -> None:
        """Save configuration to YAML file."""
        data = {
            "llm": {
                "provider": self.llm.provider,
                "model": self.llm.model,
                "temperature": self.llm.temperature,
                "max_tokens": self.llm.max_tokens,
            },
            "juce": {
                "juce_path": str(self.juce.juce_path) if self.juce.juce_path else None,
                "projucer_path": str(self.juce.projucer_path)
                if self.juce.projucer_path
                else None,
                "cmake_generator": self.juce.cmake_generator,
                "supported_formats": self.juce.supported_formats,
                "cpp_standard": self.juce.cpp_standard,
            },
            "dsp": {
                "sample_rates": self.dsp.sample_rates,
                "buffer_sizes": self.dsp.buffer_sizes,
                "enable_denormal_checks": self.dsp.enable_denormal_checks,
                "enable_thread_safety_checks": self.dsp.enable_thread_safety_checks,
                "max_cpu_threshold_percent": self.dsp.max_cpu_threshold_percent,
            },
            "validation": {
                "enable_realtime_checks": self.validation.enable_realtime_checks,
                "enable_memory_allocation_checks": self.validation.enable_memory_allocation_checks,
                "enable_thread_safety_checks": self.validation.enable_thread_safety_checks,
                "enable_host_compatibility_checks": self.validation.enable_host_compatibility_checks,
                "strict_mode": self.validation.strict_mode,
            },
            "output_dir": str(self.output_dir),
            "templates_dir": str(self.templates_dir),
            "knowledge_base_dir": str(self.knowledge_base_dir),
        }

        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)
