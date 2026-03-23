"""
🛡️ EXTERNAL MESH INGEST MODULE - JSON SCHEMAS
===============================================

Type-safe data structures for secure mesh ingestion and sanitization.

This module defines the INPUT and OUTPUT contracts for the ExternalMeshIngestModule.
All schemas are JSON-serializable and designed for CI/CD integration.

Author: MaySkull Pipeline Security Team
Version: 1.0.0
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime
import json
import uuid


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════

class SourceType(Enum):
    """Source of the incoming mesh asset."""
    API = "api"                    # External API (Meshy, Tripo, etc.)
    UPLOAD = "upload"              # User file upload
    LOCAL = "local"                # Local file path
    PROCEDURAL = "procedural"      # Procedurally generated


class FileFormat(Enum):
    """Supported 3D file formats."""
    FBX = "fbx"
    OBJ = "obj"
    GLTF = "gltf"
    GLB = "glb"
    STL = "stl"
    BLEND = "blend"
    UNKNOWN = "unknown"


class TargetPipeline(Enum):
    """Downstream pipeline this asset is intended for."""
    PIXEL = "pixel"                # PixelSynth rendering
    GAME = "game"                  # Game engine export
    ML = "ml"                      # ML dataset generation
    CINEMATIC = "cinematic"        # High-fidelity rendering
    GENERIC = "generic"            # No specific pipeline


class StrictnessLevel(Enum):
    """How aggressively to sanitize."""
    LOW = "low"                    # Minimal checks, accept most assets
    MEDIUM = "medium"              # Balanced validation
    HIGH = "high"                  # Strict validation
    CRITICAL = "critical"          # Reject anything suspicious


class MaterialPolicy(Enum):
    """How to handle external materials."""
    STRIP = "strip"                # Remove all materials (default)
    STRIP_FORCE = "strip_force"    # Remove all + clear node trees
    VALIDATE_PATHS = "validate_paths"  # Keep materials, validate textures
    WHITELIST = "whitelist"        # Allow specific shader patterns
    PRESERVE = "preserve"          # Keep all materials (dangerous)


class NgonPolicy(Enum):
    """How to handle polygons with >4 vertices."""
    ALLOW = "allow"                # Keep ngons
    ALLOW_QUADS = "allow_quads"    # Allow quads, reject >4
    TRIANGULATE = "triangulate"    # Auto-triangulate all
    REJECT = "reject"              # Reject assets with ngons


class TrustClassification(Enum):
    """Final trust assessment of the ingested asset."""
    TRUSTED = "trusted"                      # Passed all checks, no fixes needed
    CONDITIONALLY_TRUSTED = "conditionally_trusted"  # Passed with auto-fixes
    REJECTED = "rejected"                    # Failed critical checks


class SanitizationSeverity(Enum):
    """Severity level of sanitization issues."""
    INFO = "info"                  # Informational (not a problem)
    WARN = "warn"                  # Warning (fixed automatically)
    FAIL = "fail"                  # Failure (blocking issue)


class IssueCategory(Enum):
    """Category of sanitization issue."""
    TOPOLOGY = "topology"
    SCALE = "scale"
    TRANSFORM = "transform"
    MATERIAL = "material"
    RIGGING = "rigging"
    METADATA = "metadata"
    PERFORMANCE = "performance"
    SECURITY = "security"


# ═══════════════════════════════════════════════════════════════════════════
# INPUT SCHEMA
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class IngestRequest:
    """
    Input schema for ExternalMeshIngestModule.
    
    This is the CONTRACT for requesting mesh ingestion.
    All fields are validated before processing begins.
    """
    
    # ─── Source Information ───
    source_type: SourceType
    source_identifier: str              # API job ID, file path, etc.
    file_format: FileFormat
    file_path: Optional[str] = None     # Path to local file (if applicable)
    file_data: Optional[bytes] = None   # Raw file bytes (for API/upload)
    
    # ─── Target Configuration ───
    target_pipeline: TargetPipeline = TargetPipeline.GENERIC
    strictness: StrictnessLevel = StrictnessLevel.MEDIUM
    
    # ─── Sanitization Settings ───
    auto_fix_enabled: bool = True
    poly_budget: int = 100000           # Max triangles
    ngon_policy: NgonPolicy = NgonPolicy.TRIANGULATE
    material_policy: MaterialPolicy = MaterialPolicy.STRIP
    rigging_required: bool = False
    
    # ─── Validation Filters ───
    reject_on: List[str] = field(default_factory=lambda: [
        "non_manifold_unfixable",
        "extreme_scale",
        "malformed_file"
    ])
    
    # ─── Advanced Options ───
    pixel_perfect_mode: bool = False    # For PixelSynth integration
    preserve_vertex_colors: bool = True
    preserve_uv_layers: bool = True
    force_z_up: bool = True             # Convert Y-up to Z-up
    normalize_scale: bool = True        # Scale to 1.0-2.0m
    timeout_seconds: int = 30
    memory_limit_mb: int = 512
    
    # ─── Metadata ───
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    user_tags: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        data = asdict(self)
        # Convert enums to strings
        data['source_type'] = self.source_type.value
        data['file_format'] = self.file_format.value
        data['target_pipeline'] = self.target_pipeline.value
        data['strictness'] = self.strictness.value
        data['ngon_policy'] = self.ngon_policy.value
        data['material_policy'] = self.material_policy.value
        # Remove binary data from serialization
        if 'file_data' in data:
            data['file_data'] = f"<{len(self.file_data)} bytes>" if self.file_data else None
        return data
    
    def to_json(self) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IngestRequest':
        """Deserialize from dictionary."""
        # Convert string values back to enums
        if 'source_type' in data and isinstance(data['source_type'], str):
            data['source_type'] = SourceType(data['source_type'])
        if 'file_format' in data and isinstance(data['file_format'], str):
            data['file_format'] = FileFormat(data['file_format'])
        if 'target_pipeline' in data and isinstance(data['target_pipeline'], str):
            data['target_pipeline'] = TargetPipeline(data['target_pipeline'])
        if 'strictness' in data and isinstance(data['strictness'], str):
            data['strictness'] = StrictnessLevel(data['strictness'])
        if 'ngon_policy' in data and isinstance(data['ngon_policy'], str):
            data['ngon_policy'] = NgonPolicy(data['ngon_policy'])
        if 'material_policy' in data and isinstance(data['material_policy'], str):
            data['material_policy'] = MaterialPolicy(data['material_policy'])
        return cls(**data)


# ═══════════════════════════════════════════════════════════════════════════
# SANITIZATION RESULTS
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class SanitizationIssue:
    """A single issue detected during sanitization."""
    
    category: IssueCategory
    severity: SanitizationSeverity
    issue_id: str                       # E.g., "TOPO_001_NON_MANIFOLD"
    message: str                        # Human-readable description
    affected_elements: List[str] = field(default_factory=list)  # Vertex/face indices
    auto_fixed: bool = False
    fix_description: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['category'] = self.category.value
        data['severity'] = self.severity.value
        return data


@dataclass
class GeometryStatistics:
    """Statistics about the mesh geometry."""
    
    # ─── Counts ───
    vertices: int = 0
    edges: int = 0
    faces: int = 0
    triangles: int = 0
    quads: int = 0
    ngons: int = 0
    
    # ─── Topology ───
    non_manifold_edges: int = 0
    degenerate_faces: int = 0
    loose_vertices: int = 0
    loose_edges: int = 0
    
    # ─── Materials ───
    material_slots: int = 0
    materials_stripped: int = 0
    
    # ─── UVs & Colors ───
    uv_layers: int = 0
    vertex_color_layers: int = 0
    
    # ─── Rigging ───
    has_armature: bool = False
    bone_count: int = 0
    vertex_groups: int = 0
    
    # ─── Performance ───
    poly_budget_used: float = 0.0       # 0.0 to 1.0
    memory_mb: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TransformInfo:
    """Information about the asset's transforms."""
    
    # ─── Pre-Normalization ───
    original_scale: tuple = (1.0, 1.0, 1.0)
    original_rotation: tuple = (0.0, 0.0, 0.0)
    original_location: tuple = (0.0, 0.0, 0.0)
    
    # ─── Post-Normalization ───
    final_scale: tuple = (1.0, 1.0, 1.0)
    final_rotation: tuple = (0.0, 0.0, 0.0)
    final_location: tuple = (0.0, 0.0, 0.0)
    
    # ─── Corrections Applied ───
    scale_normalized: bool = False
    rotation_applied: bool = False
    origin_reset: bool = False
    axis_converted: bool = False        # Y-up to Z-up
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ═══════════════════════════════════════════════════════════════════════════
# OUTPUT SCHEMA
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class IngestReport:
    """
    Output schema for ExternalMeshIngestModule.
    
    This is the CONTRACT for reporting ingestion results.
    Contains all information needed to audit and track the sanitization process.
    """
    
    # ─── Identification ───
    ingest_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str = ""
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    # ─── Source Information ───
    source_type: SourceType = SourceType.LOCAL
    source_identifier: str = ""
    file_format: FileFormat = FileFormat.UNKNOWN
    file_size_bytes: int = 0
    
    # ─── Sanitization Results ───
    issues_detected: List[SanitizationIssue] = field(default_factory=list)
    fixes_applied: List[str] = field(default_factory=list)
    geometry_stats: GeometryStatistics = field(default_factory=GeometryStatistics)
    transform_info: TransformInfo = field(default_factory=TransformInfo)
    
    # ─── Trust Assessment ───
    trust_classification: TrustClassification = TrustClassification.REJECTED
    risk_score: int = 100               # 0-100 (lower is better)
    pipeline_ready: bool = False
    rejection_reason: Optional[str] = None
    
    # ─── Asset Identification ───
    asset_fingerprint: str = ""        # SHA256 hash
    blender_object_name: str = ""      # Name in Blender scene
    blender_collection: str = "Ingested_Assets"
    
    # ─── Performance Metrics ───
    ingest_time_seconds: float = 0.0
    memory_peak_mb: float = 0.0
    
    # ─── Metadata ───
    sanitization_profile: str = "GENERIC"
    blender_version: str = ""
    module_version: str = "1.0.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        data = asdict(self)
        # Convert enums
        data['source_type'] = self.source_type.value
        data['file_format'] = self.file_format.value
        data['trust_classification'] = self.trust_classification.value
        # Convert nested dataclasses
        data['issues_detected'] = [issue.to_dict() for issue in self.issues_detected]
        data['geometry_stats'] = self.geometry_stats.to_dict()
        data['transform_info'] = self.transform_info.to_dict()
        return data
    
    def to_json(self) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    def save_to_file(self, filepath: str):
        """Save report to JSON file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(self.to_json())
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'IngestReport':
        """Deserialize from dictionary."""
        # Convert enums
        if 'source_type' in data and isinstance(data['source_type'], str):
            data['source_type'] = SourceType(data['source_type'])
        if 'file_format' in data and isinstance(data['file_format'], str):
            data['file_format'] = FileFormat(data['file_format'])
        if 'trust_classification' in data and isinstance(data['trust_classification'], str):
            data['trust_classification'] = TrustClassification(data['trust_classification'])
        
        # Convert nested objects
        if 'issues_detected' in data:
            issues = []
            for issue_data in data['issues_detected']:
                if isinstance(issue_data.get('category'), str):
                    issue_data['category'] = IssueCategory(issue_data['category'])
                if isinstance(issue_data.get('severity'), str):
                    issue_data['severity'] = SanitizationSeverity(issue_data['severity'])
                issues.append(SanitizationIssue(**issue_data))
            data['issues_detected'] = issues
        
        if 'geometry_stats' in data and isinstance(data['geometry_stats'], dict):
            data['geometry_stats'] = GeometryStatistics(**data['geometry_stats'])
        
        if 'transform_info' in data and isinstance(data['transform_info'], dict):
            data['transform_info'] = TransformInfo(**data['transform_info'])
        
        return cls(**data)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'IngestReport':
        """Load report from JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)
    
    def get_summary(self) -> str:
        """Generate human-readable summary."""
        lines = []
        lines.append(f"═══ INGEST REPORT ═══")
        lines.append(f"Asset: {self.blender_object_name}")
        lines.append(f"Trust: {self.trust_classification.value.upper()}")
        lines.append(f"Risk Score: {self.risk_score}/100")
        lines.append(f"Pipeline Ready: {'✓' if self.pipeline_ready else '✗'}")
        lines.append(f"")
        lines.append(f"Geometry:")
        lines.append(f"  Vertices: {self.geometry_stats.vertices:,}")
        lines.append(f"  Faces: {self.geometry_stats.faces:,}")
        lines.append(f"  Triangles: {self.geometry_stats.triangles:,}")
        lines.append(f"")
        
        if self.issues_detected:
            lines.append(f"Issues Detected ({len(self.issues_detected)}):")
            for issue in self.issues_detected[:5]:  # Show first 5
                icon = "❌" if issue.severity == SanitizationSeverity.FAIL else "⚠️" if issue.severity == SanitizationSeverity.WARN else "ℹ️"
                fixed = " [FIXED]" if issue.auto_fixed else ""
                lines.append(f"  {icon} {issue.message}{fixed}")
            if len(self.issues_detected) > 5:
                lines.append(f"  ... and {len(self.issues_detected) - 5} more")
        else:
            lines.append(f"✓ No issues detected")
        
        if self.fixes_applied:
            lines.append(f"")
            lines.append(f"Fixes Applied ({len(self.fixes_applied)}):")
            for fix in self.fixes_applied[:3]:
                lines.append(f"  • {fix}")
            if len(self.fixes_applied) > 3:
                lines.append(f"  ... and {len(self.fixes_applied) - 3} more")
        
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# JSON SCHEMA GENERATION
# ═══════════════════════════════════════════════════════════════════════════

def get_json_schema_ingest_request() -> Dict[str, Any]:
    """Generate JSON schema for IngestRequest (for API documentation)."""
    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "IngestRequest",
        "type": "object",
        "required": ["source_type", "source_identifier", "file_format"],
        "properties": {
            "source_type": {"type": "string", "enum": [e.value for e in SourceType]},
            "source_identifier": {"type": "string"},
            "file_format": {"type": "string", "enum": [e.value for e in FileFormat]},
            "file_path": {"type": ["string", "null"]},
            "target_pipeline": {"type": "string", "enum": [e.value for e in TargetPipeline]},
            "strictness": {"type": "string", "enum": [e.value for e in StrictnessLevel]},
            "auto_fix_enabled": {"type": "boolean"},
            "poly_budget": {"type": "integer", "minimum": 1000},
            "ngon_policy": {"type": "string", "enum": [e.value for e in NgonPolicy]},
            "material_policy": {"type": "string", "enum": [e.value for e in MaterialPolicy]},
            "rigging_required": {"type": "boolean"},
            "reject_on": {"type": "array", "items": {"type": "string"}},
            "pixel_perfect_mode": {"type": "boolean"},
            "timeout_seconds": {"type": "integer", "minimum": 5, "maximum": 300},
        }
    }


def get_json_schema_ingest_report() -> Dict[str, Any]:
    """Generate JSON schema for IngestReport (for validation)."""
    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "IngestReport",
        "type": "object",
        "required": ["ingest_id", "trust_classification", "pipeline_ready"],
        "properties": {
            "ingest_id": {"type": "string", "format": "uuid"},
            "request_id": {"type": "string"},
            "timestamp": {"type": "string", "format": "date-time"},
            "source_type": {"type": "string", "enum": [e.value for e in SourceType]},
            "trust_classification": {"type": "string", "enum": [e.value for e in TrustClassification]},
            "risk_score": {"type": "integer", "minimum": 0, "maximum": 100},
            "pipeline_ready": {"type": "boolean"},
            "asset_fingerprint": {"type": "string"},
            "blender_object_name": {"type": "string"},
        }
    }


# ═══════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def create_pixelsynth_request(file_path: str) -> IngestRequest:
    """Create a pre-configured request for PixelSynth pipeline."""
    return IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier=file_path,
        file_format=FileFormat.GLB,
        file_path=file_path,
        target_pipeline=TargetPipeline.PIXEL,
        strictness=StrictnessLevel.CRITICAL,
        poly_budget=10000,
        ngon_policy=NgonPolicy.TRIANGULATE,
        material_policy=MaterialPolicy.STRIP_FORCE,
        pixel_perfect_mode=True,
        reject_on=["non_manifold", "degenerate_faces", "extreme_scale"]
    )


def create_game_engine_request(file_path: str, format: FileFormat) -> IngestRequest:
    """Create a pre-configured request for game engine export."""
    return IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier=file_path,
        file_format=format,
        file_path=file_path,
        target_pipeline=TargetPipeline.GAME,
        strictness=StrictnessLevel.HIGH,
        poly_budget=50000,
        ngon_policy=NgonPolicy.TRIANGULATE,
        material_policy=MaterialPolicy.STRIP,
        reject_on=["non_manifold", "extreme_scale", "inverted_normals"]
    )


def create_ml_dataset_request(file_path: str) -> IngestRequest:
    """Create a pre-configured request for ML dataset generation."""
    return IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier=file_path,
        file_format=FileFormat.GLB,
        file_path=file_path,
        target_pipeline=TargetPipeline.ML,
        strictness=StrictnessLevel.LOW,
        poly_budget=100000,
        ngon_policy=NgonPolicy.TRIANGULATE,
        material_policy=MaterialPolicy.STRIP,
        auto_fix_enabled=True,
        reject_on=["non_manifold_unfixable"]
    )
