"""
Tests for Rollback Manager
"""

import pytest
from pathlib import Path
from datetime import datetime
from mayskull.deployment.rollback import (
    RollbackManager,
    DeploymentSnapshot
)


class TestRollbackManager:
    """Test rollback functionality"""
    
    def test_create_rollback_manager(self):
        """Test creating rollback manager"""
        manager = RollbackManager(
            snapshots_dir=".mayskull/test_snapshots",
            max_snapshots=5
        )
        assert manager is not None
        assert manager.max_snapshots == 5
    
    def test_create_snapshot(self):
        """Test creating a deployment snapshot"""
        manager = RollbackManager(snapshots_dir=".mayskull/test_snapshots")
        
        snapshot = manager.create_snapshot(
            version="1.0.0",
            description="Test snapshot",
            include_data=False
        )
        
        assert snapshot is not None
        assert snapshot.version == "1.0.0"
        assert snapshot.metadata["description"] == "Test snapshot"
    
    def test_list_snapshots(self):
        """Test listing snapshots"""
        manager = RollbackManager(snapshots_dir=".mayskull/test_snapshots")
        
        # Create a snapshot
        manager.create_snapshot("1.0.1", "First snapshot")
        
        # List snapshots
        snapshots = manager.list_snapshots()
        assert isinstance(snapshots, list)
        assert len(snapshots) > 0
    
    def test_get_snapshot(self):
        """Test retrieving specific snapshot"""
        manager = RollbackManager(snapshots_dir=".mayskull/test_snapshots")
        
        # Create snapshot
        manager.create_snapshot("1.0.2", "Test retrieval")
        
        # Get snapshot
        snapshot = manager.get_snapshot("1.0.2")
        assert snapshot is not None
        assert snapshot["version"] == "1.0.2"
    
    def test_deployment_snapshot_object(self):
        """Test deployment snapshot object"""
        snapshot = DeploymentSnapshot(
            version="1.0.0",
            timestamp=datetime.utcnow(),
            snapshot_path=Path(".mayskull/test.tar.gz"),
            metadata={"test": True}
        )
        
        assert snapshot.version == "1.0.0"
        assert snapshot.metadata["test"] == True
        
        # Test to_dict
        snapshot_dict = snapshot.to_dict()
        assert snapshot_dict["version"] == "1.0.0"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
