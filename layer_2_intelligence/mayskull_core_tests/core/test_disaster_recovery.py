"""
Tests for disaster recovery system.
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal

from mayskull.core.enterprise.disaster_recovery import (
    DisasterRecoveryManager,
    BackupConfig,
    BackupRecord,
    BackupType,
    BackupStatus,
    RecoveryPlan,
    RecoveryOperation,
    RecoveryPriority,
    RecoveryStatus,
    FailoverConfig,
    FailoverEvent,
    FailoverStatus,
    DRTest,
    TestType,
)


class TestBackupManagement:
    """Test backup configuration and execution."""
    
    @pytest.fixture
    def dr_manager(self):
        """Create DR manager instance."""
        return DisasterRecoveryManager()
    
    def test_add_backup_config(self, dr_manager):
        """Test adding backup configuration."""
        config = BackupConfig(
            config_id="backup_001",
            name="Daily Full Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=30,
            destinations=["s3://backups/"],
        )
        
        dr_manager.add_backup_config(config)
        
        retrieved = dr_manager.get_backup_config(config.config_id)
        assert retrieved is not None
        assert retrieved.name == "Daily Full Backup"
    
    def test_list_backup_configs(self, dr_manager):
        """Test listing backup configurations."""
        config1 = BackupConfig(
            config_id="backup_001",
            name="Full Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=30,
        )
        config2 = BackupConfig(
            config_id="backup_002",
            name="Incremental Backup",
            backup_type=BackupType.INCREMENTAL,
            schedule_cron="0 */6 * * *",
            retention_days=7,
        )
        
        dr_manager.add_backup_config(config1)
        dr_manager.add_backup_config(config2)
        
        configs = dr_manager.list_backup_configs()
        assert len(configs) == 2
    
    def test_execute_backup(self, dr_manager):
        """Test executing a backup."""
        config = BackupConfig(
            config_id="backup_001",
            name="Test Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=30,
        )
        
        dr_manager.add_backup_config(config)
        backup = dr_manager.execute_backup(config.config_id)
        
        assert backup.backup_id is not None
        assert backup.config_id == config.config_id
        assert backup.backup_type == BackupType.FULL
        assert backup.status == BackupStatus.COMPLETED
    
    def test_execute_backup_with_handler(self, dr_manager):
        """Test backup with custom handler."""
        executed = []
        
        def backup_handler(config: BackupConfig) -> BackupRecord:
            executed.append(config.config_id)
            return BackupRecord(
                backup_id="test_backup",
                config_id=config.config_id,
                backup_type=config.backup_type,
                status=BackupStatus.COMPLETED,
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow(),
                size_bytes=1024 * 1024 * 100,  # 100 MB
                location="s3://backups/test",
                checksum="abc123",
            )
        
        dr_manager.register_backup_handler(BackupType.FULL, backup_handler)
        
        config = BackupConfig(
            config_id="backup_001",
            name="Test Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=30,
        )
        
        dr_manager.add_backup_config(config)
        backup = dr_manager.execute_backup(config.config_id)
        
        assert len(executed) == 1
        assert backup.size_bytes == 1024 * 1024 * 100
    
    def test_list_backups_filtered(self, dr_manager):
        """Test listing backups with filters."""
        config = BackupConfig(
            config_id="backup_001",
            name="Test Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=30,
        )
        
        dr_manager.add_backup_config(config)
        
        # Execute multiple backups
        backup1 = dr_manager.execute_backup(config.config_id)
        backup2 = dr_manager.execute_backup(config.config_id)
        
        # List all
        all_backups = dr_manager.list_backups()
        assert len(all_backups) == 2
        
        # Filter by config
        config_backups = dr_manager.list_backups(config_id=config.config_id)
        assert len(config_backups) == 2
        
        # Filter by status
        completed = dr_manager.list_backups(status=BackupStatus.COMPLETED)
        assert len(completed) == 2
    
    def test_verify_backup(self, dr_manager):
        """Test backup verification."""
        config = BackupConfig(
            config_id="backup_001",
            name="Test Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=30,
        )
        
        dr_manager.add_backup_config(config)
        backup = dr_manager.execute_backup(config.config_id)
        
        # Add checksum to simulate completed backup
        backup.checksum = "abc123"
        
        result = dr_manager.verify_backup(backup.backup_id)
        assert result is True
        assert backup.status == BackupStatus.VERIFIED
    
    def test_backup_expiration(self, dr_manager):
        """Test backup expiration check."""
        config = BackupConfig(
            config_id="backup_001",
            name="Test Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=7,
        )
        
        dr_manager.add_backup_config(config)
        backup = dr_manager.execute_backup(config.config_id)
        
        # Simulate old backup
        backup.end_time = datetime.utcnow() - timedelta(days=10)
        
        assert backup.is_expired(7) is True
        assert backup.is_expired(30) is False
    
    def test_cleanup_expired_backups(self, dr_manager):
        """Test cleaning up expired backups."""
        config = BackupConfig(
            config_id="backup_001",
            name="Test Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=7,
        )
        
        dr_manager.add_backup_config(config)
        
        # Create old and new backups
        old_backup = dr_manager.execute_backup(config.config_id)
        old_backup.end_time = datetime.utcnow() - timedelta(days=10)
        
        new_backup = dr_manager.execute_backup(config.config_id)
        
        removed = dr_manager.cleanup_expired_backups()
        assert removed == 1
        assert old_backup.status == BackupStatus.EXPIRED


class TestRecoveryManagement:
    """Test recovery plan management."""
    
    @pytest.fixture
    def dr_manager(self):
        """Create DR manager with recovery plan."""
        manager = DisasterRecoveryManager()
        
        plan = RecoveryPlan(
            plan_id="plan_001",
            name="Database Recovery",
            description="Recover primary database",
            priority=RecoveryPriority.CRITICAL,
            rpo_minutes=15,
            rto_minutes=60,
            components=["database", "cache"],
            procedures=["Restore from backup", "Verify integrity", "Start service"],
        )
        
        manager.add_recovery_plan(plan)
        return manager
    
    def test_add_recovery_plan(self, dr_manager):
        """Test adding recovery plan."""
        plan = dr_manager.get_recovery_plan("plan_001")
        assert plan is not None
        assert plan.name == "Database Recovery"
        assert plan.priority == RecoveryPriority.CRITICAL
    
    def test_list_recovery_plans(self, dr_manager):
        """Test listing recovery plans."""
        # Add another plan
        plan2 = RecoveryPlan(
            plan_id="plan_002",
            name="Web Server Recovery",
            description="Recover web servers",
            priority=RecoveryPriority.HIGH,
            rpo_minutes=30,
            rto_minutes=120,
            components=["web_server"],
        )
        
        dr_manager.add_recovery_plan(plan2)
        
        plans = dr_manager.list_recovery_plans()
        assert len(plans) == 2
        
        # Check priority ordering (CRITICAL should be first)
        assert plans[0].priority == RecoveryPriority.CRITICAL
    
    def test_list_plans_filtered_by_priority(self, dr_manager):
        """Test filtering plans by priority."""
        critical_plans = dr_manager.list_recovery_plans(priority=RecoveryPriority.CRITICAL)
        assert len(critical_plans) == 1
    
    def test_rpo_rto_validation(self):
        """Test RPO/RTO validation."""
        plan = RecoveryPlan(
            plan_id="plan_001",
            name="Test Plan",
            description="Test",
            priority=RecoveryPriority.CRITICAL,
            rpo_minutes=15,
            rto_minutes=60,
            components=[],
        )
        
        # Test RPO
        assert plan.meets_rpo(10) is True  # Data is 10 min old - meets 15 min RPO
        assert plan.meets_rpo(20) is False  # Data is 20 min old - exceeds RPO
        
        # Test RTO
        assert plan.meets_rto(45) is True  # Recovered in 45 min - meets 60 min RTO
        assert plan.meets_rto(90) is False  # Took 90 min - exceeds RTO
    
    def test_execute_recovery(self, dr_manager):
        """Test executing recovery operation."""
        operation = dr_manager.execute_recovery("plan_001")
        
        assert operation.operation_id is not None
        assert operation.plan_id == "plan_001"
        assert operation.status == RecoveryStatus.COMPLETED
        assert len(operation.recovered_components) == 2
        assert len(operation.failed_components) == 0
    
    def test_execute_recovery_with_handler(self, dr_manager):
        """Test recovery with custom handlers."""
        recovered = []
        
        def recovery_handler(component: str, backup_id: str) -> bool:
            recovered.append(component)
            return True
        
        dr_manager.register_recovery_handler("database", recovery_handler)
        dr_manager.register_recovery_handler("cache", recovery_handler)
        
        operation = dr_manager.execute_recovery("plan_001", backup_id="backup_123")
        
        assert len(recovered) == 2
        assert "database" in recovered
        assert "cache" in recovered
        assert operation.backup_id == "backup_123"
    
    def test_recovery_with_failures(self, dr_manager):
        """Test recovery with component failures."""
        def failing_handler(component: str, backup_id: str) -> bool:
            if component == "database":
                return True
            return False
        
        dr_manager.register_recovery_handler("database", failing_handler)
        dr_manager.register_recovery_handler("cache", failing_handler)
        
        operation = dr_manager.execute_recovery("plan_001")
        
        assert len(operation.recovered_components) == 1
        assert len(operation.failed_components) == 1
        assert "database" in operation.recovered_components
        assert "cache" in operation.failed_components
    
    def test_recovery_success_rate(self, dr_manager):
        """Test calculating recovery success rate."""
        operation = dr_manager.execute_recovery("plan_001")
        
        # All components recovered
        assert operation.success_rate() == Decimal("100")
        
        # Simulate partial failure
        operation.failed_components.append("test_component")
        success_rate = operation.success_rate()
        assert success_rate < Decimal("100")
        assert success_rate > Decimal("0")
    
    def test_list_recovery_operations(self, dr_manager):
        """Test listing recovery operations."""
        # Execute multiple recoveries
        op1 = dr_manager.execute_recovery("plan_001")
        op2 = dr_manager.execute_recovery("plan_001")
        
        operations = dr_manager.list_recovery_operations()
        assert len(operations) == 2
        
        # Filter by plan
        plan_ops = dr_manager.list_recovery_operations(plan_id="plan_001")
        assert len(plan_ops) == 2


class TestFailoverManagement:
    """Test failover functionality."""
    
    @pytest.fixture
    def dr_manager(self):
        """Create DR manager with failover config."""
        manager = DisasterRecoveryManager()
        
        config = FailoverConfig(
            config_id="failover_001",
            name="Primary to Secondary",
            primary_endpoint="https://primary.example.com",
            secondary_endpoint="https://secondary.example.com",
            health_check_interval_seconds=30,
            failure_threshold=3,
        )
        
        manager.add_failover_config(config)
        return manager
    
    def test_add_failover_config(self, dr_manager):
        """Test adding failover configuration."""
        config = dr_manager.get_failover_config("failover_001")
        assert config is not None
        assert config.primary_endpoint == "https://primary.example.com"
    
    def test_trigger_failover(self, dr_manager):
        """Test triggering failover."""
        event = dr_manager.trigger_failover(
            "failover_001",
            "Primary system health check failed",
        )
        
        assert event.event_id is not None
        assert event.event_type == "failover"
        assert event.status == FailoverStatus.FAILED_OVER
        assert event.success is True
        assert "health check" in event.trigger_reason
    
    def test_trigger_failback(self, dr_manager):
        """Test triggering failback."""
        # First failover
        dr_manager.trigger_failover("failover_001", "Test")
        
        # Then failback
        event = dr_manager.trigger_failback("failover_001")
        
        assert event.event_type == "failback"
        assert event.status == FailoverStatus.ACTIVE
        assert event.success is True
    
    def test_list_failover_events(self, dr_manager):
        """Test listing failover events."""
        # Trigger multiple events
        dr_manager.trigger_failover("failover_001", "Test 1")
        dr_manager.trigger_failback("failover_001")
        dr_manager.trigger_failover("failover_001", "Test 2")
        
        events = dr_manager.list_failover_events()
        assert len(events) == 3
        
        # Filter by event type
        failovers = dr_manager.list_failover_events(event_type="failover")
        assert len(failovers) == 2
        
        failbacks = dr_manager.list_failover_events(event_type="failback")
        assert len(failbacks) == 1


class TestDRTesting:
    """Test disaster recovery testing."""
    
    @pytest.fixture
    def dr_manager(self):
        """Create DR manager with plan and test."""
        manager = DisasterRecoveryManager()
        
        plan = RecoveryPlan(
            plan_id="plan_001",
            name="Test Plan",
            description="Test recovery plan",
            priority=RecoveryPriority.CRITICAL,
            rpo_minutes=15,
            rto_minutes=60,
            components=["database"],
        )
        
        manager.add_recovery_plan(plan)
        return manager
    
    def test_schedule_dr_test(self, dr_manager):
        """Test scheduling DR test."""
        test = DRTest(
            test_id="test_001",
            name="Q1 DR Test",
            test_type=TestType.SIMULATION,
            plan_id="plan_001",
            scheduled_date=datetime.utcnow() + timedelta(days=7),
            participants=["admin@example.com", "ops@example.com"],
        )
        
        dr_manager.schedule_dr_test(test)
        
        tests = dr_manager.list_dr_tests()
        assert len(tests) == 1
    
    def test_execute_dr_test(self, dr_manager):
        """Test executing DR test."""
        test = DRTest(
            test_id="test_001",
            name="Q1 DR Test",
            test_type=TestType.SIMULATION,
            plan_id="plan_001",
            scheduled_date=datetime.utcnow(),
        )
        
        dr_manager.schedule_dr_test(test)
        result = dr_manager.execute_dr_test("test_001")
        
        assert result.executed_date is not None
        assert result.duration is not None
        assert result.success is True
        
        # Check plan's last tested date was updated
        plan = dr_manager.get_recovery_plan("plan_001")
        assert plan.last_tested is not None
    
    def test_list_dr_tests_filtered(self, dr_manager):
        """Test filtering DR tests."""
        # Schedule multiple tests
        test1 = DRTest(
            test_id="test_001",
            name="Simulation Test",
            test_type=TestType.SIMULATION,
            plan_id="plan_001",
            scheduled_date=datetime.utcnow(),
        )
        test2 = DRTest(
            test_id="test_002",
            name="Tabletop Test",
            test_type=TestType.TABLETOP,
            plan_id="plan_001",
            scheduled_date=datetime.utcnow(),
        )
        
        dr_manager.schedule_dr_test(test1)
        dr_manager.schedule_dr_test(test2)
        
        # Filter by test type
        simulations = dr_manager.list_dr_tests(test_type=TestType.SIMULATION)
        assert len(simulations) == 1
        
        # Filter by plan
        plan_tests = dr_manager.list_dr_tests(plan_id="plan_001")
        assert len(plan_tests) == 2


class TestStatistics:
    """Test DR statistics and reporting."""
    
    def test_get_statistics(self):
        """Test getting comprehensive statistics."""
        dr_manager = DisasterRecoveryManager()
        
        # Add backup config and execute backups
        config = BackupConfig(
            config_id="backup_001",
            name="Test Backup",
            backup_type=BackupType.FULL,
            schedule_cron="0 2 * * *",
            retention_days=30,
        )
        dr_manager.add_backup_config(config)
        
        backup1 = dr_manager.execute_backup(config.config_id)
        backup1.size_bytes = 1024 * 1024 * 1024  # 1 GB
        
        backup2 = dr_manager.execute_backup(config.config_id)
        backup2.size_bytes = 2 * 1024 * 1024 * 1024  # 2 GB
        
        # Add recovery plan and execute recovery
        plan = RecoveryPlan(
            plan_id="plan_001",
            name="Test Plan",
            description="Test",
            priority=RecoveryPriority.CRITICAL,
            rpo_minutes=15,
            rto_minutes=60,
            components=["test"],
        )
        dr_manager.add_recovery_plan(plan)
        dr_manager.execute_recovery("plan_001")
        
        # Add failover config and trigger event
        failover_config = FailoverConfig(
            config_id="failover_001",
            name="Test Failover",
            primary_endpoint="https://primary.example.com",
            secondary_endpoint="https://secondary.example.com",
        )
        dr_manager.add_failover_config(failover_config)
        dr_manager.trigger_failover("failover_001", "Test")
        
        # Schedule and execute DR test
        test = DRTest(
            test_id="test_001",
            name="Test",
            test_type=TestType.SIMULATION,
            plan_id="plan_001",
            scheduled_date=datetime.utcnow(),
        )
        dr_manager.schedule_dr_test(test)
        dr_manager.execute_dr_test("test_001")
        
        # Get statistics
        stats = dr_manager.get_statistics()
        
        assert stats["backups"]["total"] == 2
        assert stats["backups"]["successful"] == 2
        assert stats["backups"]["total_size_gb"] == 3.0
        
        assert stats["recovery"]["total_operations"] == 1
        assert stats["recovery"]["successful"] == 1
        
        assert stats["failover"]["total_events"] == 1
        assert stats["failover"]["successful"] == 1
        
        assert stats["testing"]["total_tests"] == 1
        assert stats["testing"]["successful"] == 1
        
        assert stats["plans"]["total_plans"] == 1
        assert stats["plans"]["critical_plans"] == 1
