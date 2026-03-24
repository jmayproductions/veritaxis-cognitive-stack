"""
Configuration File Watcher

Monitors YAML configuration files for changes and triggers hot reloads.
Enables zero-downtime configuration updates without redeployment.

Key Features:
- File modification detection
- Atomic reload triggers
- Error handling and rollback
- Audit logging
- Configurable watch interval

Example:
    >>> def on_reload():
    ...     config = loader.load()
    ...     engine.update_config(config)
    >>> 
    >>> watcher = ConfigWatcher("policies.yaml", on_reload)
    >>> watcher.start_background()  # Non-blocking
"""

import os
import time
import threading
from typing import Callable, Optional
from pathlib import Path

from gde.audit import audit_log


class ConfigWatcher:
    """
    Watches configuration file for changes and triggers reloads.
    
    This watcher monitors file modification times and calls a reload
    callback when changes are detected. It handles errors gracefully
    and logs all reload attempts.
    
    Example:
        >>> loader = YAMLConfigLoader("policies.yaml")
        >>> engine = GracefulDegradationEngine(loader.load())
        >>> 
        >>> def reload_callback():
        ...     try:
        ...         new_config = loader.load()
        ...         engine.update_config(new_config)
        ...         print("Config reloaded successfully")
        ...     except Exception as e:
        ...         print(f"Reload failed: {e}")
        >>> 
        >>> watcher = ConfigWatcher("policies.yaml", reload_callback)
        >>> watcher.start_background()  # Runs in background thread
    """
    
    def __init__(
        self,
        path: str,
        on_reload: Callable[[], None],
        interval: float = 2.0,
        auto_reload: bool = True
    ):
        """
        Initialize configuration watcher.
        
        Args:
            path: Path to configuration file to watch
            on_reload: Callback function to call on file changes
            interval: Check interval in seconds (default: 2.0)
            auto_reload: Whether to automatically reload on changes (default: True)
        """
        self.path = Path(path)
        self.on_reload = on_reload
        self.interval = interval
        self.auto_reload = auto_reload
        
        # State tracking
        self._last_mtime: Optional[float] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._reload_count = 0
        self._error_count = 0
        
        # Initialize last modified time
        if self.path.exists():
            self._last_mtime = self.path.stat().st_mtime
            audit_log("config_watcher_initialized", {
                "path": str(self.path),
                "interval": self.interval,
                "initial_mtime": self._last_mtime
            })
        else:
            audit_log("config_watcher_warning", {
                "path": str(self.path),
                "error": "file_not_found"
            })
    
    def check_for_changes(self) -> bool:
        """
        Check if file has been modified since last check.
        
        Returns:
            True if file was modified, False otherwise
        """
        try:
            if not self.path.exists():
                audit_log("config_file_missing", {"path": str(self.path)})
                return False
            
            current_mtime = self.path.stat().st_mtime
            
            if self._last_mtime is None:
                # First check
                self._last_mtime = current_mtime
                return False
            
            if current_mtime != self._last_mtime:
                audit_log("config_change_detected", {
                    "path": str(self.path),
                    "old_mtime": self._last_mtime,
                    "new_mtime": current_mtime,
                    "delta_seconds": current_mtime - self._last_mtime
                })
                self._last_mtime = current_mtime
                return True
            
            return False
            
        except Exception as e:
            audit_log("config_watcher_error", {
                "path": str(self.path),
                "error": type(e).__name__,
                "details": str(e)
            })
            return False
    
    def trigger_reload(self):
        """
        Manually trigger configuration reload.
        
        Calls the reload callback and logs the attempt.
        """
        start_time = time.time()
        
        try:
            audit_log("config_reload_triggered", {
                "path": str(self.path),
                "reload_count": self._reload_count + 1
            })
            
            # Call reload callback
            self.on_reload()
            
            duration_ms = (time.time() - start_time) * 1000
            self._reload_count += 1
            
            audit_log("config_reload_success", {
                "path": str(self.path),
                "reload_count": self._reload_count,
                "duration_ms": duration_ms
            })
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            self._error_count += 1
            
            audit_log("config_reload_failed", {
                "path": str(self.path),
                "error": type(e).__name__,
                "details": str(e),
                "error_count": self._error_count,
                "duration_ms": duration_ms
            })
            
            # Don't re-raise - watcher should continue running
    
    def watch_once(self):
        """
        Perform one check for file changes.
        
        If changes detected and auto_reload is True, triggers reload.
        """
        if self.check_for_changes() and self.auto_reload:
            self.trigger_reload()
    
    def watch_loop(self):
        """
        Continuous watch loop (blocking).
        
        Runs until stop() is called. Checks for changes at configured interval.
        """
        audit_log("config_watcher_started", {
            "path": str(self.path),
            "interval": self.interval
        })
        
        self._running = True
        
        while self._running:
            try:
                self.watch_once()
                time.sleep(self.interval)
                
            except KeyboardInterrupt:
                audit_log("config_watcher_interrupted", {
                    "path": str(self.path)
                })
                break
            
            except Exception as e:
                audit_log("config_watcher_loop_error", {
                    "path": str(self.path),
                    "error": type(e).__name__,
                    "details": str(e)
                })
                # Continue running despite errors
                time.sleep(self.interval)
        
        audit_log("config_watcher_stopped", {
            "path": str(self.path),
            "reload_count": self._reload_count,
            "error_count": self._error_count
        })
    
    def start_background(self):
        """
        Start watcher in background thread (non-blocking).
        
        Returns:
            Thread object
        """
        if self._running:
            audit_log("config_watcher_warning", {
                "path": str(self.path),
                "warning": "already_running"
            })
            return self._thread
        
        self._thread = threading.Thread(
            target=self.watch_loop,
            name=f"ConfigWatcher-{self.path.name}",
            daemon=True
        )
        self._thread.start()
        
        return self._thread
    
    def stop(self):
        """
        Stop watcher gracefully.
        """
        if not self._running:
            return
        
        audit_log("config_watcher_stopping", {
            "path": str(self.path)
        })
        
        self._running = False
        
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=self.interval * 2)
    
    @property
    def is_running(self) -> bool:
        """Check if watcher is currently running"""
        return self._running
    
    @property
    def stats(self) -> dict:
        """Get watcher statistics"""
        return {
            "path": str(self.path),
            "running": self._running,
            "reload_count": self._reload_count,
            "error_count": self._error_count,
            "last_mtime": self._last_mtime,
            "interval": self.interval
        }
