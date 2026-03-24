"""
mayskull.core - Diagnostics Module

Comprehensive system health checks and self-diagnostics for deployment validation.
"""

import sys
import os
import platform
import shutil
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class HealthCheckResult:
    """Result of a single health check."""
    name: str
    status: str  # "healthy", "warning", "unhealthy"
    message: str
    details: Optional[Dict[str, Any]] = None


class SystemDiagnostics:
    """Comprehensive system diagnostics."""
    
    @staticmethod
    def check_python_version() -> HealthCheckResult:
        """Check Python version compatibility."""
        version = sys.version_info
        
        if version < (3, 10):
            return HealthCheckResult(
                name="Python Version",
                status="unhealthy",
                message=f"Python 3.10+ required, got {version.major}.{version.minor}",
            )
        
        status = "healthy"
        if version < (3, 11):
            status = "warning"
        
        return HealthCheckResult(
            name="Python Version",
            status=status,
            message=f"Python {version.major}.{version.minor}.{version.micro}",
            details={"version": f"{version.major}.{version.minor}.{version.micro}"},
        )
    
    @staticmethod
    def check_dependencies() -> HealthCheckResult:
        """Check required dependencies are installed."""
        required = {
            "pydantic": "Data validation",
            "dotenv": "Environment variables",
            "yaml": "Configuration",
            "aiohttp": "HTTP server",
        }
        
        missing = []
        for pkg, desc in required.items():
            try:
                __import__(pkg)
            except ImportError:
                missing.append(f"{pkg} ({desc})")
        
        if missing:
            return HealthCheckResult(
                name="Dependencies",
                status="unhealthy",
                message=f"Missing: {', '.join(missing)}",
                details={"missing": missing},
            )
        
        return HealthCheckResult(
            name="Dependencies",
            status="healthy",
            message="All required dependencies installed",
            details={"count": len(required)},
        )
    
    @staticmethod
    def check_disk_space(min_gb: float = 0.1) -> HealthCheckResult:
        """Check available disk space."""
        try:
            usage = shutil.disk_usage(".")
            available_gb = usage.free / (1024 ** 3)
            
            if available_gb < min_gb:
                return HealthCheckResult(
                    name="Disk Space",
                    status="unhealthy",
                    message=f"Low disk space: {available_gb:.1f}GB available (need {min_gb}GB)",
                    details={"available_gb": available_gb, "total_gb": usage.total / (1024 ** 3)},
                )
            
            return HealthCheckResult(
                name="Disk Space",
                status="healthy",
                message=f"{available_gb:.1f}GB available",
                details={"available_gb": available_gb, "total_gb": usage.total / (1024 ** 3)},
            )
        except Exception as e:
            return HealthCheckResult(
                name="Disk Space",
                status="warning",
                message=f"Could not check disk space: {str(e)}",
            )
    
    @staticmethod
    def check_permissions() -> HealthCheckResult:
        """Check file permissions."""
        try:
            test_file = Path(".test_permissions")
            test_file.write_text("test")
            test_file.unlink()
            
            return HealthCheckResult(
                name="File Permissions",
                status="healthy",
                message="Can read/write current directory",
            )
        except PermissionError:
            return HealthCheckResult(
                name="File Permissions",
                status="unhealthy",
                message="Cannot write to current directory",
            )
        except Exception as e:
            return HealthCheckResult(
                name="File Permissions",
                status="warning",
                message=f"Permission check failed: {str(e)}",
            )
    
    @staticmethod
    def check_environment_variables() -> HealthCheckResult:
        """Check required environment variables."""
        # Only truly required var is OPENAI_API_KEY
        # Everything else has sensible defaults
        
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key or api_key.startswith("sk-") is False:
            return HealthCheckResult(
                name="Environment Variables",
                status="warning",
                message="OPENAI_API_KEY not configured (needed for OpenAI provider)",
                details={"configured": False},
            )
        
        return HealthCheckResult(
            name="Environment Variables",
            status="healthy",
            message="OPENAI_API_KEY configured",
            details={"configured": True},
        )
    
    @staticmethod
    def get_environment_info() -> Dict[str, str]:
        """Get current environment information."""
        return {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "python_version": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "architecture": platform.machine(),
            "environment": os.getenv("S_TIER_ENV", "development"),
        }
    
    @classmethod
    def run_all_checks(cls) -> Dict[str, Any]:
        """Run all health checks."""
        checks = [
            cls.check_python_version(),
            cls.check_dependencies(),
            cls.check_disk_space(),
            cls.check_permissions(),
            cls.check_environment_variables(),
        ]
        
        statuses = [c.status for c in checks]
        overall_status = "healthy"
        if "unhealthy" in statuses:
            overall_status = "unhealthy"
        elif "warning" in statuses:
            overall_status = "warning"
        
        return {
            "status": overall_status,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "environment": cls.get_environment_info(),
            "checks": {
                c.name: {
                    "status": c.status,
                    "message": c.message,
                    "details": c.details or {},
                }
                for c in checks
            },
        }


def print_diagnostics():
    """Print formatted diagnostics report."""
    result = SystemDiagnostics.run_all_checks()
    
    # Header
    print("\n" + "=" * 70)
    print("mayskull.core - System Diagnostics")
    print("=" * 70 + "\n")
    
    # Environment
    env = result["environment"]
    print(f"Platform:          {env['platform']} {env['platform_version']}")
    print(f"Python:            {env['python_implementation']} {env['python_version']}")
    print(f"Architecture:      {env['architecture']}")
    print(f"Environment Mode:  {env['environment']}")
    print()
    
    # Checks
    print("System Checks:")
    print("-" * 70)
    
    for name, check in result["checks"].items():
        status_symbol = "✅" if check["status"] == "healthy" else (
            "⚠️ " if check["status"] == "warning" else "❌"
        )
        print(f"{status_symbol} {name:20} {check['message']}")
    
    print()
    print("=" * 70)
    print(f"Overall Status: {result['status'].upper()}")
    print("=" * 70 + "\n")
    
    return result["status"] == "healthy"


if __name__ == "__main__":
    # Run diagnostics
    healthy = print_diagnostics()
    sys.exit(0 if healthy else 1)
