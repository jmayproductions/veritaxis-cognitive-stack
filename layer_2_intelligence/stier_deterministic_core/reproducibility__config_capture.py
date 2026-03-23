# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Config Capture
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from pathlib import Path
import uuid
import hashlib
import json
import copy


@dataclass
class ConfigSnapshot:
    """Snapshot of configuration state."""
    snapshot_id: str
    captured_at: datetime
    configs: Dict[str, Dict[str, Any]]
    sources: Dict[str, str]
    hash: str


class ConfigCapture:
    """
    Captures configuration for reproducibility.
    
    Captures:
    - Application configs
    - Framework settings
    - Feature flags
    """
    
    def __init__(self):
        self._snapshots: Dict[str, ConfigSnapshot] = {}
        self._registered_configs: Dict[str, Dict[str, Any]] = {}
        self._config_sources: Dict[str, str] = {}
        self._sensitive_keys: Set[str] = {
            "password", "secret", "token", "key", "api_key",
            "auth", "credential", "private",
        }
    
    def register_config(
        self,
        name: str,
        config: Dict[str, Any],
        source: str = "memory",
    ) -> None:
        """Register a configuration for capture."""
        self._registered_configs[name] = copy.deepcopy(config)
        self._config_sources[name] = source
    
    def update_config(
        self,
        name: str,
        updates: Dict[str, Any],
    ) -> bool:
        """Update a registered configuration."""
        if name not in self._registered_configs:
            return False
        
        for key, value in updates.items():
            self._registered_configs[name][key] = value
        return True
    
    def capture(
        self,
        redact_sensitive: bool = True,
    ) -> ConfigSnapshot:
        """Capture current configuration state."""
        configs = {}
        
        for name, config in self._registered_configs.items():
            if redact_sensitive:
                configs[name] = self._redact_sensitive(config)
            else:
                configs[name] = copy.deepcopy(config)
        
        # Compute hash
        hash_str = hashlib.sha256(
            json.dumps(configs, sort_keys=True, default=str).encode()
        ).hexdigest()
        
        snapshot = ConfigSnapshot(
            snapshot_id=str(uuid.uuid4()),
            captured_at=datetime.now(),
            configs=configs,
            sources=self._config_sources.copy(),
            hash=hash_str,
        )
        
        self._snapshots[snapshot.snapshot_id] = snapshot
        return snapshot
    
    def _redact_sensitive(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Redact sensitive values from config."""
        result = {}
        
        for key, value in config.items():
            key_lower = key.lower()
            is_sensitive = any(s in key_lower for s in self._sensitive_keys)
            
            if is_sensitive:
                result[key] = "[REDACTED]"
            elif isinstance(value, dict):
                result[key] = self._redact_sensitive(value)
            else:
                result[key] = copy.deepcopy(value)
        
        return result
    
    def compare(
        self,
        snapshot1: ConfigSnapshot,
        snapshot2: ConfigSnapshot,
    ) -> Dict[str, Any]:
        """Compare two config snapshots."""
        differences = {}
        
        all_configs = set(snapshot1.configs) | set(snapshot2.configs)
        
        for config_name in all_configs:
            c1 = snapshot1.configs.get(config_name, {})
            c2 = snapshot2.configs.get(config_name, {})
            
            config_diff = self._compare_dicts(c1, c2)
            if config_diff:
                differences[config_name] = config_diff
        
        return differences
    
    def _compare_dicts(
        self,
        d1: Dict[str, Any],
        d2: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compare two dictionaries."""
        diff = {}
        all_keys = set(d1.keys()) | set(d2.keys())
        
        for key in all_keys:
            if key not in d1:
                diff[key] = {"added": d2[key]}
            elif key not in d2:
                diff[key] = {"removed": d1[key]}
            elif d1[key] != d2[key]:
                if isinstance(d1[key], dict) and isinstance(d2[key], dict):
                    nested = self._compare_dicts(d1[key], d2[key])
                    if nested:
                        diff[key] = nested
                else:
                    diff[key] = {"before": d1[key], "after": d2[key]}
        
        return diff
    
    def load_from_file(
        self,
        path: Path,
        name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Load configuration from file."""
        if not path.exists():
            return None
        
        name = name or path.stem
        
        with open(path) as f:
            if path.suffix == ".json":
                config = json.load(f)
            else:
                config = {}
        
        self.register_config(name, config, source=str(path))
        return config
    
    def add_sensitive_key(self, key: str) -> None:
        """Add a key pattern to redact."""
        self._sensitive_keys.add(key.lower())
    
    def get_snapshot(self, snapshot_id: str) -> Optional[ConfigSnapshot]:
        """Get a snapshot by ID."""
        return self._snapshots.get(snapshot_id)
    
    def get_config(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a registered config."""
        config = self._registered_configs.get(name)
        return copy.deepcopy(config) if config else None
    
    def export_snapshot(self, snapshot: ConfigSnapshot) -> Dict[str, Any]:
        """Export snapshot to dictionary."""
        return {
            "snapshot_id": snapshot.snapshot_id,
            "captured_at": snapshot.captured_at.isoformat(),
            "configs": snapshot.configs,
            "sources": snapshot.sources,
            "hash": snapshot.hash,
        }
    
    def import_snapshot(self, data: Dict[str, Any]) -> ConfigSnapshot:
        """Import snapshot from dictionary."""
        snapshot = ConfigSnapshot(
            snapshot_id=data["snapshot_id"],
            captured_at=datetime.fromisoformat(data["captured_at"]),
            configs=data["configs"],
            sources=data["sources"],
            hash=data["hash"],
        )
        self._snapshots[snapshot.snapshot_id] = snapshot
        return snapshot
    
    def get_stats(self) -> Dict[str, Any]:
        """Get capture statistics."""
        return {
            "total_snapshots": len(self._snapshots),
            "registered_configs": len(self._registered_configs),
            "sensitive_keys": len(self._sensitive_keys),
        }
