"""
MaySkull Storage - Database Migration Runner
Handles schema migrations with version tracking and rollback support.
"""

import os
import re
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class Migration:
    """Represents a single database migration"""
    
    def __init__(self, version: int, name: str, filepath: Path):
        self.version = version
        self.name = name
        self.filepath = filepath
        self.checksum = self._calculate_checksum()
        self.applied_at: Optional[datetime] = None
        self.applied_by: Optional[str] = None

    def _calculate_checksum(self) -> str:
        """Calculate SHA256 checksum of migration file"""
        with open(self.filepath, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()

    def read_sql(self) -> str:
        """Read migration SQL"""
        return self.filepath.read_text(encoding='utf-8')

    def __repr__(self) -> str:
        return f"Migration(v{self.version}: {self.name})"


class MigrationRunner:
    """
    Database migration runner with version tracking.
    
    Features:
    - Sequential version tracking
    - Checksum validation
    - Rollback support
    - Multiple database backends
    - Dry-run mode
    """
    
    def __init__(
        self,
        db_connection,
        migrations_dir: str = "mayskull/storage/migrations/versions",
        schema_table: str = "schema_migrations"
    ):
        self.db = db_connection
        self.migrations_dir = Path(migrations_dir)
        self.schema_table = schema_table
        self._ensure_migrations_table()

    def _ensure_migrations_table(self):
        """Create migrations tracking table if not exists"""
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {self.schema_table} (
            version INTEGER PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            checksum VARCHAR(64) NOT NULL,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            applied_by VARCHAR(255),
            execution_time_ms INTEGER
        )
        """
        
        try:
            self.db.execute(create_table_sql)
            self.db.commit()
            logger.info(f"Migrations table '{self.schema_table}' ready")
        except Exception as e:
            logger.error(f"Failed to create migrations table: {e}")
            raise

    def discover_migrations(self) -> List[Migration]:
        """Discover all migration files"""
        if not self.migrations_dir.exists():
            logger.warning(f"Migrations directory not found: {self.migrations_dir}")
            return []
        
        migrations = []
        
        # Pattern: NNN_migration_name.sql
        pattern = re.compile(r'^(\d{3})_(.+)\.(sql|py)$')
        
        for filepath in sorted(self.migrations_dir.glob('*')):
            if filepath.is_file():
                match = pattern.match(filepath.name)
                if match:
                    version = int(match.group(1))
                    name = match.group(2)
                    migrations.append(Migration(version, name, filepath))
        
        logger.info(f"Discovered {len(migrations)} migrations")
        return sorted(migrations, key=lambda m: m.version)

    def get_applied_migrations(self) -> List[Dict[str, Any]]:
        """Get list of applied migrations"""
        query = f"SELECT version, name, checksum, applied_at FROM {self.schema_table} ORDER BY version"
        
        try:
            cursor = self.db.execute(query)
            results = cursor.fetchall()
            
            applied = []
            for row in results:
                applied.append({
                    'version': row[0],
                    'name': row[1],
                    'checksum': row[2],
                    'applied_at': row[3]
                })
            
            return applied
        except Exception as e:
            logger.error(f"Failed to get applied migrations: {e}")
            return []

    def get_current_version(self) -> int:
        """Get current database schema version"""
        query = f"SELECT MAX(version) FROM {self.schema_table}"
        
        try:
            cursor = self.db.execute(query)
            result = cursor.fetchone()
            return result[0] if result[0] is not None else 0
        except Exception as e:
            logger.error(f"Failed to get current version: {e}")
            return 0

    def get_pending_migrations(self) -> List[Migration]:
        """Get migrations that haven't been applied yet"""
        current_version = self.get_current_version()
        all_migrations = self.discover_migrations()
        
        pending = [m for m in all_migrations if m.version > current_version]
        logger.info(f"Found {len(pending)} pending migrations")
        
        return pending

    def validate_checksums(self) -> bool:
        """Validate that applied migrations haven't been modified"""
        applied = self.get_applied_migrations()
        all_migrations = {m.version: m for m in self.discover_migrations()}
        
        valid = True
        for app in applied:
            version = app['version']
            if version in all_migrations:
                migration = all_migrations[version]
                if migration.checksum != app['checksum']:
                    logger.error(f"Checksum mismatch for migration v{version}: {migration.name}")
                    valid = False
        
        return valid

    def apply_migration(
        self,
        migration: Migration,
        dry_run: bool = False
    ) -> bool:
        """Apply a single migration"""
        logger.info(f"Applying migration: {migration}")
        
        if dry_run:
            logger.info(f"[DRY RUN] Would apply: {migration}")
            sql = migration.read_sql()
            logger.info(f"SQL:\n{sql}")
            return True
        
        try:
            start_time = datetime.utcnow()
            
            # Read and execute migration SQL
            sql = migration.read_sql()
            
            # Split by semicolons and execute each statement
            statements = [s.strip() for s in sql.split(';') if s.strip()]
            
            for statement in statements:
                self.db.execute(statement)
            
            # Record migration
            execution_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            record_sql = f"""
            INSERT INTO {self.schema_table} (version, name, checksum, applied_by, execution_time_ms)
            VALUES (?, ?, ?, ?, ?)
            """
            
            self.db.execute(
                record_sql,
                (migration.version, migration.name, migration.checksum, os.getenv('USER', 'system'), execution_time)
            )
            
            self.db.commit()
            logger.info(f"Migration v{migration.version} applied successfully ({execution_time}ms)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to apply migration v{migration.version}: {e}")
            self.db.rollback()
            return False

    def migrate(
        self,
        target_version: Optional[int] = None,
        dry_run: bool = False
    ) -> bool:
        """
        Run pending migrations up to target version.
        
        Args:
            target_version: Version to migrate to (None = latest)
            dry_run: If True, don't actually apply migrations
        
        Returns:
            True if all migrations succeeded
        """
        # Validate existing migrations
        if not self.validate_checksums():
            logger.error("Checksum validation failed. Aborting migration.")
            return False
        
        current = self.get_current_version()
        logger.info(f"Current schema version: {current}")
        
        pending = self.get_pending_migrations()
        
        if not pending:
            logger.info("No pending migrations")
            return True
        
        # Filter by target version
        if target_version:
            pending = [m for m in pending if m.version <= target_version]
        
        if not pending:
            logger.info(f"Already at target version {target_version}")
            return True
        
        logger.info(f"Will apply {len(pending)} migrations")
        
        # Apply migrations
        success = True
        for migration in pending:
            if not self.apply_migration(migration, dry_run):
                success = False
                break
        
        if success:
            final_version = self.get_current_version()
            logger.info(f"Migration complete. Schema version: {final_version}")
        else:
            logger.error("Migration failed")
        
        return success

    def rollback(self, steps: int = 1, dry_run: bool = False) -> bool:
        """
        Rollback the last N migrations.
        
        Note: This requires migrations to have corresponding DOWN scripts.
        """
        applied = self.get_applied_migrations()
        
        if not applied:
            logger.info("No migrations to rollback")
            return True
        
        to_rollback = applied[-steps:] if steps < len(applied) else applied
        
        logger.info(f"Rolling back {len(to_rollback)} migrations")
        
        success = True
        for migration_data in reversed(to_rollback):
            version = migration_data['version']
            name = migration_data['name']
            
            # Look for rollback script
            rollback_file = self.migrations_dir / f"{version:03d}_{name}_down.sql"
            
            if not rollback_file.exists():
                logger.error(f"Rollback script not found: {rollback_file}")
                success = False
                break
            
            logger.info(f"Rolling back v{version}: {name}")
            
            if dry_run:
                logger.info(f"[DRY RUN] Would rollback: v{version}")
                continue
            
            try:
                # Execute rollback SQL
                sql = rollback_file.read_text(encoding='utf-8')
                statements = [s.strip() for s in sql.split(';') if s.strip()]
                
                for statement in statements:
                    self.db.execute(statement)
                
                # Remove from migrations table
                delete_sql = f"DELETE FROM {self.schema_table} WHERE version = ?"
                self.db.execute(delete_sql, (version,))
                
                self.db.commit()
                logger.info(f"Rolled back v{version} successfully")
                
            except Exception as e:
                logger.error(f"Failed to rollback v{version}: {e}")
                self.db.rollback()
                success = False
                break
        
        return success

    def status(self) -> Dict[str, Any]:
        """Get migration status report"""
        current = self.get_current_version()
        applied = self.get_applied_migrations()
        pending = self.get_pending_migrations()
        
        return {
            'current_version': current,
            'applied_count': len(applied),
            'pending_count': len(pending),
            'applied_migrations': applied,
            'pending_migrations': [
                {'version': m.version, 'name': m.name}
                for m in pending
            ],
            'checksums_valid': self.validate_checksums()
        }

    def generate_migration(self, name: str, sql: str) -> Path:
        """Generate a new migration file"""
        current = self.get_current_version()
        next_version = current + 1
        
        filename = f"{next_version:03d}_{name}.sql"
        filepath = self.migrations_dir / filename
        
        # Ensure directory exists
        self.migrations_dir.mkdir(parents=True, exist_ok=True)
        
        # Write migration
        filepath.write_text(sql, encoding='utf-8')
        
        logger.info(f"Generated migration: {filepath}")
        return filepath


def create_migration_runner(database_url: Optional[str] = None):
    """Factory function to create migration runner for different databases"""
    
    if not database_url:
        database_url = os.getenv('DATABASE_URL', 'sqlite:///mayskull.db')
    
    if database_url.startswith('sqlite'):
        import sqlite3
        db_path = database_url.replace('sqlite:///', '')
        conn = sqlite3.connect(db_path)
        return MigrationRunner(conn)
    
    elif database_url.startswith('postgresql'):
        try:
            import psycopg2
            conn = psycopg2.connect(database_url)
            return MigrationRunner(conn)
        except ImportError:
            logger.error("psycopg2 not installed. Install with: pip install psycopg2-binary")
            raise
    
    else:
        raise ValueError(f"Unsupported database: {database_url}")
