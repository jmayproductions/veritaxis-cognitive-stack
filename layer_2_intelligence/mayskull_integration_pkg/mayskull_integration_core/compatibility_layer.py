"""
MaySkull Compatibility Layer v1.0.0 - Zero breaking changes, progressive migration
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable, Set
from uuid import UUID, uuid4
from enum import Enum
import threading
import logging

logger = logging.getLogger(__name__)

class CompatMode(Enum):
    NATIVE = "native"
    HYBRID = "hybrid"
    LEGACY = "legacy"

class MigrationPhase(Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ROLLED_BACK = "rolled_back"

@dataclass
class CompatibilityRule:
    rule_id: UUID
    name: str
    source_version: str
    target_version: str
    adapter: Optional[Callable] = None
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class MigrationState:
    migration_id: UUID
    component: str
    from_mode: CompatMode
    to_mode: CompatMode
    phase: MigrationPhase = MigrationPhase.NOT_STARTED
    progress: float = 0.0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

class CompatibilityLayer:
    """Ensure backward compatibility and progressive migration"""
    
    def __init__(self, default_mode: CompatMode = CompatMode.HYBRID):
        self._lock = threading.RLock()
        self._mode = default_mode
        self._rules: Dict[UUID, CompatibilityRule] = {}
        self._migrations: Dict[UUID, MigrationState] = {}
        self._component_modes: Dict[str, CompatMode] = {}
        self._adapters: Dict[str, Callable] = {}
        logger.info(f"MaySkull CompatibilityLayer initialized (mode={default_mode.value})")
    
    def set_mode(self, mode: CompatMode) -> None:
        with self._lock:
            self._mode = mode
    
    def get_mode(self) -> CompatMode:
        with self._lock:
            return self._mode
    
    def add_rule(self, name: str, source_version: str, target_version: str, adapter: Optional[Callable] = None) -> CompatibilityRule:
        with self._lock:
            rule = CompatibilityRule(
                rule_id=uuid4(), name=name, source_version=source_version,
                target_version=target_version, adapter=adapter
            )
            self._rules[rule.rule_id] = rule
            return rule
    
    def apply_compatibility(self, data: Any, source_version: str, target_version: str) -> Any:
        with self._lock:
            for rule in self._rules.values():
                if rule.active and rule.source_version == source_version and rule.target_version == target_version:
                    if rule.adapter:
                        return rule.adapter(data)
            return data
    
    def start_migration(self, component: str, from_mode: CompatMode, to_mode: CompatMode) -> MigrationState:
        with self._lock:
            migration = MigrationState(
                migration_id=uuid4(), component=component,
                from_mode=from_mode, to_mode=to_mode,
                phase=MigrationPhase.IN_PROGRESS, started_at=datetime.utcnow()
            )
            self._migrations[migration.migration_id] = migration
            return migration
    
    def update_migration(self, migration_id: UUID, progress: float) -> bool:
        with self._lock:
            migration = self._migrations.get(migration_id)
            if not migration:
                return False
            migration.progress = min(1.0, max(0.0, progress))
            if migration.progress >= 1.0:
                migration.phase = MigrationPhase.COMPLETED
                migration.completed_at = datetime.utcnow()
                self._component_modes[migration.component] = migration.to_mode
            return True
    
    def rollback_migration(self, migration_id: UUID) -> bool:
        with self._lock:
            migration = self._migrations.get(migration_id)
            if not migration:
                return False
            migration.phase = MigrationPhase.ROLLED_BACK
            self._component_modes[migration.component] = migration.from_mode
            return True
    
    def get_component_mode(self, component: str) -> CompatMode:
        with self._lock:
            return self._component_modes.get(component, self._mode)
    
    def register_adapter(self, key: str, adapter: Callable) -> None:
        with self._lock:
            self._adapters[key] = adapter
    
    def adapt(self, key: str, data: Any) -> Any:
        with self._lock:
            adapter = self._adapters.get(key)
            if adapter:
                return adapter(data)
            return data
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "current_mode": self._mode.value,
                "total_rules": len(self._rules),
                "active_rules": sum(1 for r in self._rules.values() if r.active),
                "total_migrations": len(self._migrations),
                "components_migrated": len(self._component_modes),
                "total_adapters": len(self._adapters)
            }
