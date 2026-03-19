"""
Tests for Database Migration System
"""

import pytest
from pathlib import Path
from mayskull.storage.migrations.migration_runner import (
    MigrationRunner,
    Migration
)


class TestDatabaseMigrations:
    """Test database migration functionality"""
    
    def test_create_migration_runner(self):
        """Test creating migration runner (requires db connection)"""
        # Note: This test requires actual database connection
        # Skipping for now as it needs integration test setup
        pass
    
    def test_get_current_version(self):
        """Test getting current schema version (requires db)"""
        # Requires actual database connection
        pass
    
    def test_list_migrations(self):
        """Test listing available migrations (requires db)"""
        # Requires actual database connection
        pass
    
    def test_migration_object(self):
        """Test migration object creation"""
        migration_file = Path("mayskull/storage/migrations/versions/001_initial_schema.sql")
        if migration_file.exists():
            migration = Migration(
                version=1,
                name="initial_schema",
                filepath=migration_file
            )
            
            assert migration.version == 1
            assert migration.name == "initial_schema"
            assert migration.applied_at is None
    
    def test_validate_migration_files(self):
        """Test that migration files exist and are valid"""
        # Get absolute path relative to this test file
        test_dir = Path(__file__).parent.parent  # Go up to MaySkull_Core root
        migrations_dir = test_dir / "mayskull" / "storage" / "migrations" / "versions"
        
        expected_files = [
            "001_initial_schema.sql",
            "002_governance_tables.sql",
            "003_memory_indices.sql",
            "004_agent_identity.sql"
        ]
        
        for filename in expected_files:
            file_path = migrations_dir / filename
            assert file_path.exists(), f"Migration file missing: {filename} (looked in {migrations_dir})"
            
            # Verify file has content
            content = file_path.read_text()
            assert len(content) > 0
            assert "CREATE TABLE" in content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
