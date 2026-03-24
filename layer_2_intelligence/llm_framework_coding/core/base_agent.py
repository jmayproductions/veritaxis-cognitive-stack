"""Base agent class for all domain-specific coding agents."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


class AgentDomain(Enum):
    """Supported agent domains."""

    VST_AUDIO = "vst_audio"
    GENERAL_DEV = "general_dev"
    UNITY = "unity"
    UNREAL = "unreal"
    GODOT = "godot"
    GAMEMAKER = "gamemaker"
    AUDIOVISUAL = "audiovisual"
    EMBEDDED = "embedded"
    WEB_FRONTEND = "web_frontend"
    WEB_BACKEND = "web_backend"
    DATA_SCIENCE = "data_science"
    SHADER = "shader"


class ValidationLevel(Enum):
    """Code validation strictness levels."""

    PERMISSIVE = "permissive"  # Warnings only
    STANDARD = "standard"  # Common best practices
    STRICT = "strict"  # Industry standards
    PARANOID = "paranoid"  # Maximum safety/quality


@dataclass
class AgentCapability:
    """Describes what an agent can do."""

    name: str
    description: str
    languages: List[str]
    frameworks: List[str]
    can_generate: bool = True
    can_analyze: bool = True
    can_optimize: bool = False
    can_test: bool = False


@dataclass
class CodeGenerationRequest:
    """Request for code generation."""

    description: str
    language: Optional[str] = None
    framework: Optional[str] = None
    style_guide: Optional[str] = None
    output_path: Optional[Path] = None
    validation_level: ValidationLevel = ValidationLevel.STANDARD
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CodeAnalysisResult:
    """Result of code analysis."""

    file_path: Path
    language: str
    violations: List[Dict[str, Any]]
    warnings: List[Dict[str, Any]]
    suggestions: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    passed: bool


@dataclass
class GenerationResult:
    """Result of code generation."""

    success: bool
    output_path: Optional[Path] = None
    files_generated: List[Path] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """
    Abstract base class for all domain-specific coding agents.

    All agents must implement:
    - generate_code(): Create new code from natural language
    - analyze_code(): Analyze existing code for issues
    - validate_code(): Check code against domain standards
    - get_capabilities(): Report what the agent can do
    """

    def __init__(self, config_path: Optional[Path] = None) -> None:
        """
        Initialize agent.

        Args:
            config_path: Optional path to domain-specific config
        """
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self.initialized = False

        if config_path and config_path.exists():
            self._load_config(config_path)

    def _load_config(self, path: Path) -> None:
        """Load configuration from YAML file."""
        with open(path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

    @abstractmethod
    async def initialize(self) -> None:
        """
        Initialize agent resources.

        - Load knowledge bases
        - Initialize LLM client
        - Prepare validators
        """
        pass

    @abstractmethod
    async def generate_code(self, request: CodeGenerationRequest) -> GenerationResult:
        """
        Generate code from natural language description.

        Args:
            request: Generation request with description and parameters

        Returns:
            Generation result with paths to created files
        """
        pass

    @abstractmethod
    async def analyze_code(self, file_path: Path) -> CodeAnalysisResult:
        """
        Analyze existing code for issues, violations, and improvements.

        Args:
            file_path: Path to code file

        Returns:
            Analysis result with violations and suggestions
        """
        pass

    @abstractmethod
    async def validate_code(
        self, code: str, language: str, level: ValidationLevel = ValidationLevel.STANDARD
    ) -> List[Dict[str, Any]]:
        """
        Validate code against domain-specific standards.

        Args:
            code: Source code to validate
            language: Programming language
            level: Validation strictness level

        Returns:
            List of validation issues
        """
        pass

    @abstractmethod
    def get_capabilities(self) -> AgentCapability:
        """
        Report agent capabilities.

        Returns:
            Capability description
        """
        pass

    @abstractmethod
    def get_domain(self) -> AgentDomain:
        """
        Get agent's domain.

        Returns:
            Agent domain enum
        """
        pass

    async def close(self) -> None:
        """Clean up agent resources."""
        pass

    def supports_language(self, language: str) -> bool:
        """Check if agent supports a programming language."""
        caps = self.get_capabilities()
        return language.lower() in [lang.lower() for lang in caps.languages]

    def supports_framework(self, framework: str) -> bool:
        """Check if agent supports a framework."""
        caps = self.get_capabilities()
        return framework.lower() in [fw.lower() for fw in caps.frameworks]


class AgentRegistry:
    """
    Registry for discovering and instantiating domain agents.

    Usage:
        registry = AgentRegistry()
        registry.register(VSTAgent, AgentDomain.VST_AUDIO)
        agent = registry.get_agent(AgentDomain.VST_AUDIO)
    """

    def __init__(self) -> None:
        """Initialize registry."""
        self._agents: Dict[AgentDomain, type] = {}

    def register(self, agent_class: type, domain: AgentDomain) -> None:
        """Register an agent class for a domain."""
        if not issubclass(agent_class, BaseAgent):
            raise TypeError(f"{agent_class} must inherit from BaseAgent")

        self._agents[domain] = agent_class

    def get_agent(self, domain: AgentDomain, config_path: Optional[Path] = None) -> BaseAgent:
        """Get an agent instance for a domain."""
        if domain not in self._agents:
            raise ValueError(f"No agent registered for domain: {domain}")

        agent_class = self._agents[domain]
        return agent_class(config_path)

    def list_domains(self) -> List[AgentDomain]:
        """List all registered domains."""
        return list(self._agents.keys())

    def get_agent_for_language(self, language: str) -> Optional[BaseAgent]:
        """Find an agent that supports a specific language."""
        for domain in self._agents:
            agent = self.get_agent(domain)
            if agent.supports_language(language):
                return agent
        return None
