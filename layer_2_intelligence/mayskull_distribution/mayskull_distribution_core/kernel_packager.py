"""
MaySkull Kernel Packager v1.0.0

Packages the MaySkull AI OS kernel with all core modules,
dependencies, and boot configuration.
"""

import hashlib
import json
import shutil
import tempfile
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from .schemas import (
    KernelPackage, DistroType, ComponentCategory,
    PackageFormat, SignatureLevel
)


class KernelPackager:
    """
    MaySkull Kernel Packager
    
    Creates self-contained kernel packages that include all core modules,
    configuration, dependencies, and boot sequences for MaySkull AI OS.
    """
    
    # Core kernel modules
    CORE_MODULES = [
        "mayskull.core.kernel",
        "mayskull.core.bootstrap",
        "mayskull.core.runtime",
        "mayskull.core.scheduler",
        "mayskull.core.event_bus",
        "mayskull.core.config_loader"
    ]
    
    # Intelligence modules
    INTELLIGENCE_MODULES = [
        "mayskull.intelligence.model_router",
        "mayskull.intelligence.provider_manager",
        "mayskull.intelligence.capability_engine"
    ]
    
    # Memory modules
    MEMORY_MODULES = [
        "mayskull.memory.memory_core",
        "mayskull.memory.vector_store",
        "mayskull.memory.conversation_memory",
        "mayskull.memory.semantic_cache"
    ]
    
    # Governance modules
    GOVERNANCE_MODULES = [
        "mayskull.governance.policy_engine",
        "mayskull.governance.audit_logger",
        "mayskull.governance.compliance_checker"
    ]
    
    def __init__(
        self,
        kernel_source_path: Optional[str] = None,
        output_dir: str = "./kernel_packages"
    ):
        self.kernel_source_path = Path(kernel_source_path) if kernel_source_path else None
        self.output_dir = Path(output_dir)
        self._lock = threading.RLock()
        
        # Kernel package cache
        self._packages: Dict[UUID, KernelPackage] = {}
        
        # Ensure output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    # ========================================================================
    # KERNEL PACKAGING
    # ========================================================================
    
    def create_kernel_package(
        self,
        version: str = "1.0.0",
        distro_type: DistroType = DistroType.SOVEREIGN,
        include_intelligence: bool = True,
        include_memory: bool = True,
        include_governance: bool = True,
        kernel_config: Optional[Dict[str, Any]] = None,
        boot_config: Optional[Dict[str, Any]] = None,
        sign: bool = True,
        signing_key: Optional[str] = None
    ) -> KernelPackage:
        """Create a MaySkull kernel package"""
        with self._lock:
            # Determine modules to include
            core_modules = list(self.CORE_MODULES)
            intelligence_modules = list(self.INTELLIGENCE_MODULES) if include_intelligence else []
            memory_modules = list(self.MEMORY_MODULES) if include_memory else []
            governance_modules = list(self.GOVERNANCE_MODULES) if include_governance else []
            
            # Default kernel config
            default_kernel_config = self._default_kernel_config(distro_type)
            if kernel_config:
                default_kernel_config.update(kernel_config)
            
            # Default boot config
            default_boot_config = self._default_boot_config(distro_type)
            if boot_config:
                default_boot_config.update(boot_config)
            
            # Calculate dependencies
            dependencies = self._calculate_dependencies(
                include_intelligence, include_memory, include_governance, distro_type
            )
            
            # Create package
            package = KernelPackage(
                kernel_id=uuid4(),
                kernel_name="mayskull",
                version=version,
                core_modules=core_modules,
                intelligence_modules=intelligence_modules,
                memory_modules=memory_modules,
                governance_modules=governance_modules,
                kernel_config=default_kernel_config,
                boot_config=default_boot_config,
                entry_point="mayskull.core.kernel:main",
                cli_entry="mayskull.cli:main",
                api_entry="mayskull.api:create_app",
                python_version=">=3.10",
                dependencies=dependencies,
                optional_dependencies=self._optional_dependencies(distro_type),
                created_at=datetime.utcnow()
            )
            
            # Build package on disk
            package_path, package_size, installed_size = self._build_kernel_package(package)
            package.package_size_bytes = package_size
            package.installed_size_bytes = installed_size
            
            # Calculate checksum
            if package_path.exists():
                package.checksum_sha256 = self._calculate_checksum(package_path)
            
            # Sign package
            if sign and signing_key:
                package.signed = True
                package.signature = self._sign_package(package, signing_key)
            
            # Cache package
            self._packages[package.kernel_id] = package
            
            return package
    
    def _build_kernel_package(self, package: KernelPackage) -> tuple:
        """Build kernel package to disk"""
        # Create build directory
        build_dir = Path(tempfile.mkdtemp(prefix="mayskull_kernel_"))
        
        try:
            # Create package structure
            kernel_dir = build_dir / "mayskull"
            kernel_dir.mkdir(parents=True)
            
            # Create core package
            core_dir = kernel_dir / "core"
            core_dir.mkdir()
            self._create_core_package(core_dir, package)
            
            # Create intelligence package
            if package.intelligence_modules:
                intel_dir = kernel_dir / "intelligence"
                intel_dir.mkdir()
                self._create_module_package(intel_dir, "intelligence", package.intelligence_modules)
            
            # Create memory package
            if package.memory_modules:
                memory_dir = kernel_dir / "memory"
                memory_dir.mkdir()
                self._create_module_package(memory_dir, "memory", package.memory_modules)
            
            # Create governance package
            if package.governance_modules:
                gov_dir = kernel_dir / "governance"
                gov_dir.mkdir()
                self._create_module_package(gov_dir, "governance", package.governance_modules)
            
            # Write kernel config
            config_path = kernel_dir / "kernel_config.json"
            with open(config_path, "w") as f:
                json.dump(package.kernel_config, f, indent=2)
            
            # Write boot config
            boot_path = kernel_dir / "boot_config.json"
            with open(boot_path, "w") as f:
                json.dump(package.boot_config, f, indent=2)
            
            # Write package manifest
            manifest_path = build_dir / "KERNEL_MANIFEST.json"
            with open(manifest_path, "w") as f:
                manifest = {
                    "kernel_id": str(package.kernel_id),
                    "kernel_name": package.kernel_name,
                    "version": package.version,
                    "python_version": package.python_version,
                    "entry_point": package.entry_point,
                    "cli_entry": package.cli_entry,
                    "api_entry": package.api_entry,
                    "dependencies": package.dependencies,
                    "created_at": package.created_at.isoformat()
                }
                json.dump(manifest, f, indent=2)
            
            # Write requirements.txt
            req_path = build_dir / "requirements.txt"
            with open(req_path, "w") as f:
                for dep in package.dependencies:
                    f.write(f"{dep}\n")
            
            # Create __init__.py for mayskull package
            init_path = kernel_dir / "__init__.py"
            with open(init_path, "w") as f:
                f.write(f'"""MaySkull AI OS Kernel v{package.version}"""\n')
                f.write(f'__version__ = "{package.version}"\n')
                f.write(f'__kernel_id__ = "{package.kernel_id}"\n')
            
            # Calculate installed size
            installed_size = sum(
                f.stat().st_size for f in build_dir.rglob("*") if f.is_file()
            )
            
            # Create kernel package archive
            output_path = self.output_dir / f"mayskull-kernel-{package.version}.msk"
            shutil.make_archive(
                str(output_path.with_suffix("")),
                "gztar",
                build_dir
            )
            
            # Rename to .msk
            tar_path = output_path.with_suffix(".tar.gz")
            if tar_path.exists():
                tar_path.rename(output_path)
            
            package_size = output_path.stat().st_size if output_path.exists() else 0
            
            return output_path, package_size, installed_size
            
        finally:
            # Cleanup build directory
            shutil.rmtree(build_dir, ignore_errors=True)
    
    def _create_core_package(self, core_dir: Path, package: KernelPackage) -> None:
        """Create core kernel package files"""
        # Create __init__.py
        init_path = core_dir / "__init__.py"
        with open(init_path, "w") as f:
            f.write('"""MaySkull Core Kernel"""\n')
            f.write(f'from .kernel import MaySkullKernel\n')
            f.write(f'from .bootstrap import bootstrap_kernel\n')
            f.write(f'from .runtime import KernelRuntime\n\n')
            f.write(f'__all__ = ["MaySkullKernel", "bootstrap_kernel", "KernelRuntime"]\n')
        
        # Create kernel.py
        kernel_path = core_dir / "kernel.py"
        with open(kernel_path, "w") as f:
            f.write(self._generate_kernel_code(package))
        
        # Create bootstrap.py
        bootstrap_path = core_dir / "bootstrap.py"
        with open(bootstrap_path, "w") as f:
            f.write(self._generate_bootstrap_code(package))
        
        # Create runtime.py
        runtime_path = core_dir / "runtime.py"
        with open(runtime_path, "w") as f:
            f.write(self._generate_runtime_code(package))
        
        # Create scheduler.py
        scheduler_path = core_dir / "scheduler.py"
        with open(scheduler_path, "w") as f:
            f.write(self._generate_scheduler_code())
        
        # Create event_bus.py
        event_bus_path = core_dir / "event_bus.py"
        with open(event_bus_path, "w") as f:
            f.write(self._generate_event_bus_code())
        
        # Create config_loader.py
        config_loader_path = core_dir / "config_loader.py"
        with open(config_loader_path, "w") as f:
            f.write(self._generate_config_loader_code())
    
    def _create_module_package(
        self,
        module_dir: Path,
        module_name: str,
        modules: List[str]
    ) -> None:
        """Create module package files"""
        init_path = module_dir / "__init__.py"
        with open(init_path, "w") as f:
            f.write(f'"""MaySkull {module_name.title()} Module"""\n')
            f.write(f'__all__ = []\n')
        
        # Create placeholder modules
        for module in modules:
            module_filename = module.split(".")[-1] + ".py"
            module_path = module_dir / module_filename
            with open(module_path, "w") as f:
                f.write(f'"""{module}"""\n')
                f.write(f'# MaySkull {module_name.title()} - {module.split(".")[-1]}\n')
    
    # ========================================================================
    # CODE GENERATION
    # ========================================================================
    
    def _generate_kernel_code(self, package: KernelPackage) -> str:
        """Generate kernel.py code"""
        return f'''"""
MaySkull AI OS Kernel v{package.version}

Core kernel implementation for MaySkull AI Operating System.
"""

import asyncio
import logging
import threading
from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4


class MaySkullKernel:
    """
    MaySkull AI OS Kernel
    
    Central kernel that orchestrates all MaySkull subsystems.
    """
    
    VERSION = "{package.version}"
    KERNEL_ID = "{package.kernel_id}"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.kernel_id = uuid4()
        self.config = config or {{}}
        self.started_at: Optional[datetime] = None
        self.state = "initialized"
        
        self._lock = threading.RLock()
        self._subsystems: Dict[str, Any] = {{}}
        self._event_handlers: Dict[str, List] = {{}}
        
        self.logger = logging.getLogger("mayskull.kernel")
    
    def boot(self) -> bool:
        """Boot the MaySkull kernel"""
        with self._lock:
            if self.state != "initialized":
                return False
            
            self.state = "booting"
            self.started_at = datetime.utcnow()
            
            try:
                self._init_core_subsystems()
                self._init_intelligence_subsystems()
                self._init_memory_subsystems()
                self._init_governance_subsystems()
                
                self.state = "running"
                self.logger.info(f"MaySkull Kernel {{self.VERSION}} booted successfully")
                return True
                
            except Exception as e:
                self.state = "failed"
                self.logger.error(f"Kernel boot failed: {{e}}")
                return False
    
    def shutdown(self) -> bool:
        """Shutdown the kernel"""
        with self._lock:
            if self.state != "running":
                return False
            
            self.state = "shutting_down"
            
            for name, subsystem in self._subsystems.items():
                if hasattr(subsystem, "shutdown"):
                    subsystem.shutdown()
            
            self.state = "stopped"
            return True
    
    def _init_core_subsystems(self) -> None:
        """Initialize core subsystems"""
        self._subsystems["scheduler"] = None  # Placeholder
        self._subsystems["event_bus"] = None  # Placeholder
    
    def _init_intelligence_subsystems(self) -> None:
        """Initialize intelligence subsystems"""
        pass
    
    def _init_memory_subsystems(self) -> None:
        """Initialize memory subsystems"""
        pass
    
    def _init_governance_subsystems(self) -> None:
        """Initialize governance subsystems"""
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """Get kernel status"""
        return {{
            "kernel_id": str(self.kernel_id),
            "version": self.VERSION,
            "state": self.state,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "subsystems": list(self._subsystems.keys())
        }}


def main():
    """Kernel entry point"""
    kernel = MaySkullKernel()
    kernel.boot()
    return kernel


if __name__ == "__main__":
    main()
'''
    
    def _generate_bootstrap_code(self, package: KernelPackage) -> str:
        """Generate bootstrap.py code"""
        return '''"""
MaySkull Kernel Bootstrap

Handles kernel initialization and bootstrap sequence.
"""

import logging
import os
from pathlib import Path
from typing import Dict, Optional, Any

from .kernel import MaySkullKernel


def bootstrap_kernel(
    config_path: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None
) -> MaySkullKernel:
    """Bootstrap MaySkull kernel"""
    # Load config
    kernel_config = config or {}
    
    if config_path and Path(config_path).exists():
        import json
        with open(config_path) as f:
            kernel_config.update(json.load(f))
    
    # Environment overrides
    if os.getenv("MAYSKULL_DEBUG"):
        kernel_config["debug"] = True
    
    if os.getenv("MAYSKULL_LOG_LEVEL"):
        kernel_config["log_level"] = os.getenv("MAYSKULL_LOG_LEVEL")
    
    # Configure logging
    log_level = kernel_config.get("log_level", "INFO")
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Create and boot kernel
    kernel = MaySkullKernel(config=kernel_config)
    kernel.boot()
    
    return kernel


def quick_start() -> MaySkullKernel:
    """Quick start with default config"""
    return bootstrap_kernel()
'''
    
    def _generate_runtime_code(self, package: KernelPackage) -> str:
        """Generate runtime.py code"""
        return '''"""
MaySkull Kernel Runtime

Runtime management for MaySkull AI OS.
"""

import asyncio
import threading
from datetime import datetime
from typing import Dict, Optional, Any


class KernelRuntime:
    """Kernel runtime manager"""
    
    def __init__(self, kernel):
        self.kernel = kernel
        self.started_at: Optional[datetime] = None
        self._running = False
        self._lock = threading.RLock()
    
    def start(self) -> bool:
        """Start runtime"""
        with self._lock:
            if self._running:
                return False
            self._running = True
            self.started_at = datetime.utcnow()
            return True
    
    def stop(self) -> bool:
        """Stop runtime"""
        with self._lock:
            if not self._running:
                return False
            self._running = False
            return True
    
    def is_running(self) -> bool:
        """Check if runtime is running"""
        return self._running
    
    async def run_async(self) -> None:
        """Run async event loop"""
        while self._running:
            await asyncio.sleep(0.1)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get runtime metrics"""
        uptime = 0
        if self.started_at:
            uptime = (datetime.utcnow() - self.started_at).total_seconds()
        
        return {
            "running": self._running,
            "uptime_seconds": uptime,
            "kernel_state": self.kernel.state
        }
'''
    
    def _generate_scheduler_code(self) -> str:
        """Generate scheduler.py code"""
        return '''"""
MaySkull Task Scheduler

Task scheduling and execution for MaySkull kernel.
"""

import heapq
import threading
from datetime import datetime
from typing import Callable, Dict, List, Optional, Any
from uuid import UUID, uuid4


class Task:
    """Scheduled task"""
    
    def __init__(
        self,
        task_id: UUID,
        func: Callable,
        args: tuple = (),
        kwargs: Optional[Dict] = None,
        priority: int = 0,
        scheduled_at: Optional[datetime] = None
    ):
        self.task_id = task_id
        self.func = func
        self.args = args
        self.kwargs = kwargs or {}
        self.priority = priority
        self.scheduled_at = scheduled_at or datetime.utcnow()
        self.executed = False
        self.result = None
        self.error = None
    
    def __lt__(self, other):
        return self.priority < other.priority


class TaskScheduler:
    """MaySkull task scheduler"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._queue: List[Task] = []
        self._tasks: Dict[UUID, Task] = {}
        self._running = False
    
    def schedule(
        self,
        func: Callable,
        args: tuple = (),
        kwargs: Optional[Dict] = None,
        priority: int = 0
    ) -> UUID:
        """Schedule a task"""
        with self._lock:
            task = Task(
                task_id=uuid4(),
                func=func,
                args=args,
                kwargs=kwargs,
                priority=priority
            )
            
            heapq.heappush(self._queue, task)
            self._tasks[task.task_id] = task
            
            return task.task_id
    
    def execute_next(self) -> Optional[Task]:
        """Execute next task in queue"""
        with self._lock:
            if not self._queue:
                return None
            
            task = heapq.heappop(self._queue)
            
            try:
                task.result = task.func(*task.args, **task.kwargs)
                task.executed = True
            except Exception as e:
                task.error = str(e)
                task.executed = True
            
            return task
    
    def get_task(self, task_id: UUID) -> Optional[Task]:
        """Get task by ID"""
        return self._tasks.get(task_id)
    
    def cancel(self, task_id: UUID) -> bool:
        """Cancel a scheduled task"""
        with self._lock:
            if task_id not in self._tasks:
                return False
            
            task = self._tasks.pop(task_id)
            self._queue = [t for t in self._queue if t.task_id != task_id]
            heapq.heapify(self._queue)
            
            return True
'''
    
    def _generate_event_bus_code(self) -> str:
        """Generate event_bus.py code"""
        return '''"""
MaySkull Event Bus

Event-driven communication for MaySkull kernel.
"""

import threading
from datetime import datetime
from typing import Callable, Dict, List, Any
from uuid import UUID, uuid4


class Event:
    """Kernel event"""
    
    def __init__(
        self,
        event_type: str,
        data: Any = None,
        source: str = ""
    ):
        self.event_id = uuid4()
        self.event_type = event_type
        self.data = data
        self.source = source
        self.timestamp = datetime.utcnow()


class EventBus:
    """MaySkull event bus"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._handlers: Dict[str, List[Callable]] = {}
        self._history: List[Event] = []
        self._max_history = 1000
    
    def subscribe(self, event_type: str, handler: Callable) -> None:
        """Subscribe to event type"""
        with self._lock:
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            self._handlers[event_type].append(handler)
    
    def unsubscribe(self, event_type: str, handler: Callable) -> bool:
        """Unsubscribe from event type"""
        with self._lock:
            if event_type not in self._handlers:
                return False
            
            if handler in self._handlers[event_type]:
                self._handlers[event_type].remove(handler)
                return True
            return False
    
    def publish(self, event: Event) -> int:
        """Publish event, returns number of handlers notified"""
        with self._lock:
            self._history.append(event)
            if len(self._history) > self._max_history:
                self._history = self._history[-self._max_history:]
            
            handlers = self._handlers.get(event.event_type, [])
            handlers += self._handlers.get("*", [])  # Wildcard handlers
            
            notified = 0
            for handler in handlers:
                try:
                    handler(event)
                    notified += 1
                except Exception:
                    pass
            
            return notified
    
    def emit(self, event_type: str, data: Any = None, source: str = "") -> int:
        """Emit event by type"""
        event = Event(event_type=event_type, data=data, source=source)
        return self.publish(event)
    
    def get_history(self, event_type: Optional[str] = None, limit: int = 100) -> List[Event]:
        """Get event history"""
        with self._lock:
            if event_type:
                events = [e for e in self._history if e.event_type == event_type]
            else:
                events = list(self._history)
            return events[-limit:]
'''
    
    def _generate_config_loader_code(self) -> str:
        """Generate config_loader.py code"""
        return '''"""
MaySkull Configuration Loader

Configuration management for MaySkull kernel.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigLoader:
    """MaySkull configuration loader"""
    
    DEFAULT_CONFIG = {
        "kernel": {
            "name": "mayskull",
            "debug": False,
            "log_level": "INFO"
        },
        "intelligence": {
            "enabled": True,
            "default_provider": "openai"
        },
        "memory": {
            "enabled": True,
            "max_memory_mb": 1024
        },
        "governance": {
            "enabled": True,
            "audit_logging": True
        }
    }
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = Path(config_path) if config_path else None
        self._config: Dict[str, Any] = dict(self.DEFAULT_CONFIG)
    
    def load(self) -> Dict[str, Any]:
        """Load configuration"""
        # Load from file
        if self.config_path and self.config_path.exists():
            with open(self.config_path) as f:
                if self.config_path.suffix == ".json":
                    file_config = json.load(f)
                elif self.config_path.suffix in (".yaml", ".yml"):
                    try:
                        import yaml
                        file_config = yaml.safe_load(f)
                    except ImportError:
                        file_config = {}
                else:
                    file_config = {}
                
                self._deep_merge(self._config, file_config)
        
        # Environment overrides
        self._apply_env_overrides()
        
        return self._config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get config value by dot-notation key"""
        parts = key.split(".")
        value = self._config
        
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set config value by dot-notation key"""
        parts = key.split(".")
        config = self._config
        
        for part in parts[:-1]:
            if part not in config:
                config[part] = {}
            config = config[part]
        
        config[parts[-1]] = value
    
    def _deep_merge(self, base: Dict, override: Dict) -> None:
        """Deep merge override into base"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value
    
    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides"""
        env_prefix = "MAYSKULL_"
        
        for key, value in os.environ.items():
            if key.startswith(env_prefix):
                config_key = key[len(env_prefix):].lower().replace("__", ".")
                
                # Type conversion
                if value.lower() in ("true", "false"):
                    value = value.lower() == "true"
                elif value.isdigit():
                    value = int(value)
                
                self.set(config_key, value)
'''
    
    # ========================================================================
    # CONFIGURATION
    # ========================================================================
    
    def _default_kernel_config(self, distro_type: DistroType) -> Dict[str, Any]:
        """Get default kernel config for distro type"""
        base = {
            "kernel_name": "mayskull",
            "version": "1.0.0",
            "debug": False,
            "log_level": "INFO",
            "max_threads": 16,
            "event_queue_size": 10000
        }
        
        type_config = {
            DistroType.SOVEREIGN: {
                "offline_mode": True,
                "external_connections": False,
                "local_models_only": True
            },
            DistroType.ENTERPRISE: {
                "audit_logging": True,
                "compliance_mode": True,
                "multi_tenant": True
            },
            DistroType.DEVELOPER: {
                "debug": True,
                "hot_reload": True,
                "dev_tools": True
            },
            DistroType.EDGE: {
                "low_memory_mode": True,
                "lightweight": True,
                "max_threads": 4
            },
            DistroType.EMBEDDED: {
                "minimal_mode": True,
                "max_threads": 2,
                "event_queue_size": 1000
            },
            DistroType.API: {
                "api_mode": True,
                "headless": True
            },
            DistroType.LOCAL: {
                "local_mode": True,
                "desktop_integration": True
            },
            DistroType.CLOUD: {
                "distributed_mode": True,
                "auto_scaling": True
            },
            DistroType.HYBRID: {
                "hybrid_mode": True,
                "edge_sync": True,
                "cloud_backup": True
            }
        }
        
        base.update(type_config.get(distro_type, {}))
        return base
    
    def _default_boot_config(self, distro_type: DistroType) -> Dict[str, Any]:
        """Get default boot config for distro type"""
        return {
            "boot_sequence": [
                "init_logging",
                "load_config",
                "init_event_bus",
                "init_scheduler",
                "init_subsystems",
                "start_runtime"
            ],
            "boot_timeout_seconds": 60,
            "parallel_init": True,
            "fail_fast": True,
            "recovery_mode": False
        }
    
    def _calculate_dependencies(
        self,
        include_intelligence: bool,
        include_memory: bool,
        include_governance: bool,
        distro_type: DistroType
    ) -> List[str]:
        """Calculate package dependencies"""
        deps = [
            "pydantic>=2.0",
            "pyyaml>=6.0",
            "structlog>=23.0"
        ]
        
        if include_intelligence:
            deps.extend([
                "openai>=1.0",
                "anthropic>=0.5",
                "tiktoken>=0.5"
            ])
        
        if include_memory:
            deps.extend([
                "chromadb>=0.4",
                "numpy>=1.24"
            ])
        
        if include_governance:
            deps.extend([
                "cryptography>=41.0"
            ])
        
        if distro_type == DistroType.CLOUD:
            deps.extend([
                "kubernetes>=28.0",
                "redis>=5.0"
            ])
        
        if distro_type == DistroType.API:
            deps.extend([
                "fastapi>=0.100",
                "uvicorn>=0.23"
            ])
        
        return deps
    
    def _optional_dependencies(self, distro_type: DistroType) -> Dict[str, List[str]]:
        """Get optional dependencies"""
        return {
            "dev": ["pytest>=7.0", "black>=23.0", "mypy>=1.0"],
            "cloud": ["kubernetes>=28.0", "redis>=5.0"],
            "gpu": ["torch>=2.0", "transformers>=4.30"],
            "full": ["langchain>=0.1", "llama-index>=0.9"]
        }
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def _calculate_checksum(self, file_path: Path) -> str:
        """Calculate SHA256 checksum"""
        if not file_path.exists():
            return ""
        
        import hashlib
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    def _sign_package(self, package: KernelPackage, signing_key: str) -> str:
        """Sign kernel package"""
        import hmac
        import hashlib
        
        data = f"{package.kernel_id}:{package.version}:{package.checksum_sha256}"
        signature = hmac.new(
            signing_key.encode(),
            data.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    def get_package(self, kernel_id: UUID) -> Optional[KernelPackage]:
        """Get kernel package by ID"""
        return self._packages.get(kernel_id)
    
    def list_packages(self) -> List[KernelPackage]:
        """List all kernel packages"""
        return list(self._packages.values())
