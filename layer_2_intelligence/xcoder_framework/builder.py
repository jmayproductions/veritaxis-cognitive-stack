"""
🏗️ XCODER Build & Test Manager
================================

Manages Xcode builds, simulator runs, and testing.
Note: Full functionality requires macOS with Xcode installed.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path
import subprocess
import json
import time
from datetime import datetime
from enum import Enum

from .models import (
    TargetProject, XcodeProject, BuildConfig,
    PlatformType, PortingResult, PortingStatus
)


class BuildStatus(Enum):
    """Status of a build operation."""
    PENDING = "pending"
    BUILDING = "building"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class BuildResult:
    """Result of an Xcode build."""
    status: BuildStatus = BuildStatus.PENDING
    success: bool = False
    
    # Build info
    configuration: str = "Debug"
    platform: str = "iOS Simulator"
    
    # Output
    output: str = ""
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    # Artifacts
    app_path: Optional[Path] = None
    archive_path: Optional[Path] = None
    
    # Timing
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: float = 0.0


@dataclass
class TestResult:
    """Result of running tests."""
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    
    failures: List[Dict[str, str]] = field(default_factory=list)
    duration_seconds: float = 0.0


# =============================================================================
# XCODE BUILD MANAGER
# =============================================================================

class XcodeBuildManager:
    """
    Manages Xcode build operations.
    
    Note: Requires macOS with Xcode and xcodebuild CLI.
    """
    
    def __init__(
        self,
        project_path: Path,
        scheme: Optional[str] = None,
        configuration: str = "Debug",
    ):
        self.project_path = Path(project_path)
        self.scheme = scheme
        self.configuration = configuration
        
        # Find project or workspace
        self.xcodeproj = None
        self.xcworkspace = None
        
        for p in self.project_path.glob("*.xcworkspace"):
            self.xcworkspace = p
            break
        
        if not self.xcworkspace:
            for p in self.project_path.glob("*.xcodeproj"):
                self.xcodeproj = p
                break
    
    def build(
        self,
        config: Optional[BuildConfig] = None,
        destination: Optional[str] = None,
    ) -> BuildResult:
        """
        Build the Xcode project.
        
        Args:
            config: Build configuration
            destination: Build destination (e.g., "platform=iOS Simulator,name=iPhone 15")
        """
        config = config or BuildConfig()
        result = BuildResult(
            status=BuildStatus.BUILDING,
            configuration=config.configuration,
            started_at=datetime.now(),
        )
        
        # Build xcodebuild command
        cmd = ["xcodebuild"]
        
        if self.xcworkspace:
            cmd.extend(["-workspace", str(self.xcworkspace)])
        elif self.xcodeproj:
            cmd.extend(["-project", str(self.xcodeproj)])
        else:
            result.status = BuildStatus.FAILED
            result.errors.append("No Xcode project or workspace found")
            return result
        
        if self.scheme:
            cmd.extend(["-scheme", self.scheme])
        
        cmd.extend(["-configuration", config.configuration])
        
        if destination or config.destination:
            cmd.extend(["-destination", destination or config.destination])
        
        if config.clean_build:
            cmd.append("clean")
        
        cmd.append("build")
        
        # Run build
        try:
            process = subprocess.run(
                cmd,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=600,  # 10 minute timeout
            )
            
            result.output = process.stdout
            
            if process.returncode == 0:
                result.status = BuildStatus.SUCCESS
                result.success = True
            else:
                result.status = BuildStatus.FAILED
                result.errors = self._parse_errors(process.stderr)
            
            result.warnings = self._parse_warnings(process.stdout)
            
        except subprocess.TimeoutExpired:
            result.status = BuildStatus.FAILED
            result.errors.append("Build timed out after 10 minutes")
        except FileNotFoundError:
            result.status = BuildStatus.FAILED
            result.errors.append("xcodebuild not found. Ensure Xcode is installed.")
        except Exception as e:
            result.status = BuildStatus.FAILED
            result.errors.append(f"Build error: {str(e)}")
        
        result.completed_at = datetime.now()
        if result.started_at:
            result.duration_seconds = (result.completed_at - result.started_at).total_seconds()
        
        return result
    
    def archive(
        self,
        archive_path: Path,
        export_path: Optional[Path] = None,
        export_options: Optional[Dict[str, Any]] = None,
    ) -> BuildResult:
        """
        Create an archive for App Store or distribution.
        """
        result = BuildResult(
            status=BuildStatus.BUILDING,
            configuration="Release",
            started_at=datetime.now(),
        )
        
        # Archive command
        cmd = ["xcodebuild", "archive"]
        
        if self.xcworkspace:
            cmd.extend(["-workspace", str(self.xcworkspace)])
        elif self.xcodeproj:
            cmd.extend(["-project", str(self.xcodeproj)])
        
        if self.scheme:
            cmd.extend(["-scheme", self.scheme])
        
        cmd.extend([
            "-configuration", "Release",
            "-archivePath", str(archive_path),
        ])
        
        try:
            process = subprocess.run(
                cmd,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=1200,  # 20 minute timeout
            )
            
            if process.returncode == 0:
                result.archive_path = archive_path
                
                # Export if requested
                if export_path and export_options:
                    export_result = self._export_archive(
                        archive_path, export_path, export_options
                    )
                    if not export_result:
                        result.errors.append("Archive export failed")
                
                result.status = BuildStatus.SUCCESS
                result.success = True
            else:
                result.status = BuildStatus.FAILED
                result.errors = self._parse_errors(process.stderr)
                
        except Exception as e:
            result.status = BuildStatus.FAILED
            result.errors.append(f"Archive error: {str(e)}")
        
        result.completed_at = datetime.now()
        if result.started_at:
            result.duration_seconds = (result.completed_at - result.started_at).total_seconds()
        
        return result
    
    def _export_archive(
        self,
        archive_path: Path,
        export_path: Path,
        export_options: Dict[str, Any],
    ) -> bool:
        """Export an archive to IPA or app."""
        # Write export options plist
        import plistlib
        options_plist = archive_path.parent / "ExportOptions.plist"
        with open(options_plist, "wb") as f:
            plistlib.dump(export_options, f)
        
        cmd = [
            "xcodebuild", "-exportArchive",
            "-archivePath", str(archive_path),
            "-exportPath", str(export_path),
            "-exportOptionsPlist", str(options_plist),
        ]
        
        try:
            process = subprocess.run(cmd, capture_output=True, timeout=600)
            return process.returncode == 0
        except Exception:
            return False
    
    def _parse_errors(self, output: str) -> List[str]:
        """Parse build errors from output."""
        errors = []
        for line in output.splitlines():
            if "error:" in line.lower():
                errors.append(line.strip())
        return errors
    
    def _parse_warnings(self, output: str) -> List[str]:
        """Parse build warnings from output."""
        warnings = []
        for line in output.splitlines():
            if "warning:" in line.lower():
                warnings.append(line.strip())
        return warnings


# =============================================================================
# SIMULATOR MANAGER
# =============================================================================

class SimulatorManager:
    """
    Manages iOS Simulator operations.
    """
    
    def __init__(self):
        self.simulators = self._list_simulators()
    
    def _list_simulators(self) -> List[Dict[str, Any]]:
        """List available simulators."""
        try:
            result = subprocess.run(
                ["xcrun", "simctl", "list", "devices", "-j"],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                devices = []
                for runtime, device_list in data.get("devices", {}).items():
                    for device in device_list:
                        device["runtime"] = runtime
                        devices.append(device)
                return devices
        except Exception:
            pass
        return []
    
    def get_available_devices(
        self,
        platform: PlatformType = PlatformType.IOS,
        booted_only: bool = False,
    ) -> List[Dict[str, Any]]:
        """Get available simulator devices."""
        devices = []
        
        runtime_prefix = {
            PlatformType.IOS: "iOS",
            PlatformType.WATCHOS: "watchOS",
            PlatformType.TVOS: "tvOS",
            PlatformType.VISIONOS: "xrOS",
        }.get(platform, "iOS")
        
        for device in self.simulators:
            if runtime_prefix in device.get("runtime", ""):
                if booted_only and device.get("state") != "Booted":
                    continue
                devices.append(device)
        
        return devices
    
    def boot_simulator(self, device_id: str) -> bool:
        """Boot a simulator device."""
        try:
            subprocess.run(
                ["xcrun", "simctl", "boot", device_id],
                capture_output=True,
                check=True,
            )
            return True
        except Exception:
            return False
    
    def shutdown_simulator(self, device_id: str) -> bool:
        """Shutdown a simulator device."""
        try:
            subprocess.run(
                ["xcrun", "simctl", "shutdown", device_id],
                capture_output=True,
                check=True,
            )
            return True
        except Exception:
            return False
    
    def install_app(self, device_id: str, app_path: Path) -> bool:
        """Install an app on simulator."""
        try:
            subprocess.run(
                ["xcrun", "simctl", "install", device_id, str(app_path)],
                capture_output=True,
                check=True,
            )
            return True
        except Exception:
            return False
    
    def launch_app(
        self,
        device_id: str,
        bundle_id: str,
        wait_for_debugger: bool = False,
    ) -> bool:
        """Launch an app on simulator."""
        cmd = ["xcrun", "simctl", "launch"]
        if wait_for_debugger:
            cmd.append("-w")
        cmd.extend([device_id, bundle_id])
        
        try:
            subprocess.run(cmd, capture_output=True, check=True)
            return True
        except Exception:
            return False
    
    def take_screenshot(self, device_id: str, output_path: Path) -> bool:
        """Take a screenshot of the simulator."""
        try:
            subprocess.run(
                ["xcrun", "simctl", "io", device_id, "screenshot", str(output_path)],
                capture_output=True,
                check=True,
            )
            return True
        except Exception:
            return False


# =============================================================================
# TEST RUNNER
# =============================================================================

class TestRunner:
    """
    Runs XCTest test suites.
    """
    
    def __init__(
        self,
        project_path: Path,
        scheme: Optional[str] = None,
    ):
        self.project_path = Path(project_path)
        self.scheme = scheme
    
    def run_tests(
        self,
        destination: str = "platform=iOS Simulator,name=iPhone 15 Pro",
        test_plan: Optional[str] = None,
        only_testing: Optional[List[str]] = None,
    ) -> TestResult:
        """
        Run XCTest tests.
        
        Args:
            destination: Test destination
            test_plan: Optional test plan name
            only_testing: Specific tests to run (e.g., ["MyTests/testExample"])
        """
        result = TestResult()
        start_time = time.time()
        
        # Build test command
        cmd = ["xcodebuild", "test"]
        
        # Find workspace or project
        xcworkspace = list(self.project_path.glob("*.xcworkspace"))
        xcodeproj = list(self.project_path.glob("*.xcodeproj"))
        
        if xcworkspace:
            cmd.extend(["-workspace", str(xcworkspace[0])])
        elif xcodeproj:
            cmd.extend(["-project", str(xcodeproj[0])])
        
        if self.scheme:
            cmd.extend(["-scheme", self.scheme])
        
        cmd.extend(["-destination", destination])
        
        if test_plan:
            cmd.extend(["-testPlan", test_plan])
        
        if only_testing:
            for test in only_testing:
                cmd.extend(["-only-testing", test])
        
        # Run tests
        try:
            process = subprocess.run(
                cmd,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=1800,  # 30 minute timeout
            )
            
            # Parse results
            result = self._parse_test_output(process.stdout)
            
        except subprocess.TimeoutExpired:
            result.failures.append({"error": "Tests timed out after 30 minutes"})
        except FileNotFoundError:
            result.failures.append({"error": "xcodebuild not found"})
        except Exception as e:
            result.failures.append({"error": str(e)})
        
        result.duration_seconds = time.time() - start_time
        
        return result
    
    def _parse_test_output(self, output: str) -> TestResult:
        """Parse xcodebuild test output."""
        result = TestResult()
        
        for line in output.splitlines():
            if "Test Case" in line:
                if "passed" in line:
                    result.passed += 1
                elif "failed" in line:
                    result.failed += 1
                    result.failures.append({"test": line.strip()})
        
        return result


# =============================================================================
# CODE SIGNER
# =============================================================================

class CodeSigner:
    """
    Manages code signing for iOS/macOS apps.
    """
    
    def __init__(
        self,
        team_id: Optional[str] = None,
        identity: Optional[str] = None,
    ):
        self.team_id = team_id
        self.identity = identity or "Apple Development"
    
    def list_identities(self) -> List[Dict[str, str]]:
        """List available signing identities."""
        try:
            result = subprocess.run(
                ["security", "find-identity", "-v", "-p", "codesigning"],
                capture_output=True,
                text=True,
            )
            
            identities = []
            for line in result.stdout.splitlines():
                if ")" in line and '"' in line:
                    # Parse identity line
                    parts = line.split('"')
                    if len(parts) >= 2:
                        identities.append({
                            "name": parts[1],
                            "line": line.strip(),
                        })
            
            return identities
        except Exception:
            return []
    
    def sign_app(
        self,
        app_path: Path,
        entitlements: Optional[Path] = None,
    ) -> bool:
        """Sign an app bundle."""
        cmd = [
            "codesign",
            "--force",
            "--sign", self.identity,
            "--timestamp",
        ]
        
        if entitlements:
            cmd.extend(["--entitlements", str(entitlements)])
        
        cmd.append(str(app_path))
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return True
        except Exception:
            return False
    
    def verify_signature(self, app_path: Path) -> bool:
        """Verify app signature."""
        try:
            subprocess.run(
                ["codesign", "--verify", "--deep", "--strict", str(app_path)],
                check=True,
                capture_output=True,
            )
            return True
        except Exception:
            return False
