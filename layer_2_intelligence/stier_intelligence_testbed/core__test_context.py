# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Test Context & Base Classes
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Set


class TestSeverity(Enum):
    """Severity of test failure."""
    CRITICAL = auto()    # System cannot function
    HIGH = auto()        # Major functionality broken
    MEDIUM = auto()      # Degraded functionality
    LOW = auto()         # Minor issue
    INFO = auto()        # Informational


class TestStatus(Enum):
    """Status of a test."""
    PENDING = auto()
    RUNNING = auto()
    PASSED = auto()
    FAILED = auto()
    SKIPPED = auto()
    ERROR = auto()
    TIMEOUT = auto()


@dataclass
class TestResult:
    """Result of a test execution."""
    test_name: str
    test_category: str
    status: TestStatus
    passed: bool
    
    # Details
    message: str = ""
    output: Any = None
    expected: Any = None
    actual: Any = None
    
    # Metrics
    duration_ms: float = 0.0
    confidence: float = 1.0
    severity: TestSeverity = TestSeverity.MEDIUM
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    tags: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Error info
    error: Optional[Exception] = None
    traceback: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "test_name": self.test_name,
            "test_category": self.test_category,
            "status": self.status.name,
            "passed": self.passed,
            "message": self.message,
            "output": str(self.output) if self.output else None,
            "expected": str(self.expected) if self.expected else None,
            "actual": str(self.actual) if self.actual else None,
            "duration_ms": self.duration_ms,
            "confidence": self.confidence,
            "severity": self.severity.name,
            "timestamp": self.timestamp.isoformat(),
            "tags": list(self.tags),
            "error": str(self.error) if self.error else None,
        }


@dataclass
class TestContext:
    """
    Context for test execution.
    
    Provides access to the core framework and test utilities.
    """
    core: Any  # S_TIER_LLM_CORE instance
    
    # Test configuration
    test_id: str = ""
    timeout_seconds: float = 30.0
    retries: int = 0
    
    # Isolation
    isolated_memory: bool = True
    mock_llm: bool = False
    
    # State
    variables: Dict[str, Any] = field(default_factory=dict)
    artifacts: Dict[str, Any] = field(default_factory=dict)
    
    # Helpers
    def get_provider(self, name: str = "default") -> Any:
        """Get an LLM provider."""
        if hasattr(self.core, 'providers'):
            return self.core.providers.get(name)
        return None
    
    def get_memory(self, name: str = "working") -> Any:
        """Get a memory instance."""
        if hasattr(self.core, 'memory'):
            return self.core.memory.get(name)
        return None
    
    def get_agent(self, name: str) -> Any:
        """Get an agent instance."""
        if hasattr(self.core, 'agents'):
            return self.core.agents.get(name)
        return None
    
    def run_prompt(self, prompt: str, **kwargs) -> Any:
        """Run a prompt through the core."""
        if hasattr(self.core, 'run'):
            return self.core.run(prompt, **kwargs)
        return None
    
    def store_artifact(self, name: str, value: Any) -> None:
        """Store an artifact for later inspection."""
        self.artifacts[name] = value
    
    def set_variable(self, name: str, value: Any) -> None:
        """Set a test variable."""
        self.variables[name] = value
    
    def get_variable(self, name: str, default: Any = None) -> Any:
        """Get a test variable."""
        return self.variables.get(name, default)


class BaseTest(ABC):
    """
    Base class for all intelligence tests.
    
    Subclass and implement execute() to create tests.
    """
    
    # Test metadata
    name: str = "base_test"
    category: str = "general"
    description: str = ""
    severity: TestSeverity = TestSeverity.MEDIUM
    tags: Set[str] = set()
    
    # Configuration
    timeout_seconds: float = 30.0
    retries: int = 0
    requires_llm: bool = False
    requires_memory: bool = False
    requires_agents: bool = False
    
    def __init__(self):
        """Initialize the test."""
        self._setup_complete = False
    
    async def setup(self, ctx: TestContext) -> None:
        """
        Setup before test execution.
        
        Override to add custom setup logic.
        """
        self._setup_complete = True
    
    async def teardown(self, ctx: TestContext) -> None:
        """
        Cleanup after test execution.
        
        Override to add custom teardown logic.
        """
        pass
    
    @abstractmethod
    async def execute(self, ctx: TestContext) -> TestResult:
        """
        Execute the test.
        
        Args:
            ctx: Test context with access to core
            
        Returns:
            TestResult with outcome
        """
        pass
    
    def _make_result(
        self,
        passed: bool,
        message: str = "",
        **kwargs,
    ) -> TestResult:
        """Helper to create a TestResult."""
        return TestResult(
            test_name=self.name,
            test_category=self.category,
            status=TestStatus.PASSED if passed else TestStatus.FAILED,
            passed=passed,
            message=message,
            severity=self.severity,
            tags=self.tags.copy(),
            **kwargs,
        )
    
    def _pass(self, message: str = "", **kwargs) -> TestResult:
        """Create a passing result."""
        return self._make_result(True, message, **kwargs)
    
    def _fail(self, message: str = "", **kwargs) -> TestResult:
        """Create a failing result."""
        return self._make_result(False, message, **kwargs)
    
    def _error(self, error: Exception, **kwargs) -> TestResult:
        """Create an error result."""
        import traceback
        return TestResult(
            test_name=self.name,
            test_category=self.category,
            status=TestStatus.ERROR,
            passed=False,
            message=str(error),
            error=error,
            traceback=traceback.format_exc(),
            severity=self.severity,
            **kwargs,
        )
    
    def _skip(self, reason: str = "") -> TestResult:
        """Create a skipped result."""
        return TestResult(
            test_name=self.name,
            test_category=self.category,
            status=TestStatus.SKIPPED,
            passed=True,  # Skipped is not a failure
            message=reason,
            severity=TestSeverity.INFO,
        )
