"""
MaySkull Developer Builder v1.0.0

Specialized builder for developer distributions with SDK,
API tools, debugging, and development environment support.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from .schemas import (
    DistroType, DistroManifest, BuildConfiguration, BuildResult,
    PackageFormat, DeploymentTarget, ComponentCategory,
    ProfileType, LicenseType, SignatureLevel
)
from .distro_builder import DistroBuilder


class DeveloperBuilder(DistroBuilder):
    """
    MaySkull Developer Distribution Builder
    
    Builds developer-focused distributions with:
    - SDK and API tools
    - Hot reload support
    - Debug mode
    - Test harnesses
    - Mock providers
    - Development server
    """
    
    # Developer-required components
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.IDENTITY,
        ComponentCategory.INTEGRATION
    ]
    
    # Optional developer components
    OPTIONAL_COMPONENTS = [
        ComponentCategory.COGNITION,
        ComponentCategory.MEMORY,
        ComponentCategory.AGENTS,
        ComponentCategory.LEARNING
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/developer",
        signing_key: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
    
    def build_developer(
        self,
        version: str = "1.0.0",
        codename: str = "Developer",
        include_cognition: bool = True,
        include_memory: bool = True,
        include_agents: bool = True,
        include_learning: bool = False,
        include_mock_providers: bool = True,
        include_test_harness: bool = True,
        debug_mode: bool = True,
        hot_reload: bool = True,
        sign: bool = False,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build developer distribution"""
        # Configure components
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_cognition:
            components.append(ComponentCategory.COGNITION)
        if include_memory:
            components.append(ComponentCategory.MEMORY)
        if include_agents:
            components.append(ComponentCategory.AGENTS)
        if include_learning:
            components.append(ComponentCategory.LEARNING)
        
        # Create developer-specific configuration
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.DEVELOPER,
            profile=ProfileType.DEVELOPMENT,
            version=version,
            include_components=components,
            output_formats=[
                PackageFormat.WHEEL,
                PackageFormat.TAR_GZ,
                PackageFormat.ZIP
            ],
            target_platforms=[
                DeploymentTarget.DESKTOP,
                DeploymentTarget.LAPTOP,
                DeploymentTarget.CONTAINER
            ],
            sign=sign,
            verify=True,
            optimize=False,  # Keep debug info
            strip_debug=False,
            build_env={
                "MAYSKULL_DEBUG": str(debug_mode).lower(),
                "MAYSKULL_HOT_RELOAD": str(hot_reload).lower(),
                "MAYSKULL_DEV_MODE": "true"
            },
            metadata={
                "codename": codename,
                "debug_mode": debug_mode,
                "hot_reload": hot_reload,
                "mock_providers": include_mock_providers,
                "test_harness": include_test_harness,
                **(metadata or {})
            }
        )
        
        # Add developer-specific hooks
        self.add_pre_build_hook(self._developer_pre_build)
        self.add_post_build_hook(self._developer_post_build)
        
        if include_mock_providers:
            self.add_component_hook(
                ComponentCategory.INTELLIGENCE,
                self._add_mock_providers
            )
        
        if include_test_harness:
            self.add_component_hook(
                ComponentCategory.CORE,
                self._add_test_harness
            )
        
        # Execute build
        return self.build(config)
    
    def _developer_pre_build(
        self,
        config: BuildConfiguration,
        result: BuildResult
    ) -> None:
        """Developer pre-build hook"""
        result.metadata["developer_build"] = True
        result.metadata["includes_sdk"] = True
    
    def _developer_post_build(
        self,
        config: BuildConfiguration,
        result: BuildResult
    ) -> None:
        """Developer post-build hook"""
        if result.success:
            result.metadata["dev_tools_included"] = True
            result.metadata["api_explorer_included"] = True
    
    def _add_mock_providers(
        self,
        component: ComponentCategory,
        config: BuildConfiguration,
        component_dir: Path
    ) -> None:
        """Add mock LLM providers for testing"""
        mock_providers_code = '''"""Mock LLM Providers for Development"""

class MockOpenAI:
    """Mock OpenAI provider for testing"""
    
    def __init__(self, api_key: str = "mock-key"):
        self.api_key = api_key
        self.calls = []
    
    def chat_completion(self, messages, model="gpt-4", **kwargs):
        self.calls.append({"messages": messages, "model": model})
        return {
            "choices": [{"message": {"content": "Mock response from " + model}}],
            "usage": {"total_tokens": 100}
        }


class MockAnthropic:
    """Mock Anthropic provider for testing"""
    
    def __init__(self, api_key: str = "mock-key"):
        self.api_key = api_key
        self.calls = []
    
    def messages_create(self, messages, model="claude-3", **kwargs):
        self.calls.append({"messages": messages, "model": model})
        return {
            "content": [{"text": "Mock response from " + model}],
            "usage": {"input_tokens": 50, "output_tokens": 50}
        }


class MockProviderFactory:
    """Factory for creating mock providers"""
    
    @staticmethod
    def get_openai(**kwargs):
        return MockOpenAI(**kwargs)
    
    @staticmethod
    def get_anthropic(**kwargs):
        return MockAnthropic(**kwargs)
'''
        
        mock_file = component_dir / "mock_providers.py"
        with open(mock_file, "w") as f:
            f.write(mock_providers_code)
    
    def _add_test_harness(
        self,
        component: ComponentCategory,
        config: BuildConfiguration,
        component_dir: Path
    ) -> None:
        """Add test harness for development"""
        test_harness_code = '''"""MaySkull Test Harness"""

import time
from typing import Dict, List, Any, Optional


class TestHarness:
    """Development test harness for MaySkull"""
    
    def __init__(self):
        self.test_results: List[Dict[str, Any]] = []
        self.benchmarks: List[Dict[str, Any]] = []
    
    def run_test(self, name: str, test_func, *args, **kwargs) -> Dict[str, Any]:
        """Run a test and record results"""
        start = time.time()
        success = True
        error = None
        result = None
        
        try:
            result = test_func(*args, **kwargs)
        except Exception as e:
            success = False
            error = str(e)
        
        duration = time.time() - start
        
        test_result = {
            "name": name,
            "success": success,
            "duration_ms": duration * 1000,
            "error": error,
            "result": result
        }
        
        self.test_results.append(test_result)
        return test_result
    
    def benchmark(self, name: str, func, iterations: int = 100, *args, **kwargs) -> Dict[str, Any]:
        """Run a benchmark"""
        times = []
        
        for _ in range(iterations):
            start = time.time()
            func(*args, **kwargs)
            times.append(time.time() - start)
        
        benchmark_result = {
            "name": name,
            "iterations": iterations,
            "avg_ms": (sum(times) / len(times)) * 1000,
            "min_ms": min(times) * 1000,
            "max_ms": max(times) * 1000
        }
        
        self.benchmarks.append(benchmark_result)
        return benchmark_result
    
    def get_summary(self) -> Dict[str, Any]:
        """Get test summary"""
        passed = sum(1 for t in self.test_results if t["success"])
        failed = len(self.test_results) - passed
        
        return {
            "total_tests": len(self.test_results),
            "passed": passed,
            "failed": failed,
            "benchmarks_run": len(self.benchmarks)
        }


class DevServer:
    """Development server with hot reload"""
    
    def __init__(self, host: str = "127.0.0.1", port: int = 8000):
        self.host = host
        self.port = port
        self.running = False
    
    def start(self, hot_reload: bool = True):
        """Start development server"""
        self.running = True
        print(f"MaySkull Dev Server starting at http://{self.host}:{self.port}")
        print(f"Hot reload: {'enabled' if hot_reload else 'disabled'}")
    
    def stop(self):
        """Stop development server"""
        self.running = False
        print("Dev Server stopped")
'''
        
        harness_file = component_dir / "test_harness.py"
        with open(harness_file, "w") as f:
            f.write(test_harness_code)
    
    def create_developer_manifest(
        self,
        version: str,
        codename: str = "Developer"
    ) -> DistroManifest:
        """Create developer distribution manifest"""
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-developer",
            distro_type=DistroType.DEVELOPER,
            version=version,
            codename=codename,
            description="MaySkull Developer Distribution - SDK, API tools, and dev environment",
            components=self.REQUIRED_COMPONENTS + [
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS
            ],
            supported_targets=[
                DeploymentTarget.DESKTOP,
                DeploymentTarget.LAPTOP,
                DeploymentTarget.CONTAINER
            ],
            default_target=DeploymentTarget.DESKTOP,
            min_memory_gb=4.0,
            min_storage_gb=20.0,
            min_cpu_cores=2,
            gpu_required=False,
            network_required=True,
            license_type=LicenseType.DEVELOPER,
            signature_level=SignatureLevel.DEVELOPER,
            created_at=datetime.utcnow(),
            metadata={
                "sdk_included": True,
                "api_tools": True,
                "debug_mode": True,
                "hot_reload": True,
                "mock_providers": True,
                "test_harness": True
            }
        )
