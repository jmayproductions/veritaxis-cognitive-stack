"""
Policy Versions - Version Management for System Policy

This module manages policy versions, ensuring immutability,
traceability, and safe rollback capabilities.

VERSIONING PHILOSOPHY:
- Versions are immutable once activated
- Rollback creates new version (never mutates old)
- Version graph must be navigable
- Active version must always be provable

Author: ITT++ Deterministic Decision Engine - Governance Layer
Version: 1.0.0
"""

from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime
from collections import defaultdict

from .approval_models import (
    PolicyVersion,
    PolicyChange,
    VersionGraph,
    VersionStatus,
    generate_version_id,
)


# ============================================================================
# VERSION MANAGER
# ============================================================================

class VersionManager:
    """
    Manages policy versions and version graph.
    
    DESIGN PRINCIPLE:
    Versions are append-only. No version is ever deleted or modified.
    """
    
    def __init__(self):
        self.graph = VersionGraph()
        self.next_version_number = 1
    
    def create_initial_version(
        self,
        approved_by: str,
        approval_reason: str
    ) -> PolicyVersion:
        """
        Create initial policy version (v1).
        
        Args:
            approved_by: Who approved initial version
            approval_reason: Why this initial state
        
        Returns:
            Initial PolicyVersion
        """
        version = PolicyVersion(
            version_id=generate_version_id(None, 1, datetime.utcnow()),
            version_number=1,
            version_timestamp=datetime.utcnow(),
            parent_version_id=None,
            changes=[],
            change_summary="Initial version",
            approved_by=approved_by,
            approval_reason=approval_reason,
            status=VersionStatus.ACTIVE,
            activation_timestamp=datetime.utcnow(),
        )
        
        # Compute audit hash
        version.audit_hash = version.compute_audit_hash()
        
        # Add to graph
        self.graph.add_version(version)
        self.graph.active_version_id = version.version_id
        self.next_version_number = 2
        
        return version
    
    def create_new_version(
        self,
        parent_version_id: str,
        changes: List[PolicyChange],
        approved_by: str,
        approval_decision_id: str,
        approval_reason: str,
        risk_acknowledgement: str,
        activation_conditions: Optional[Dict] = None,
        rollback_policy: Optional[str] = None
    ) -> PolicyVersion:
        """
        Create new policy version from approved changes.
        
        Args:
            parent_version_id: Parent version
            changes: List of changes in this version
            approved_by: Who approved
            approval_decision_id: Approval decision ID
            approval_reason: Why approved
            risk_acknowledgement: Risk acknowledgement text
            activation_conditions: Conditions for activation
            rollback_policy: Rollback policy
        
        Returns:
            New PolicyVersion (status=PENDING_ACTIVATION)
        """
        parent = self.graph.versions.get(parent_version_id)
        if not parent:
            raise ValueError(f"Parent version {parent_version_id} not found")
        
        # Generate change summary
        change_summary = self._generate_change_summary(changes)
        
        # Create new version
        version = PolicyVersion(
            version_id=generate_version_id(parent_version_id, self.next_version_number, datetime.utcnow()),
            version_number=self.next_version_number,
            version_timestamp=datetime.utcnow(),
            parent_version_id=parent_version_id,
            changes=changes,
            change_summary=change_summary,
            approved_by=approved_by,
            approval_decision_id=approval_decision_id,
            approval_reason=approval_reason,
            risk_acknowledgement=risk_acknowledgement,
            status=VersionStatus.PENDING_ACTIVATION,
            activation_conditions=activation_conditions or {},
            rollback_policy=rollback_policy,
        )
        
        # Compute audit hash
        version.audit_hash = version.compute_audit_hash()
        
        # Add to graph
        self.graph.add_version(version)
        self.next_version_number += 1
        
        return version
    
    def activate_version(
        self,
        version_id: str
    ) -> bool:
        """
        Activate a pending version.
        
        Args:
            version_id: Version to activate
        
        Returns:
            True if activated, False if error
        """
        version = self.graph.versions.get(version_id)
        if not version:
            return False
        
        if version.status != VersionStatus.PENDING_ACTIVATION:
            return False
        
        # Deactivate current active version
        if self.graph.active_version_id:
            current_active = self.graph.versions[self.graph.active_version_id]
            current_active.status = VersionStatus.SUPERSEDED
            current_active.superseded_by = version_id
        
        # Activate new version
        version.status = VersionStatus.ACTIVE
        version.activation_timestamp = datetime.utcnow()
        self.graph.active_version_id = version_id
        
        return True
    
    def rollback_to_version(
        self,
        target_version_id: str,
        approved_by: str,
        rollback_reason: str
    ) -> PolicyVersion:
        """
        Rollback to a previous version.
        
        DESIGN PRINCIPLE:
        Rollback creates a NEW version, it doesn't mutate history.
        
        Args:
            target_version_id: Version to rollback to
            approved_by: Who approved rollback
            rollback_reason: Why rolling back
        
        Returns:
            New version (copy of target with rollback metadata)
        """
        target = self.graph.versions.get(target_version_id)
        if not target:
            raise ValueError(f"Target version {target_version_id} not found")
        
        current_active = self.graph.get_active_version()
        if not current_active:
            raise ValueError("No active version to rollback from")
        
        # Create rollback version (copy of target state)
        rollback_version = PolicyVersion(
            version_id=generate_version_id(current_active.version_id, self.next_version_number, datetime.utcnow()),
            version_number=self.next_version_number,
            version_timestamp=datetime.utcnow(),
            parent_version_id=current_active.version_id,
            is_rollback=True,
            rolled_back_from=current_active.version_id,
            changes=target.changes,  # Same changes as target
            change_summary=f"Rollback to v{target.version_number}",
            approved_by=approved_by,
            approval_reason=rollback_reason,
            risk_acknowledgement=f"Rolling back from v{current_active.version_number} to v{target.version_number}",
            status=VersionStatus.PENDING_ACTIVATION,
        )
        
        # Compute audit hash
        rollback_version.audit_hash = rollback_version.compute_audit_hash()
        
        # Add to graph
        self.graph.add_version(rollback_version)
        self.next_version_number += 1
        
        # Auto-activate rollback
        self.activate_version(rollback_version.version_id)
        
        return rollback_version
    
    def get_active_version(self) -> Optional[PolicyVersion]:
        """Get currently active version."""
        return self.graph.get_active_version()
    
    def get_version(self, version_id: str) -> Optional[PolicyVersion]:
        """Get specific version."""
        return self.graph.versions.get(version_id)
    
    def get_version_lineage(self, version_id: str) -> List[PolicyVersion]:
        """
        Get lineage from root to version.
        
        Returns:
            List of versions from v1 to specified version
        """
        lineage_ids = self.graph.get_lineage(version_id)
        return [self.graph.versions[vid] for vid in lineage_ids if vid in self.graph.versions]
    
    def get_version_history(self) -> List[PolicyVersion]:
        """Get all versions in chronological order."""
        versions = list(self.graph.versions.values())
        versions.sort(key=lambda v: v.version_number)
        return versions
    
    def _generate_change_summary(self, changes: List[PolicyChange]) -> str:
        """Generate human-readable change summary."""
        if not changes:
            return "No changes"
        
        change_types = defaultdict(int)
        for change in changes:
            change_types[change.change_type] += 1
        
        parts = []
        for change_type, count in change_types.items():
            parts.append(f"{count} {change_type}")
        
        return ", ".join(parts)


# ============================================================================
# VERSION DIFFER
# ============================================================================

class VersionDiffer:
    """
    Computes differences between versions.
    
    DESIGN PRINCIPLE:
    Show what changed between any two versions.
    """
    
    @staticmethod
    def diff_versions(
        version1: PolicyVersion,
        version2: PolicyVersion
    ) -> Dict[str, any]:
        """
        Compute diff between two versions.
        
        Args:
            version1: Earlier version
            version2: Later version
        
        Returns:
            Diff information
        """
        # Collect all changes between versions
        changes_v1 = {c.target_entity_id: c for c in version1.changes}
        changes_v2 = {c.target_entity_id: c for c in version2.changes}
        
        all_entities = set(changes_v1.keys()) | set(changes_v2.keys())
        
        diffs = {
            'version1_id': version1.version_id,
            'version2_id': version2.version_id,
            'added_entities': [],
            'removed_entities': [],
            'modified_entities': [],
        }
        
        for entity_id in all_entities:
            if entity_id in changes_v2 and entity_id not in changes_v1:
                diffs['added_entities'].append(entity_id)
            elif entity_id in changes_v1 and entity_id not in changes_v2:
                diffs['removed_entities'].append(entity_id)
            elif entity_id in changes_v1 and entity_id in changes_v2:
                c1 = changes_v1[entity_id]
                c2 = changes_v2[entity_id]
                if c1.new_value != c2.new_value:
                    diffs['modified_entities'].append({
                        'entity_id': entity_id,
                        'old_value': c1.new_value,
                        'new_value': c2.new_value,
                    })
        
        return diffs


# ============================================================================
# VERSION VALIDATOR
# ============================================================================

class VersionValidator:
    """
    Validates version integrity.
    
    DESIGN PRINCIPLE:
    Versions must be cryptographically verifiable.
    """
    
    @staticmethod
    def validate_version(version: PolicyVersion) -> Tuple[bool, List[str]]:
        """
        Validate a version.
        
        Returns:
            (is_valid, list_of_issues)
        """
        issues = []
        
        # Check audit hash
        expected_hash = version.compute_audit_hash()
        if version.audit_hash != expected_hash:
            issues.append(f"Audit hash mismatch (expected {expected_hash}, got {version.audit_hash})")
        
        # Check version number
        if version.version_number < 1:
            issues.append(f"Invalid version number: {version.version_number}")
        
        # Check parent exists (except for v1)
        if version.version_number > 1 and not version.parent_version_id:
            issues.append("Missing parent version ID")
        
        # Check status transitions
        if version.status == VersionStatus.ACTIVE and not version.activation_timestamp:
            issues.append("Active version missing activation timestamp")
        
        is_valid = len(issues) == 0
        
        return is_valid, issues
    
    @staticmethod
    def validate_version_graph(graph: VersionGraph) -> Tuple[bool, List[str]]:
        """
        Validate entire version graph.
        
        Returns:
            (is_valid, list_of_issues)
        """
        issues = []
        
        # Check for exactly one active version
        active_count = sum(
            1 for v in graph.versions.values()
            if v.status == VersionStatus.ACTIVE
        )
        if active_count == 0:
            issues.append("No active version")
        elif active_count > 1:
            issues.append(f"Multiple active versions: {active_count}")
        
        # Check active_version_id matches
        if graph.active_version_id:
            if graph.active_version_id not in graph.versions:
                issues.append(f"Active version ID {graph.active_version_id} not in graph")
            else:
                active_version = graph.versions[graph.active_version_id]
                if active_version.status != VersionStatus.ACTIVE:
                    issues.append(f"Active version has wrong status: {active_version.status}")
        
        # Check parent relationships
        for version in graph.versions.values():
            if version.parent_version_id:
                if version.parent_version_id not in graph.versions:
                    issues.append(f"Version {version.version_id} has missing parent {version.parent_version_id}")
        
        # Check for cycles
        visited = set()
        for version_id in graph.versions:
            if version_id in visited:
                continue
            
            path = set()
            current = version_id
            while current:
                if current in path:
                    issues.append(f"Cycle detected at version {current}")
                    break
                path.add(current)
                visited.add(current)
                
                version = graph.versions[current]
                current = version.parent_version_id
        
        is_valid = len(issues) == 0
        
        return is_valid, issues


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_version_manager() -> VersionManager:
    """Create a new version manager."""
    return VersionManager()


def validate_version_integrity(version: PolicyVersion) -> Tuple[bool, List[str]]:
    """Validate version integrity."""
    return VersionValidator.validate_version(version)
