"""
VersionLineage Engine v1.0.0

Version genealogy management with lineage tracking,
mutation tracking, and integrity verification.
"""

import asyncio
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any

from .schemas import (
    VersionLineage,
    LineageRelation,
    IdentityType,
)


class VersionLineageEngine:
    """
    Version genealogy management engine.
    
    Provides:
    - Version lineage tracking
    - Parent-child relationships
    - Fork and merge tracking
    - Mutation tracking
    - Integrity verification
    - Lineage depth calculation
    """
    
    def __init__(self):
        # Storage
        self._lineages: Dict[str, VersionLineage] = {}
        self._by_version: Dict[str, str] = {}  # version_string -> lineage_id
        self._by_identity: Dict[str, List[str]] = {}  # identity_id -> [lineage_ids]
        self._lineage_tree: Dict[str, List[str]] = {}  # parent_version -> [child_lineages]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_lineage(
        self,
        version: str,
        identity_id: str,
        identity_type: IdentityType,
        build_id: str,
        parent_version: Optional[str] = None,
        relation: LineageRelation = LineageRelation.PARENT,
        commit_hash: Optional[str] = None,
        signed: bool = False,
        signature_id: Optional[str] = None,
        mutations: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> VersionLineage:
        """
        Create version lineage record.
        
        Args:
            version: Version identifier (e.g., "1.0.0")
            identity_id: Associated identity ID
            identity_type: Type of identity
            build_id: Build identifier
            parent_version: Parent version (lineage_id)
            relation: Relationship to parent
            commit_hash: Git commit hash
            signed: Is cryptographically signed
            signature_id: Signature reference
            mutations: List of mutations from parent
            metadata: Additional metadata
        
        Returns:
            VersionLineage record
        """
        async with self._lock:
            # Generate lineage ID
            lineage_id = f"lineage_{version.replace('.', '_')}_{identity_id[:8]}"
            
            # Calculate lineage depth
            lineage_depth = 0
            if parent_version and parent_version in self._lineages:
                parent = self._lineages[parent_version]
                lineage_depth = parent.lineage_depth + 1
            
            # Generate version checksum
            checksum = self._generate_checksum(
                version=version,
                build_id=build_id,
                identity_id=identity_id,
            )
            
            # Create lineage record
            lineage = VersionLineage(
                lineage_id=lineage_id,
                version=version,
                created_at=datetime.utcnow(),
                parent_version=parent_version,
                relation=relation,
                lineage_depth=lineage_depth,
                identity_id=identity_id,
                identity_type=identity_type,
                build_id=build_id,
                commit_hash=commit_hash,
                checksum=checksum,
                signed=signed,
                signature_id=signature_id,
                mutations=mutations or [],
                metadata=metadata or {},
            )
            
            # Store
            self._lineages[lineage_id] = lineage
            self._by_version[version] = lineage_id
            
            # Index by identity
            if identity_id not in self._by_identity:
                self._by_identity[identity_id] = []
            self._by_identity[identity_id].append(lineage_id)
            
            # Track lineage tree
            if parent_version:
                if parent_version not in self._lineage_tree:
                    self._lineage_tree[parent_version] = []
                self._lineage_tree[parent_version].append(lineage_id)
            
            return lineage
    
    async def get_lineage(
        self,
        lineage_id: str,
    ) -> Optional[VersionLineage]:
        """Get lineage by ID"""
        return self._lineages.get(lineage_id)
    
    async def get_lineage_by_version(
        self,
        version: str,
    ) -> Optional[VersionLineage]:
        """Get lineage by version string"""
        lineage_id = self._by_version.get(version)
        if lineage_id:
            return self._lineages.get(lineage_id)
        return None
    
    async def get_lineages_by_identity(
        self,
        identity_id: str,
    ) -> List[VersionLineage]:
        """Get all lineages for identity"""
        lineage_ids = self._by_identity.get(identity_id, [])
        
        return [
            self._lineages[lid]
            for lid in lineage_ids
            if lid in self._lineages
        ]
    
    async def get_lineage_ancestry(
        self,
        lineage_id: str,
    ) -> List[VersionLineage]:
        """
        Get lineage ancestry (all ancestors).
        
        Args:
            lineage_id: Lineage ID
        
        Returns:
            List of lineages from parent to root
        """
        ancestry = []
        
        current = self._lineages.get(lineage_id)
        while current and current.parent_version:
            parent = self._lineages.get(current.parent_version)
            if parent:
                ancestry.append(parent)
                current = parent
            else:
                break
        
        return ancestry
    
    async def get_lineage_children(
        self,
        lineage_id: str,
    ) -> List[VersionLineage]:
        """Get direct children of lineage"""
        child_ids = self._lineage_tree.get(lineage_id, [])
        
        return [
            self._lineages[cid]
            for cid in child_ids
            if cid in self._lineages
        ]
    
    async def get_lineage_descendants(
        self,
        lineage_id: str,
    ) -> List[VersionLineage]:
        """
        Get all descendants (recursive).
        
        Args:
            lineage_id: Lineage ID
        
        Returns:
            List of all descendant lineages
        """
        descendants = []
        
        def collect_descendants(lid: str):
            children = self._lineage_tree.get(lid, [])
            for child_id in children:
                if child_id in self._lineages:
                    descendants.append(self._lineages[child_id])
                    collect_descendants(child_id)
        
        collect_descendants(lineage_id)
        return descendants
    
    async def get_forks(
        self,
        lineage_id: str,
    ) -> List[VersionLineage]:
        """Get all forks from lineage"""
        children = await self.get_lineage_children(lineage_id)
        
        return [
            child
            for child in children
            if child.relation == LineageRelation.FORK
        ]
    
    async def get_merges(
        self,
        lineage_id: str,
    ) -> List[VersionLineage]:
        """Get all merges from lineage"""
        children = await self.get_lineage_children(lineage_id)
        
        return [
            child
            for child in children
            if child.relation == LineageRelation.MERGE
        ]
    
    async def verify_checksum(
        self,
        lineage_id: str,
    ) -> bool:
        """
        Verify lineage checksum integrity.
        
        Args:
            lineage_id: Lineage ID
        
        Returns:
            True if checksum is valid
        """
        lineage = self._lineages.get(lineage_id)
        if not lineage:
            return False
        
        # Recalculate checksum
        expected_checksum = self._generate_checksum(
            version=lineage.version,
            build_id=lineage.build_id,
            identity_id=lineage.identity_id,
        )
        
        return lineage.checksum == expected_checksum
    
    async def add_mutation(
        self,
        lineage_id: str,
        mutation: str,
    ) -> bool:
        """
        Add mutation to lineage.
        
        Args:
            lineage_id: Lineage ID
            mutation: Mutation description
        
        Returns:
            True if added
        """
        async with self._lock:
            lineage = self._lineages.get(lineage_id)
            if not lineage:
                return False
            
            lineage.mutations.append(mutation)
            return True
    
    async def get_root_lineages(self) -> List[VersionLineage]:
        """Get all root lineages (no parent)"""
        return [
            lineage
            for lineage in self._lineages.values()
            if lineage.parent_version is None
        ]
    
    async def get_signed_lineages(self) -> List[VersionLineage]:
        """Get all signed lineages"""
        return [
            lineage
            for lineage in self._lineages.values()
            if lineage.signed
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get lineage statistics"""
        total = len(self._lineages)
        
        by_relation = {}
        by_identity_type = {}
        depths = []
        signed_count = 0
        root_count = 0
        total_mutations = 0
        
        for lineage in self._lineages.values():
            # By relation
            rel_key = lineage.relation.value
            by_relation[rel_key] = by_relation.get(rel_key, 0) + 1
            
            # By identity type
            type_key = lineage.identity_type.value
            by_identity_type[type_key] = by_identity_type.get(type_key, 0) + 1
            
            # Depth
            depths.append(lineage.lineage_depth)
            
            # Signed
            if lineage.signed:
                signed_count += 1
            
            # Root
            if lineage.parent_version is None:
                root_count += 1
            
            # Mutations
            total_mutations += len(lineage.mutations)
        
        return {
            "total_lineages": total,
            "by_relation": by_relation,
            "by_identity_type": by_identity_type,
            "max_depth": max(depths) if depths else 0,
            "avg_depth": sum(depths) / len(depths) if depths else 0,
            "signed_lineages": signed_count,
            "root_lineages": root_count,
            "total_mutations": total_mutations,
            "avg_mutations_per_lineage": total_mutations / total if total > 0 else 0,
        }
    
    def _generate_checksum(
        self,
        version: str,
        build_id: str,
        identity_id: str,
    ) -> str:
        """
        Generate version checksum.
        
        Args:
            version: Version string
            build_id: Build ID
            identity_id: Identity ID
        
        Returns:
            Checksum as hex string
        """
        # Combine version components
        data = f"{version}:{build_id}:{identity_id}"
        
        # Generate SHA-256 checksum
        checksum_bytes = hashlib.sha256(data.encode()).digest()
        
        return checksum_bytes.hex()


__all__ = ["VersionLineageEngine"]
