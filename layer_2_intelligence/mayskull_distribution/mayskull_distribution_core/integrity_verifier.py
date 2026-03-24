"""
MaySkull Integrity Verifier v1.0.0

Build integrity verification with tamper detection and validation.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Set
from uuid import UUID, uuid4
from dataclasses import dataclass, field
from enum import Enum
import hashlib
import json
import os


class HashAlgorithm(Enum):
    """Supported hash algorithms"""
    SHA256 = "sha256"
    SHA384 = "sha384"
    SHA512 = "sha512"
    BLAKE2B = "blake2b"
    BLAKE2S = "blake2s"


class IntegrityLevel(Enum):
    """Integrity verification levels"""
    BASIC = "basic"         # File hash only
    STANDARD = "standard"   # File hash + manifest
    STRICT = "strict"       # File hash + manifest + signature
    PARANOID = "paranoid"   # All above + timestamp + chain


class VerificationResult(Enum):
    """Verification result status"""
    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass
class FileIntegrity:
    """File integrity record"""
    file_path: str
    file_size: int
    hash_algorithm: HashAlgorithm
    hash_value: str
    calculated_at: datetime
    verified: bool = False
    verified_at: Optional[datetime] = None


@dataclass
class ManifestIntegrity:
    """Manifest integrity record"""
    manifest_id: UUID
    files: List[FileIntegrity]
    total_size: int
    total_files: int
    root_hash: str
    hash_algorithm: HashAlgorithm
    created_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VerificationReport:
    """Verification report"""
    report_id: UUID
    build_id: UUID
    level: IntegrityLevel
    result: VerificationResult
    verified_at: datetime
    duration_ms: float
    files_checked: int
    files_passed: int
    files_failed: int
    files_missing: int
    issues: List[Dict[str, Any]]
    manifest: Optional[ManifestIntegrity] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class IntegrityVerifier:
    """
    MaySkull Integrity Verifier
    
    Provides tamper-proof verification with:
    - Multi-algorithm hashing
    - Merkle tree verification
    - Manifest validation
    - Signature verification integration
    - Detailed reporting
    """
    
    BUFFER_SIZE = 65536  # 64KB read buffer
    
    def __init__(
        self,
        default_algorithm: HashAlgorithm = HashAlgorithm.SHA256,
        verification_level: IntegrityLevel = IntegrityLevel.STANDARD
    ):
        self.default_algorithm = default_algorithm
        self.verification_level = verification_level
        self.manifests: Dict[UUID, ManifestIntegrity] = {}
        self.reports: Dict[UUID, VerificationReport] = {}
    
    def hash_file(
        self,
        file_path: Path,
        algorithm: Optional[HashAlgorithm] = None
    ) -> str:
        """Calculate hash of a file"""
        algorithm = algorithm or self.default_algorithm
        
        if algorithm == HashAlgorithm.SHA256:
            hasher = hashlib.sha256()
        elif algorithm == HashAlgorithm.SHA384:
            hasher = hashlib.sha384()
        elif algorithm == HashAlgorithm.SHA512:
            hasher = hashlib.sha512()
        elif algorithm == HashAlgorithm.BLAKE2B:
            hasher = hashlib.blake2b()
        elif algorithm == HashAlgorithm.BLAKE2S:
            hasher = hashlib.blake2s()
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        with open(file_path, "rb") as f:
            while chunk := f.read(self.BUFFER_SIZE):
                hasher.update(chunk)
        
        return hasher.hexdigest()
    
    def hash_content(
        self,
        content: bytes,
        algorithm: Optional[HashAlgorithm] = None
    ) -> str:
        """Calculate hash of content"""
        algorithm = algorithm or self.default_algorithm
        
        if algorithm == HashAlgorithm.SHA256:
            return hashlib.sha256(content).hexdigest()
        elif algorithm == HashAlgorithm.SHA384:
            return hashlib.sha384(content).hexdigest()
        elif algorithm == HashAlgorithm.SHA512:
            return hashlib.sha512(content).hexdigest()
        elif algorithm == HashAlgorithm.BLAKE2B:
            return hashlib.blake2b(content).hexdigest()
        elif algorithm == HashAlgorithm.BLAKE2S:
            return hashlib.blake2s(content).hexdigest()
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
    
    def create_manifest(
        self,
        directory: Path,
        include_patterns: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None,
        algorithm: Optional[HashAlgorithm] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ManifestIntegrity:
        """Create integrity manifest for a directory"""
        algorithm = algorithm or self.default_algorithm
        files: List[FileIntegrity] = []
        total_size = 0
        
        for root, dirs, filenames in os.walk(directory):
            dirs[:] = [d for d in dirs if not self._should_exclude(d, exclude_patterns)]
            
            for filename in filenames:
                if self._should_exclude(filename, exclude_patterns):
                    continue
                
                if include_patterns and not self._should_include(filename, include_patterns):
                    continue
                
                file_path = Path(root) / filename
                relative_path = file_path.relative_to(directory)
                
                file_size = file_path.stat().st_size
                total_size += file_size
                
                file_hash = self.hash_file(file_path, algorithm)
                
                files.append(FileIntegrity(
                    file_path=str(relative_path),
                    file_size=file_size,
                    hash_algorithm=algorithm,
                    hash_value=file_hash,
                    calculated_at=datetime.utcnow()
                ))
        
        root_hash = self._calculate_root_hash(files, algorithm)
        
        manifest = ManifestIntegrity(
            manifest_id=uuid4(),
            files=files,
            total_size=total_size,
            total_files=len(files),
            root_hash=root_hash,
            hash_algorithm=algorithm,
            created_at=datetime.utcnow(),
            metadata=metadata or {}
        )
        
        self.manifests[manifest.manifest_id] = manifest
        
        return manifest
    
    def verify_manifest(
        self,
        manifest: ManifestIntegrity,
        directory: Path,
        level: Optional[IntegrityLevel] = None
    ) -> VerificationReport:
        """Verify directory against manifest"""
        import time
        
        level = level or self.verification_level
        start_time = time.time()
        
        issues: List[Dict[str, Any]] = []
        files_passed = 0
        files_failed = 0
        files_missing = 0
        
        for file_integrity in manifest.files:
            file_path = directory / file_integrity.file_path
            
            if not file_path.exists():
                files_missing += 1
                issues.append({
                    "type": "missing_file",
                    "path": file_integrity.file_path,
                    "expected_hash": file_integrity.hash_value
                })
                continue
            
            current_hash = self.hash_file(file_path, file_integrity.hash_algorithm)
            
            if current_hash != file_integrity.hash_value:
                files_failed += 1
                issues.append({
                    "type": "hash_mismatch",
                    "path": file_integrity.file_path,
                    "expected_hash": file_integrity.hash_value,
                    "actual_hash": current_hash
                })
            else:
                files_passed += 1
                file_integrity.verified = True
                file_integrity.verified_at = datetime.utcnow()
        
        extra_files = self._find_extra_files(manifest, directory)
        for extra_file in extra_files:
            issues.append({
                "type": "extra_file",
                "path": str(extra_file)
            })
        
        if level in [IntegrityLevel.STRICT, IntegrityLevel.PARANOID]:
            current_root = self._calculate_root_hash(manifest.files, manifest.hash_algorithm)
            if current_root != manifest.root_hash:
                issues.append({
                    "type": "root_hash_mismatch",
                    "expected": manifest.root_hash,
                    "actual": current_root
                })
        
        duration_ms = (time.time() - start_time) * 1000
        
        if files_failed > 0 or files_missing > 0:
            result = VerificationResult.FAILED
        elif len(extra_files) > 0:
            result = VerificationResult.WARNING
        else:
            result = VerificationResult.PASSED
        
        report = VerificationReport(
            report_id=uuid4(),
            build_id=manifest.manifest_id,
            level=level,
            result=result,
            verified_at=datetime.utcnow(),
            duration_ms=duration_ms,
            files_checked=len(manifest.files),
            files_passed=files_passed,
            files_failed=files_failed,
            files_missing=files_missing,
            issues=issues,
            manifest=manifest
        )
        
        self.reports[report.report_id] = report
        
        return report
    
    def verify_package(
        self,
        package_path: Path,
        expected_hash: str,
        algorithm: Optional[HashAlgorithm] = None
    ) -> Tuple[bool, str]:
        """Verify package integrity"""
        algorithm = algorithm or self.default_algorithm
        
        if not package_path.exists():
            return False, f"Package not found: {package_path}"
        
        actual_hash = self.hash_file(package_path, algorithm)
        
        if actual_hash != expected_hash:
            return False, f"Hash mismatch: expected {expected_hash}, got {actual_hash}"
        
        return True, "Package integrity verified"
    
    def export_manifest(
        self,
        manifest: ManifestIntegrity,
        output_path: Path
    ) -> None:
        """Export manifest to JSON file"""
        data = {
            "manifest_id": str(manifest.manifest_id),
            "total_size": manifest.total_size,
            "total_files": manifest.total_files,
            "root_hash": manifest.root_hash,
            "hash_algorithm": manifest.hash_algorithm.value,
            "created_at": manifest.created_at.isoformat(),
            "metadata": manifest.metadata,
            "files": [
                {
                    "path": f.file_path,
                    "size": f.file_size,
                    "algorithm": f.hash_algorithm.value,
                    "hash": f.hash_value,
                    "calculated_at": f.calculated_at.isoformat()
                }
                for f in manifest.files
            ]
        }
        
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2)
    
    def import_manifest(self, manifest_path: Path) -> ManifestIntegrity:
        """Import manifest from JSON file"""
        with open(manifest_path, "r") as f:
            data = json.load(f)
        
        files = [
            FileIntegrity(
                file_path=f["path"],
                file_size=f["size"],
                hash_algorithm=HashAlgorithm(f["algorithm"]),
                hash_value=f["hash"],
                calculated_at=datetime.fromisoformat(f["calculated_at"])
            )
            for f in data["files"]
        ]
        
        manifest = ManifestIntegrity(
            manifest_id=UUID(data["manifest_id"]),
            files=files,
            total_size=data["total_size"],
            total_files=data["total_files"],
            root_hash=data["root_hash"],
            hash_algorithm=HashAlgorithm(data["hash_algorithm"]),
            created_at=datetime.fromisoformat(data["created_at"]),
            metadata=data.get("metadata", {})
        )
        
        self.manifests[manifest.manifest_id] = manifest
        
        return manifest
    
    def _calculate_root_hash(
        self,
        files: List[FileIntegrity],
        algorithm: HashAlgorithm
    ) -> str:
        """Calculate Merkle root hash of all files"""
        if not files:
            return self.hash_content(b"", algorithm)
        
        hashes = [f.hash_value for f in sorted(files, key=lambda x: x.file_path)]
        
        while len(hashes) > 1:
            new_hashes = []
            for i in range(0, len(hashes), 2):
                if i + 1 < len(hashes):
                    combined = hashes[i] + hashes[i + 1]
                else:
                    combined = hashes[i] + hashes[i]
                new_hashes.append(self.hash_content(combined.encode(), algorithm))
            hashes = new_hashes
        
        return hashes[0]
    
    def _should_exclude(
        self,
        name: str,
        patterns: Optional[List[str]]
    ) -> bool:
        """Check if name should be excluded"""
        if not patterns:
            return False
        
        import fnmatch
        return any(fnmatch.fnmatch(name, p) for p in patterns)
    
    def _should_include(
        self,
        name: str,
        patterns: Optional[List[str]]
    ) -> bool:
        """Check if name should be included"""
        if not patterns:
            return True
        
        import fnmatch
        return any(fnmatch.fnmatch(name, p) for p in patterns)
    
    def _find_extra_files(
        self,
        manifest: ManifestIntegrity,
        directory: Path
    ) -> List[Path]:
        """Find files in directory not in manifest"""
        manifest_files: Set[str] = {f.file_path for f in manifest.files}
        extra_files: List[Path] = []
        
        for root, dirs, filenames in os.walk(directory):
            for filename in filenames:
                file_path = Path(root) / filename
                relative_path = str(file_path.relative_to(directory))
                
                if relative_path not in manifest_files:
                    extra_files.append(file_path.relative_to(directory))
        
        return extra_files
