"""
MaySkull Deployment - Rollback Manager
Handles deployment snapshots, version tracking, and rollback operations.
"""

import os
import json
import shutil
import tarfile
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import hashlib
import logging

logger = logging.getLogger(__name__)


class DeploymentSnapshot:
    """Represents a deployment snapshot"""
    
    def __init__(
        self,
        version: str,
        timestamp: datetime,
        snapshot_path: Path,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.version = version
        self.timestamp = timestamp
        self.snapshot_path = snapshot_path
        self.metadata = metadata or {}
        self.checksum = self._calculate_checksum()

    def _calculate_checksum(self) -> str:
        """Calculate checksum of snapshot"""
        if self.snapshot_path.exists():
            with open(self.snapshot_path, 'rb') as f:
                return hashlib.sha256(f.read()).hexdigest()
        return ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'version': self.version,
            'timestamp': self.timestamp.isoformat(),
            'snapshot_path': str(self.snapshot_path),
            'checksum': self.checksum,
            'metadata': self.metadata
        }


class RollbackManager:
    """
    Deployment rollback manager.
    
    Features:
    - Create deployment snapshots
    - List available rollback points
    - Rollback to previous version
    - Verify rollback integrity
    - Audit trail for rollbacks
    """
    
    def __init__(
        self,
        snapshots_dir: str = ".mayskull/snapshots",
        max_snapshots: int = 10
    ):
        self.snapshots_dir = Path(snapshots_dir)
        self.max_snapshots = max_snapshots
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        
        # Manifest file
        self.manifest_file = self.snapshots_dir / "manifest.json"
        self._load_manifest()

    def _load_manifest(self):
        """Load snapshots manifest"""
        if self.manifest_file.exists():
            with open(self.manifest_file, 'r') as f:
                self.manifest = json.load(f)
        else:
            self.manifest = {'snapshots': [], 'current_version': None}

    def _save_manifest(self):
        """Save snapshots manifest"""
        with open(self.manifest_file, 'w') as f:
            json.dump(self.manifest, f, indent=2)

    def create_snapshot(
        self,
        version: str,
        description: Optional[str] = None,
        include_data: bool = False
    ) -> DeploymentSnapshot:
        """
        Create a deployment snapshot.
        
        Args:
            version: Version identifier
            description: Human-readable description
            include_data: Whether to include data directories
        
        Returns:
            DeploymentSnapshot object
        """
        logger.info(f"Creating snapshot for version {version}")
        
        timestamp = datetime.utcnow()
        snapshot_name = f"snapshot_{version}_{timestamp.strftime('%Y%m%d_%H%M%S')}.tar.gz"
        snapshot_path = self.snapshots_dir / snapshot_name
        
        # Collect files to snapshot
        files_to_backup = self._collect_snapshot_files(include_data)
        
        # Create tar archive
        with tarfile.open(snapshot_path, 'w:gz') as tar:
            for file_path in files_to_backup:
                if file_path.exists():
                    tar.add(file_path, arcname=file_path.name)
                    logger.debug(f"Added to snapshot: {file_path}")
        
        # Create snapshot metadata
        metadata = {
            'description': description,
            'include_data': include_data,
            'file_count': len(files_to_backup),
            'database_version': self._get_database_version(),
            'config_snapshot': self._snapshot_config()
        }
        
        snapshot = DeploymentSnapshot(version, timestamp, snapshot_path, metadata)
        
        # Update manifest
        self.manifest['snapshots'].append(snapshot.to_dict())
        self.manifest['current_version'] = version
        
        # Cleanup old snapshots
        self._cleanup_old_snapshots()
        
        self._save_manifest()
        
        logger.info(f"Snapshot created: {snapshot_path} ({snapshot.checksum[:8]})")
        return snapshot

    def _collect_snapshot_files(self, include_data: bool = False) -> List[Path]:
        """Collect files to include in snapshot"""
        files = []
        
        # Core application files
        core_patterns = [
            'mayskull/**/*.py',
            'config/**/*.yaml',
            'config/**/*.yml',
            'pyproject.toml',
            '.env'
        ]
        
        for pattern in core_patterns:
            files.extend(Path('.').glob(pattern))
        
        # Data files (optional)
        if include_data:
            data_patterns = [
                'data/**/*',
                '*.db',
                '*.sqlite'
            ]
            for pattern in data_patterns:
                files.extend(Path('.').glob(pattern))
        
        return files

    def _get_database_version(self) -> int:
        """Get current database schema version"""
        try:
            from mayskull.storage.migrations.migration_runner import create_migration_runner
            runner = create_migration_runner()
            return runner.get_current_version()
        except Exception as e:
            logger.warning(f"Could not get database version: {e}")
            return 0

    def _snapshot_config(self) -> Dict[str, Any]:
        """Snapshot current configuration"""
        config_snapshot = {}
        
        try:
            from mayskull.common.config import config
            config_snapshot['environment'] = config.core.environment
            config_snapshot['log_level'] = config.core.log_level
        except Exception as e:
            logger.warning(f"Could not snapshot config: {e}")
        
        return config_snapshot

    def list_snapshots(self) -> List[Dict[str, Any]]:
        """List all available snapshots"""
        return sorted(
            self.manifest.get('snapshots', []),
            key=lambda s: s['timestamp'],
            reverse=True
        )

    def get_snapshot(self, version: str) -> Optional[Dict[str, Any]]:
        """Get snapshot by version"""
        for snapshot in self.manifest.get('snapshots', []):
            if snapshot['version'] == version:
                return snapshot
        return None

    def rollback_to_version(
        self,
        target_version: str,
        dry_run: bool = False
    ) -> bool:
        """
        Rollback to a specific version.
        
        Args:
            target_version: Version to rollback to
            dry_run: If True, simulate rollback without applying
        
        Returns:
            True if rollback succeeded
        """
        logger.info(f"Initiating rollback to version {target_version}")
        
        # Get snapshot
        snapshot_data = self.get_snapshot(target_version)
        if not snapshot_data:
            logger.error(f"Snapshot not found for version {target_version}")
            return False
        
        snapshot_path = Path(snapshot_data['snapshot_path'])
        if not snapshot_path.exists():
            logger.error(f"Snapshot file not found: {snapshot_path}")
            return False
        
        if dry_run:
            logger.info(f"[DRY RUN] Would rollback to version {target_version}")
            logger.info(f"[DRY RUN] Snapshot: {snapshot_path}")
            logger.info(f"[DRY RUN] Metadata: {snapshot_data['metadata']}")
            return True
        
        try:
            # 1. Create backup of current state
            logger.info("Creating backup of current state...")
            current_version = self.manifest.get('current_version', 'unknown')
            self.create_snapshot(f"{current_version}_pre_rollback", "Pre-rollback backup")
            
            # 2. Stop services (if running)
            logger.info("Stopping services...")
            self._stop_services()
            
            # 3. Extract snapshot
            logger.info(f"Extracting snapshot {target_version}...")
            with tarfile.open(snapshot_path, 'r:gz') as tar:
                tar.extractall(path='.')
            
            # 4. Rollback database
            logger.info("Rolling back database...")
            self._rollback_database(snapshot_data['metadata'].get('database_version', 0))
            
            # 5. Restore configuration
            logger.info("Restoring configuration...")
            self._restore_config(snapshot_data['metadata'].get('config_snapshot', {}))
            
            # 6. Restart services
            logger.info("Restarting services...")
            self._start_services()
            
            # 7. Verify rollback
            if self.verify_rollback(target_version):
                logger.info(f"Rollback to version {target_version} completed successfully")
                
                # Update manifest
                self.manifest['current_version'] = target_version
                self._save_manifest()
                
                # Audit log
                self._log_rollback(target_version, success=True)
                
                return True
            else:
                logger.error("Rollback verification failed")
                return False
                
        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            self._log_rollback(target_version, success=False, error=str(e))
            return False

    def _stop_services(self):
        """Stop running services"""
        # Placeholder - implement service stop logic
        logger.debug("Services stopped")

    def _start_services(self):
        """Start services"""
        # Placeholder - implement service start logic
        logger.debug("Services started")

    def _rollback_database(self, target_version: int):
        """Rollback database to target version"""
        try:
            from mayskull.storage.migrations.migration_runner import create_migration_runner
            runner = create_migration_runner()
            
            current_version = runner.get_current_version()
            steps = current_version - target_version
            
            if steps > 0:
                logger.info(f"Rolling back database {steps} steps")
                runner.rollback(steps=steps)
            else:
                logger.info("Database already at target version")
                
        except Exception as e:
            logger.error(f"Database rollback failed: {e}")
            raise

    def _restore_config(self, config_snapshot: Dict[str, Any]):
        """Restore configuration from snapshot"""
        # Placeholder - implement config restoration
        logger.debug(f"Configuration restored: {config_snapshot}")

    def verify_rollback(self, expected_version: str) -> bool:
        """Verify rollback succeeded"""
        try:
            # Check version
            from mayskull import __version__
            if __version__ != expected_version:
                logger.error(f"Version mismatch: expected {expected_version}, got {__version__}")
                return False
            
            # Check database
            db_version = self._get_database_version()
            logger.info(f"Database version after rollback: {db_version}")
            
            # Check services
            # Placeholder - implement service health check
            
            logger.info("Rollback verification passed")
            return True
            
        except Exception as e:
            logger.error(f"Rollback verification failed: {e}")
            return False

    def _cleanup_old_snapshots(self):
        """Remove snapshots beyond max_snapshots limit"""
        snapshots = self.manifest.get('snapshots', [])
        
        if len(snapshots) > self.max_snapshots:
            # Sort by timestamp (oldest first)
            sorted_snapshots = sorted(snapshots, key=lambda s: s['timestamp'])
            
            # Remove oldest
            to_remove = sorted_snapshots[:-self.max_snapshots]
            
            for snapshot_data in to_remove:
                snapshot_path = Path(snapshot_data['snapshot_path'])
                if snapshot_path.exists():
                    snapshot_path.unlink()
                    logger.info(f"Removed old snapshot: {snapshot_path}")
                
                snapshots.remove(snapshot_data)
            
            self.manifest['snapshots'] = snapshots

    def _log_rollback(self, version: str, success: bool, error: Optional[str] = None):
        """Log rollback to audit trail"""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'action': 'rollback',
            'target_version': version,
            'success': success,
            'error': error,
            'performed_by': os.getenv('USER', 'system')
        }
        
        # Append to rollback log
        log_file = self.snapshots_dir / "rollback_log.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')

    def get_rollback_history(self) -> List[Dict[str, Any]]:
        """Get rollback history"""
        log_file = self.snapshots_dir / "rollback_log.jsonl"
        
        if not log_file.exists():
            return []
        
        history = []
        with open(log_file, 'r') as f:
            for line in f:
                if line.strip():
                    history.append(json.loads(line))
        
        return sorted(history, key=lambda h: h['timestamp'], reverse=True)


# Global instance
_rollback_manager: Optional[RollbackManager] = None


def get_rollback_manager() -> RollbackManager:
    """Get or create global rollback manager"""
    global _rollback_manager
    if _rollback_manager is None:
        _rollback_manager = RollbackManager()
    return _rollback_manager
