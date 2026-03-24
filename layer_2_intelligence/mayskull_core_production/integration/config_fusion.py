"""
MaySkull Config Fusion v1.0.0 - Unified configuration management
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Set
from uuid import UUID, uuid4
from pathlib import Path
import threading
import logging
import json
import yaml

logger = logging.getLogger(__name__)

@dataclass
class ConfigSource:
    source_id: UUID
    name: str
    source_type: str  # file, env, remote, memory
    path: Optional[str] = None
    priority: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ConfigEntry:
    key: str
    value: Any
    source_id: UUID
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

class ConfigFusion:
    """Unified configuration across all MaySkull systems"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._sources: Dict[UUID, ConfigSource] = {}
        self._configs: Dict[str, ConfigEntry] = {}
        self._overrides: Dict[str, Any] = {}
        self._watchers: Dict[str, List[callable]] = {}
        logger.info("MaySkull ConfigFusion initialized")
    
    def register_source(self, name: str, source_type: str, path: Optional[str] = None, priority: int = 0) -> ConfigSource:
        with self._lock:
            source = ConfigSource(source_id=uuid4(), name=name, source_type=source_type, path=path, priority=priority)
            self._sources[source.source_id] = source
            return source
    
    def set(self, key: str, value: Any, source_id: Optional[UUID] = None) -> None:
        with self._lock:
            src_id = source_id or (list(self._sources.keys())[0] if self._sources else uuid4())
            if key in self._configs:
                self._configs[key].value = value
                self._configs[key].version += 1
                self._configs[key].updated_at = datetime.utcnow()
            else:
                self._configs[key] = ConfigEntry(key=key, value=value, source_id=src_id)
            self._notify_watchers(key, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            if key in self._overrides:
                return self._overrides[key]
            entry = self._configs.get(key)
            return entry.value if entry else default
    
    def override(self, key: str, value: Any) -> None:
        with self._lock:
            self._overrides[key] = value
    
    def watch(self, key: str, callback: callable) -> None:
        with self._lock:
            if key not in self._watchers:
                self._watchers[key] = []
            self._watchers[key].append(callback)
    
    def _notify_watchers(self, key: str, value: Any) -> None:
        for callback in self._watchers.get(key, []):
            try:
                callback(key, value)
            except Exception as e:
                logger.error(f"Watcher error for {key}: {e}")
    
    def load_yaml(self, path: Path, source_name: str = "yaml") -> int:
        source = self.register_source(source_name, "file", str(path))
        count = 0
        if path.exists():
            with open(path) as f:
                data = yaml.safe_load(f) or {}
            for key, value in self._flatten(data).items():
                self.set(key, value, source.source_id)
                count += 1
        return count
    
    def load_json(self, path: Path, source_name: str = "json") -> int:
        source = self.register_source(source_name, "file", str(path))
        count = 0
        if path.exists():
            with open(path) as f:
                data = json.load(f)
            for key, value in self._flatten(data).items():
                self.set(key, value, source.source_id)
                count += 1
        return count
    
    def _flatten(self, data: Dict, prefix: str = "") -> Dict[str, Any]:
        result = {}
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                result.update(self._flatten(value, full_key))
            else:
                result[full_key] = value
        return result
    
    def get_all(self) -> Dict[str, Any]:
        with self._lock:
            result = {k: v.value for k, v in self._configs.items()}
            result.update(self._overrides)
            return result
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_sources": len(self._sources),
                "total_configs": len(self._configs),
                "total_overrides": len(self._overrides),
                "total_watchers": sum(len(w) for w in self._watchers.values())
            }
