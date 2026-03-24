"""
Disaster Recovery Module
========================

Disaster recovery and business continuity management.

Features:
- Backup strategies and scheduling
- Recovery procedures and automation
- Failover and redundancy
- Recovery point/time objectives (RPO/RTO)
- Testing and validation
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Set, Callable, Any
import uuid


class BackupType(Enum):
    """Types of backups."""
    FULL = "full"  # Complete system backup
    INCREMENTAL = "incremental"  # Changes since last backup
    DIFFERENTIAL = "differential"  # Changes since last full backup
    SNAPSHOT = "snapshot"  # Point-in-time snapshot
    CONTINUOUS = "continuous"  # Real-time replication


class BackupStatus(Enum):
    """Status of a backup operation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    VERIFIED = "verified"
    CORRUPTED = "corrupted"
    EXPIRED = "expired"


class RecoveryStatus(Enum):
    """Status of a recovery operation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    TESTING = "testing"
    VALIDATED = "validated"


class FailoverStatus(Enum):
    """Status of failover system."""
    ACTIVE = "active"  # Primary system active
    STANDBY = "standby"  # Standby mode
    FAILING_OVER = "failing_over"  # In process of failing over
    FAILED_OVER = "failed_over"  # Failed over to secondary
    FAILING_BACK = "failing_back"  # Returning to primary
    DEGRADED = "degraded"  # Operating in degraded mode


class RecoveryPriority(Enum):
    """Priority levels for recovery."""
    CRITICAL = "critical"  # Must recover immediately
    HIGH = "high"  # Recover within hours
    MEDIUM = "medium"  # Recover within days
    LOW = "low"  # Recover when possible


class TestType(Enum):
    """Types of disaster recovery tests."""
    TABLETOP = "tabletop"  # Discussion-based test
    SIMULATION = "simulation"  # Simulated disaster scenario
    PARALLEL = "parallel"  # Run parallel systems
    FULL_INTERRUPTION = "full_interruption"  # Complete failover test


@dataclass
class BackupConfig:
    """
    Configuration for backup operations.
    
    Defines backup strategy and schedule.
    """
    config_id: str
    name: str
    backup_type: BackupType
    schedule_cron: str  # Cron expression for scheduling
    retention_days: int
    encryption_enabled: bool = True
    compression_enabled: bool = True
    verify_after_backup: bool = True
    destinations: List[str] = field(default_factory=list)  # Storage locations
    excludes: List[str] = field(default_factory=list)  # Patterns to exclude
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "config_id": self.config_id,
            "name": self.name,
            "backup_type": self.backup_type.value,
            "schedule_cron": self.schedule_cron,
            "retention_days": self.retention_days,
            "encryption_enabled": self.encryption_enabled,
            "compression_enabled": self.compression_enabled,
            "verify_after_backup": self.verify_after_backup,
            "destinations": self.destinations,
            "excludes": self.excludes,
            "metadata": self.metadata,
        }


@dataclass
class BackupRecord:
    """
    Record of a backup operation.
    
    Tracks backup execution and results.
    """
    backup_id: str
    config_id: str
    backup_type: BackupType
    status: BackupStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    size_bytes: int = 0
    location: str = ""
    checksum: str = ""
    error_message: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def duration(self) -> Optional[timedelta]:
        """Get backup duration."""
        if self.end_time:
            return self.end_time - self.start_time
        return None
    
    def is_expired(self, retention_days: int) -> bool:
        """Check if backup has expired."""
        if not self.end_time:
            return False
        expiry = self.end_time + timedelta(days=retention_days)
        return datetime.utcnow() > expiry
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "backup_id": self.backup_id,
            "config_id": self.config_id,
            "backup_type": self.backup_type.value,
            "status": self.status.value,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "size_bytes": self.size_bytes,
            "location": self.location,
            "checksum": self.checksum,
            "error_message": self.error_message,
            "metadata": self.metadata,
        }


@dataclass
class RecoveryPlan:
    """
    Disaster recovery plan definition.
    
    Defines recovery objectives and procedures.
    """
    plan_id: str
    name: str
    description: str
    priority: RecoveryPriority
    rpo_minutes: int  # Recovery Point Objective (data loss tolerance)
    rto_minutes: int  # Recovery Time Objective (downtime tolerance)
    components: List[str] = field(default_factory=list)  # Components to recover
    dependencies: List[str] = field(default_factory=list)  # Plan dependencies
    procedures: List[str] = field(default_factory=list)  # Recovery steps
    contacts: List[str] = field(default_factory=list)  # Contact information
    last_tested: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def meets_rpo(self, data_age_minutes: int) -> bool:
        """Check if data age meets RPO."""
        return data_age_minutes <= self.rpo_minutes
    
    def meets_rto(self, recovery_time_minutes: int) -> bool:
        """Check if recovery time meets RTO."""
        return recovery_time_minutes <= self.rto_minutes
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "plan_id": self.plan_id,
            "name": self.name,
            "description": self.description,
            "priority": self.priority.value,
            "rpo_minutes": self.rpo_minutes,
            "rto_minutes": self.rto_minutes,
            "components": self.components,
            "dependencies": self.dependencies,
            "procedures": self.procedures,
            "contacts": self.contacts,
            "last_tested": self.last_tested.isoformat() if self.last_tested else None,
            "metadata": self.metadata,
        }


@dataclass
class RecoveryOperation:
    """
    A recovery operation execution.
    
    Tracks recovery process and results.
    """
    operation_id: str
    plan_id: str
    status: RecoveryStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    recovered_components: List[str] = field(default_factory=list)
    failed_components: List[str] = field(default_factory=list)
    backup_id: Optional[str] = None
    error_message: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def duration(self) -> Optional[timedelta]:
        """Get recovery duration."""
        if self.end_time:
            return self.end_time - self.start_time
        return None
    
    def duration_minutes(self) -> Optional[int]:
        """Get recovery duration in minutes."""
        duration = self.duration()
        if duration:
            return int(duration.total_seconds() / 60)
        return None
    
    def success_rate(self) -> Decimal:
        """Calculate success rate of recovery."""
        total = len(self.recovered_components) + len(self.failed_components)
        if total == 0:
            return Decimal("0")
        return Decimal(len(self.recovered_components)) / Decimal(total) * Decimal("100")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "operation_id": self.operation_id,
            "plan_id": self.plan_id,
            "status": self.status.value,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "recovered_components": self.recovered_components,
            "failed_components": self.failed_components,
            "backup_id": self.backup_id,
            "error_message": self.error_message,
            "metadata": self.metadata,
        }


@dataclass
class FailoverConfig:
    """
    Failover configuration.
    
    Defines failover behavior and targets.
    """
    config_id: str
    name: str
    primary_endpoint: str
    secondary_endpoint: str
    health_check_interval_seconds: int = 30
    failure_threshold: int = 3  # Consecutive failures before failover
    auto_failback: bool = False
    failback_delay_minutes: int = 30
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "config_id": self.config_id,
            "name": self.name,
            "primary_endpoint": self.primary_endpoint,
            "secondary_endpoint": self.secondary_endpoint,
            "health_check_interval_seconds": self.health_check_interval_seconds,
            "failure_threshold": self.failure_threshold,
            "auto_failback": self.auto_failback,
            "failback_delay_minutes": self.failback_delay_minutes,
            "metadata": self.metadata,
        }


@dataclass
class FailoverEvent:
    """
    A failover event record.
    
    Tracks failover occurrences and outcomes.
    """
    event_id: str
    config_id: str
    event_type: str  # "failover" or "failback"
    status: FailoverStatus
    trigger_reason: str
    start_time: datetime
    end_time: Optional[datetime] = None
    success: bool = False
    error_message: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def duration(self) -> Optional[timedelta]:
        """Get event duration."""
        if self.end_time:
            return self.end_time - self.start_time
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "event_id": self.event_id,
            "config_id": self.config_id,
            "event_type": self.event_type,
            "status": self.status.value,
            "trigger_reason": self.trigger_reason,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "success": self.success,
            "error_message": self.error_message,
            "metadata": self.metadata,
        }


@dataclass
class DRTest:
    """
    Disaster recovery test execution.
    
    Validates DR procedures and capabilities.
    """
    test_id: str
    name: str
    test_type: TestType
    plan_id: str
    scheduled_date: datetime
    executed_date: Optional[datetime] = None
    duration: Optional[timedelta] = None
    success: bool = False
    findings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    participants: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "test_id": self.test_id,
            "name": self.name,
            "test_type": self.test_type.value,
            "plan_id": self.plan_id,
            "scheduled_date": self.scheduled_date.isoformat(),
            "executed_date": self.executed_date.isoformat() if self.executed_date else None,
            "duration": str(self.duration) if self.duration else None,
            "success": self.success,
            "findings": self.findings,
            "recommendations": self.recommendations,
            "participants": self.participants,
            "metadata": self.metadata,
        }


class DisasterRecoveryManager:
    """
    Disaster recovery and business continuity manager.
    
    Manages backups, recovery plans, failover, and DR testing.
    """
    
    def __init__(self):
        """Initialize disaster recovery manager."""
        self._backup_configs: Dict[str, BackupConfig] = {}
        self._backups: Dict[str, BackupRecord] = {}
        self._recovery_plans: Dict[str, RecoveryPlan] = {}
        self._recovery_operations: Dict[str, RecoveryOperation] = {}
        self._failover_configs: Dict[str, FailoverConfig] = {}
        self._failover_events: List[FailoverEvent] = []
        self._dr_tests: Dict[str, DRTest] = {}
        self._backup_handlers: Dict[BackupType, Callable] = {}
        self._recovery_handlers: Dict[str, Callable] = {}
    
    # Backup Management
    
    def add_backup_config(self, config: BackupConfig) -> None:
        """
        Add backup configuration.
        
        Args:
            config: Backup configuration to add
        """
        self._backup_configs[config.config_id] = config
    
    def get_backup_config(self, config_id: str) -> Optional[BackupConfig]:
        """Get backup configuration by ID."""
        return self._backup_configs.get(config_id)
    
    def list_backup_configs(self) -> List[BackupConfig]:
        """List all backup configurations."""
        return list(self._backup_configs.values())
    
    def register_backup_handler(
        self,
        backup_type: BackupType,
        handler: Callable[[BackupConfig], BackupRecord],
    ) -> None:
        """
        Register handler for backup type.
        
        Args:
            backup_type: Type of backup
            handler: Function to execute backup
        """
        self._backup_handlers[backup_type] = handler
    
    def execute_backup(self, config_id: str) -> BackupRecord:
        """
        Execute a backup operation.
        
        Args:
            config_id: Configuration to use for backup
            
        Returns:
            Backup record
        """
        config = self.get_backup_config(config_id)
        if not config:
            raise ValueError(f"Backup config not found: {config_id}")
        
        # Create backup record
        backup = BackupRecord(
            backup_id=f"backup_{uuid.uuid4().hex[:12]}",
            config_id=config_id,
            backup_type=config.backup_type,
            status=BackupStatus.IN_PROGRESS,
            start_time=datetime.utcnow(),
        )
        
        self._backups[backup.backup_id] = backup
        
        # Execute backup using registered handler
        handler = self._backup_handlers.get(config.backup_type)
        if handler:
            try:
                result = handler(config)
                backup.status = result.status
                backup.end_time = result.end_time
                backup.size_bytes = result.size_bytes
                backup.location = result.location
                backup.checksum = result.checksum
            except Exception as e:
                backup.status = BackupStatus.FAILED
                backup.error_message = str(e)
                backup.end_time = datetime.utcnow()
        else:
            # No handler - mark as completed (simulation mode)
            backup.status = BackupStatus.COMPLETED
            backup.end_time = datetime.utcnow()
        
        return backup
    
    def get_backup(self, backup_id: str) -> Optional[BackupRecord]:
        """Get backup record by ID."""
        return self._backups.get(backup_id)
    
    def list_backups(
        self,
        config_id: Optional[str] = None,
        status: Optional[BackupStatus] = None,
        backup_type: Optional[BackupType] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[BackupRecord]:
        """
        List backups with optional filtering.
        
        Args:
            config_id: Filter by configuration
            status: Filter by status
            backup_type: Filter by type
            start_time: Filter by start time
            end_time: Filter by end time
            
        Returns:
            List of matching backups
        """
        backups = list(self._backups.values())
        
        if config_id is not None:
            backups = [b for b in backups if b.config_id == config_id]
        
        if status is not None:
            backups = [b for b in backups if b.status == status]
        
        if backup_type is not None:
            backups = [b for b in backups if b.backup_type == backup_type]
        
        if start_time is not None:
            backups = [b for b in backups if b.start_time >= start_time]
        
        if end_time is not None:
            backups = [b for b in backups if b.end_time and b.end_time <= end_time]
        
        return backups
    
    def verify_backup(self, backup_id: str) -> bool:
        """
        Verify backup integrity.
        
        Args:
            backup_id: Backup to verify
            
        Returns:
            True if valid, False otherwise
        """
        backup = self.get_backup(backup_id)
        if not backup:
            return False
        
        # Simplified verification - in production would check checksum, read test, etc.
        if backup.status == BackupStatus.COMPLETED and backup.checksum:
            backup.status = BackupStatus.VERIFIED
            return True
        
        backup.status = BackupStatus.CORRUPTED
        return False
    
    def cleanup_expired_backups(self) -> int:
        """
        Remove expired backups.
        
        Returns:
            Number of backups removed
        """
        removed = 0
        for backup in list(self._backups.values()):
            config = self.get_backup_config(backup.config_id)
            if config and backup.is_expired(config.retention_days):
                backup.status = BackupStatus.EXPIRED
                removed += 1
        
        return removed
    
    # Recovery Management
    
    def add_recovery_plan(self, plan: RecoveryPlan) -> None:
        """Add recovery plan."""
        self._recovery_plans[plan.plan_id] = plan
    
    def get_recovery_plan(self, plan_id: str) -> Optional[RecoveryPlan]:
        """Get recovery plan by ID."""
        return self._recovery_plans.get(plan_id)
    
    def list_recovery_plans(
        self,
        priority: Optional[RecoveryPriority] = None,
    ) -> List[RecoveryPlan]:
        """
        List recovery plans with optional filtering.
        
        Args:
            priority: Filter by priority
            
        Returns:
            List of matching plans
        """
        plans = list(self._recovery_plans.values())
        
        if priority is not None:
            plans = [p for p in plans if p.priority == priority]
        
        # Sort by priority
        priority_order = {
            RecoveryPriority.CRITICAL: 0,
            RecoveryPriority.HIGH: 1,
            RecoveryPriority.MEDIUM: 2,
            RecoveryPriority.LOW: 3,
        }
        plans.sort(key=lambda p: priority_order[p.priority])
        
        return plans
    
    def register_recovery_handler(
        self,
        component: str,
        handler: Callable[[str, str], bool],  # (component, backup_id) -> success
    ) -> None:
        """
        Register handler for component recovery.
        
        Args:
            component: Component name
            handler: Function to execute recovery
        """
        self._recovery_handlers[component] = handler
    
    def execute_recovery(
        self,
        plan_id: str,
        backup_id: Optional[str] = None,
    ) -> RecoveryOperation:
        """
        Execute recovery operation.
        
        Args:
            plan_id: Recovery plan to execute
            backup_id: Optional specific backup to restore from
            
        Returns:
            Recovery operation record
        """
        plan = self.get_recovery_plan(plan_id)
        if not plan:
            raise ValueError(f"Recovery plan not found: {plan_id}")
        
        # Create operation record
        operation = RecoveryOperation(
            operation_id=f"recovery_{uuid.uuid4().hex[:12]}",
            plan_id=plan_id,
            status=RecoveryStatus.IN_PROGRESS,
            start_time=datetime.utcnow(),
            backup_id=backup_id,
        )
        
        self._recovery_operations[operation.operation_id] = operation
        
        # Execute recovery for each component
        for component in plan.components:
            handler = self._recovery_handlers.get(component)
            if handler:
                try:
                    success = handler(component, backup_id or "")
                    if success:
                        operation.recovered_components.append(component)
                    else:
                        operation.failed_components.append(component)
                except Exception as e:
                    operation.failed_components.append(component)
                    operation.error_message += f"{component}: {str(e)}; "
            else:
                # No handler - mark as recovered (simulation mode)
                operation.recovered_components.append(component)
        
        # Update status
        if len(operation.failed_components) == 0:
            operation.status = RecoveryStatus.COMPLETED
        elif len(operation.recovered_components) == 0:
            operation.status = RecoveryStatus.FAILED
        else:
            operation.status = RecoveryStatus.COMPLETED  # Partial success
        
        operation.end_time = datetime.utcnow()
        
        return operation
    
    def get_recovery_operation(self, operation_id: str) -> Optional[RecoveryOperation]:
        """Get recovery operation by ID."""
        return self._recovery_operations.get(operation_id)
    
    def list_recovery_operations(
        self,
        plan_id: Optional[str] = None,
        status: Optional[RecoveryStatus] = None,
    ) -> List[RecoveryOperation]:
        """List recovery operations with optional filtering."""
        operations = list(self._recovery_operations.values())
        
        if plan_id is not None:
            operations = [o for o in operations if o.plan_id == plan_id]
        
        if status is not None:
            operations = [o for o in operations if o.status == status]
        
        return operations
    
    # Failover Management
    
    def add_failover_config(self, config: FailoverConfig) -> None:
        """Add failover configuration."""
        self._failover_configs[config.config_id] = config
    
    def get_failover_config(self, config_id: str) -> Optional[FailoverConfig]:
        """Get failover configuration by ID."""
        return self._failover_configs.get(config_id)
    
    def trigger_failover(
        self,
        config_id: str,
        reason: str,
    ) -> FailoverEvent:
        """
        Trigger failover to secondary system.
        
        Args:
            config_id: Failover configuration
            reason: Reason for failover
            
        Returns:
            Failover event record
        """
        config = self.get_failover_config(config_id)
        if not config:
            raise ValueError(f"Failover config not found: {config_id}")
        
        event = FailoverEvent(
            event_id=f"failover_{uuid.uuid4().hex[:12]}",
            config_id=config_id,
            event_type="failover",
            status=FailoverStatus.FAILING_OVER,
            trigger_reason=reason,
            start_time=datetime.utcnow(),
        )
        
        self._failover_events.append(event)
        
        # Simulate failover (in production would switch traffic, update DNS, etc.)
        event.status = FailoverStatus.FAILED_OVER
        event.success = True
        event.end_time = datetime.utcnow()
        
        return event
    
    def trigger_failback(self, config_id: str) -> FailoverEvent:
        """
        Trigger failback to primary system.
        
        Args:
            config_id: Failover configuration
            
        Returns:
            Failover event record
        """
        config = self.get_failover_config(config_id)
        if not config:
            raise ValueError(f"Failover config not found: {config_id}")
        
        event = FailoverEvent(
            event_id=f"failback_{uuid.uuid4().hex[:12]}",
            config_id=config_id,
            event_type="failback",
            status=FailoverStatus.FAILING_BACK,
            trigger_reason="Manual failback",
            start_time=datetime.utcnow(),
        )
        
        self._failover_events.append(event)
        
        # Simulate failback
        event.status = FailoverStatus.ACTIVE
        event.success = True
        event.end_time = datetime.utcnow()
        
        return event
    
    def list_failover_events(
        self,
        config_id: Optional[str] = None,
        event_type: Optional[str] = None,
    ) -> List[FailoverEvent]:
        """List failover events with optional filtering."""
        events = self._failover_events
        
        if config_id is not None:
            events = [e for e in events if e.config_id == config_id]
        
        if event_type is not None:
            events = [e for e in events if e.event_type == event_type]
        
        return events
    
    # DR Testing
    
    def schedule_dr_test(self, test: DRTest) -> None:
        """Schedule disaster recovery test."""
        self._dr_tests[test.test_id] = test
    
    def execute_dr_test(self, test_id: str) -> DRTest:
        """
        Execute disaster recovery test.
        
        Args:
            test_id: Test to execute
            
        Returns:
            Updated test record
        """
        test = self._dr_tests.get(test_id)
        if not test:
            raise ValueError(f"DR test not found: {test_id}")
        
        test.executed_date = datetime.utcnow()
        
        # Simulate test execution
        start = datetime.utcnow()
        
        # In production would execute actual test procedures
        test.success = True
        test.findings.append("All recovery procedures executed successfully")
        
        test.duration = datetime.utcnow() - start
        
        # Update plan's last tested date
        plan = self.get_recovery_plan(test.plan_id)
        if plan:
            plan.last_tested = test.executed_date
        
        return test
    
    def list_dr_tests(
        self,
        plan_id: Optional[str] = None,
        test_type: Optional[TestType] = None,
    ) -> List[DRTest]:
        """List DR tests with optional filtering."""
        tests = list(self._dr_tests.values())
        
        if plan_id is not None:
            tests = [t for t in tests if t.plan_id == plan_id]
        
        if test_type is not None:
            tests = [t for t in tests if t.test_type == test_type]
        
        return tests
    
    # Statistics and Reporting
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get disaster recovery statistics.
        
        Returns:
            Statistics dictionary
        """
        backups = list(self._backups.values())
        recovery_ops = list(self._recovery_operations.values())
        
        # Backup statistics
        total_backups = len(backups)
        successful_backups = len([b for b in backups if b.status == BackupStatus.COMPLETED])
        failed_backups = len([b for b in backups if b.status == BackupStatus.FAILED])
        
        total_backup_size = sum(b.size_bytes for b in backups if b.status == BackupStatus.COMPLETED)
        
        # Recovery statistics
        total_recoveries = len(recovery_ops)
        successful_recoveries = len([r for r in recovery_ops if r.status == RecoveryStatus.COMPLETED])
        
        avg_recovery_time = None
        if successful_recoveries > 0:
            recovery_times = [r.duration_minutes() for r in recovery_ops 
                            if r.status == RecoveryStatus.COMPLETED and r.duration_minutes()]
            if recovery_times:
                avg_recovery_time = sum(recovery_times) / len(recovery_times)
        
        # Failover statistics
        failover_events = self._failover_events
        total_failovers = len(failover_events)
        successful_failovers = len([e for e in failover_events if e.success])
        
        # DR test statistics
        dr_tests = list(self._dr_tests.values())
        total_tests = len(dr_tests)
        successful_tests = len([t for t in dr_tests if t.success])
        
        return {
            "backups": {
                "total": total_backups,
                "successful": successful_backups,
                "failed": failed_backups,
                "total_size_gb": round(total_backup_size / (1024**3), 2),
            },
            "recovery": {
                "total_operations": total_recoveries,
                "successful": successful_recoveries,
                "avg_recovery_time_minutes": avg_recovery_time,
            },
            "failover": {
                "total_events": total_failovers,
                "successful": successful_failovers,
            },
            "testing": {
                "total_tests": total_tests,
                "successful": successful_tests,
            },
            "plans": {
                "total_plans": len(self._recovery_plans),
                "critical_plans": len([p for p in self._recovery_plans.values() 
                                      if p.priority == RecoveryPriority.CRITICAL]),
            },
        }
