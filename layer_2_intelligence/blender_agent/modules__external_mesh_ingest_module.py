"""
🛡️ EXTERNAL MESH INGEST MODULE - CORE ENGINE
==============================================

Production-grade secure mesh ingestion and sanitization for MaySkull pipelines.

This module is the FRONT DOOR of the asset pipeline. It assumes ALL incoming
geometry is untrusted and applies deterministic sanitization rules to neutralize
topology corruption, scale drift, shader chaos, and metadata injection.

Author: MaySkull Pipeline Security Team
Version: 1.0.0
"""

import bpy
import bmesh
from mathutils import Vector, Matrix
import hashlib
import time
import traceback
from typing import Optional, List, Tuple, Dict, Any
from pathlib import Path

from .external_mesh_ingest_schemas import (
    IngestRequest, IngestReport, SanitizationIssue,
    GeometryStatistics, TransformInfo,
    SourceType, FileFormat, TrustClassification,
    SanitizationSeverity, IssueCategory, StrictnessLevel,
    MaterialPolicy, NgonPolicy
)


# ═══════════════════════════════════════════════════════════════════════════
# CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════

MODULE_VERSION = "1.0.0"
EPSILON = 1e-6  # Floating point tolerance


# ═══════════════════════════════════════════════════════════════════════════
# FORMAT DETECTION & IMPORT
# ═══════════════════════════════════════════════════════════════════════════

class FormatDetector:
    """Detects file format from extension and magic bytes."""
    
    MAGIC_BYTES = {
        FileFormat.FBX: [b'Kaydara FBX Binary', b'FBX'],
        FileFormat.GLB: [b'glTF'],
        FileFormat.STL: [b'solid ', b'\x00\x00\x00\x00\x00'],  # ASCII or binary STL
    }
    
    @staticmethod
    def detect(file_path: Optional[str], file_data: Optional[bytes]) -> FileFormat:
        """Detect file format from path or data."""
        # Try extension first
        if file_path:
            ext = Path(file_path).suffix.lower().lstrip('.')
            try:
                return FileFormat(ext)
            except ValueError:
                pass
        
        # Try magic bytes
        if file_data and len(file_data) > 20:
            header = file_data[:100]
            for format_type, magic_list in FormatDetector.MAGIC_BYTES.items():
                for magic in magic_list:
                    if magic in header:
                        return format_type
        
        return FileFormat.UNKNOWN


class SandboxedImporter:
    """
    Sandboxed file importer with security restrictions.
    
    All imports happen in isolated collections with no script execution.
    """
    
    @staticmethod
    def import_file(request: IngestRequest) -> Tuple[Optional[bpy.types.Object], Optional[str]]:
        """
        Import file into Blender with security restrictions.
        
        Returns:
            (imported_object, error_message)
        """
        try:
            file_path = request.file_path
            if not file_path:
                return None, "No file path provided"
            
            if not Path(file_path).exists():
                return None, f"File not found: {file_path}"
            
            # Create isolated collection
            collection_name = f"INGEST_{request.request_id[:8]}"
            collection = bpy.data.collections.new(collection_name)
            bpy.context.scene.collection.children.link(collection)
            
            # Store original objects to detect new imports
            original_objects = set(bpy.data.objects)
            
            # Import based on format
            if request.file_format == FileFormat.FBX:
                bpy.ops.import_scene.fbx(
                    filepath=file_path,
                    use_custom_normals=True,
                    use_anim=False,  # Don't import animations by default
                    ignore_leaf_bones=False
                )
            
            elif request.file_format == FileFormat.OBJ:
                bpy.ops.import_scene.obj(
                    filepath=file_path,
                    use_split_objects=False,  # Import as single object
                    use_split_groups=False
                )
            
            elif request.file_format in [FileFormat.GLTF, FileFormat.GLB]:
                bpy.ops.import_scene.gltf(
                    filepath=file_path,
                    import_pack_images=False  # Don't embed textures
                )
            
            elif request.file_format == FileFormat.STL:
                bpy.ops.import_mesh.stl(filepath=file_path)
            
            elif request.file_format == FileFormat.BLEND:
                # Restricted .blend import (no scripts)
                with bpy.data.libraries.load(file_path, link=False) as (data_from, data_to):
                    # Only import meshes, no scripts or node trees
                    data_to.objects = [obj for obj in data_from.objects if obj.type == 'MESH']
            
            else:
                return None, f"Unsupported format: {request.file_format}"
            
            # Find newly imported objects
            new_objects = set(bpy.data.objects) - original_objects
            if not new_objects:
                return None, "Import succeeded but no objects found"
            
            # Move all new objects to isolated collection
            for obj in new_objects:
                for coll in obj.users_collection:
                    coll.objects.unlink(obj)
                collection.objects.link(obj)
            
            # Select first mesh object as primary
            mesh_objects = [obj for obj in new_objects if obj.type == 'MESH']
            if not mesh_objects:
                return None, "No mesh objects found in import"
            
            primary_object = mesh_objects[0]
            return primary_object, None
        
        except Exception as e:
            return None, f"Import failed: {str(e)}"


# ═══════════════════════════════════════════════════════════════════════════
# GEOMETRY SANITIZATION
# ═══════════════════════════════════════════════════════════════════════════

class GeometrySanitizer:
    """Detects and fixes broken geometry."""
    
    def __init__(self, obj: bpy.types.Object):
        self.obj = obj
        self.issues: List[SanitizationIssue] = []
        self.fixes_applied: List[str] = []
    
    def sanitize(self, auto_fix: bool = True) -> GeometryStatistics:
        """Run all sanitization checks."""
        if self.obj.type != 'MESH':
            return GeometryStatistics()
        
        stats = GeometryStatistics()
        mesh = self.obj.data
        
        # Create BMesh for analysis
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        
        # Gather statistics
        stats.vertices = len(bm.verts)
        stats.edges = len(bm.edges)
        stats.faces = len(bm.faces)
        
        # Count polygon types
        for face in bm.faces:
            vert_count = len(face.verts)
            if vert_count == 3:
                stats.triangles += 1
            elif vert_count == 4:
                stats.quads += 1
            else:
                stats.ngons += 1
        
        # Check topology
        self._check_non_manifold(bm, stats, auto_fix)
        self._check_degenerate_faces(bm, stats, auto_fix)
        self._check_loose_geometry(bm, stats, auto_fix)
        self._check_normals(bm, stats, auto_fix)
        
        # Apply changes if fixes were made
        if self.fixes_applied:
            bm.to_mesh(mesh)
            mesh.update()
        
        bm.free()
        
        # Check materials
        stats.material_slots = len(self.obj.material_slots)
        
        # Check UV layers
        stats.uv_layers = len(mesh.uv_layers)
        
        # Check vertex colors
        if hasattr(mesh, 'vertex_colors'):
            stats.vertex_color_layers = len(mesh.vertex_colors)
        elif hasattr(mesh, 'color_attributes'):
            stats.vertex_color_layers = len(mesh.color_attributes)
        
        # Check rigging
        if self.obj.find_armature():
            stats.has_armature = True
            armature = self.obj.find_armature()
            if armature and armature.type == 'ARMATURE':
                stats.bone_count = len(armature.data.bones)
        stats.vertex_groups = len(self.obj.vertex_groups)
        
        return stats
    
    def _check_non_manifold(self, bm: bmesh.types.BMesh, stats: GeometryStatistics, auto_fix: bool):
        """Detect non-manifold edges."""
        non_manifold_edges = []
        
        for edge in bm.edges:
            if not edge.is_manifold:
                non_manifold_edges.append(edge.index)
        
        if non_manifold_edges:
            stats.non_manifold_edges = len(non_manifold_edges)
            
            issue = SanitizationIssue(
                category=IssueCategory.TOPOLOGY,
                severity=SanitizationSeverity.FAIL,
                issue_id="TOPO_001_NON_MANIFOLD",
                message=f"Found {len(non_manifold_edges)} non-manifold edges",
                affected_elements=[f"edge_{idx}" for idx in non_manifold_edges[:10]]
            )
            
            if auto_fix:
                # Try to fix with remove doubles + recalc normals
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                
                # Re-check
                still_broken = sum(1 for e in bm.edges if not e.is_manifold)
                if still_broken == 0:
                    issue.auto_fixed = True
                    issue.fix_description = "Merged close vertices and recalculated normals"
                    issue.severity = SanitizationSeverity.WARN
                    self.fixes_applied.append("Fixed non-manifold geometry")
                else:
                    issue.fix_description = f"Partial fix: {len(non_manifold_edges) - still_broken} edges fixed, {still_broken} remain"
            
            self.issues.append(issue)
    
    def _check_degenerate_faces(self, bm: bmesh.types.BMesh, stats: GeometryStatistics, auto_fix: bool):
        """Detect zero-area faces."""
        degenerate_faces = []
        
        for face in bm.faces:
            if face.calc_area() < EPSILON:
                degenerate_faces.append(face)
        
        if degenerate_faces:
            stats.degenerate_faces = len(degenerate_faces)
            
            issue = SanitizationIssue(
                category=IssueCategory.TOPOLOGY,
                severity=SanitizationSeverity.FAIL,
                issue_id="TOPO_002_DEGENERATE",
                message=f"Found {len(degenerate_faces)} zero-area faces",
                affected_elements=[f"face_{f.index}" for f in degenerate_faces[:10]]
            )
            
            if auto_fix:
                bmesh.ops.delete(bm, geom=degenerate_faces, context='FACES')
                issue.auto_fixed = True
                issue.fix_description = "Deleted zero-area faces"
                issue.severity = SanitizationSeverity.WARN
                self.fixes_applied.append(f"Deleted {len(degenerate_faces)} degenerate faces")
            
            self.issues.append(issue)
    
    def _check_loose_geometry(self, bm: bmesh.types.BMesh, stats: GeometryStatistics, auto_fix: bool):
        """Detect loose vertices and edges."""
        loose_verts = [v for v in bm.verts if not v.link_edges]
        loose_edges = [e for e in bm.edges if not e.link_faces]
        
        stats.loose_vertices = len(loose_verts)
        stats.loose_edges = len(loose_edges)
        
        if loose_verts or loose_edges:
            issue = SanitizationIssue(
                category=IssueCategory.TOPOLOGY,
                severity=SanitizationSeverity.WARN,
                issue_id="TOPO_003_LOOSE",
                message=f"Found {len(loose_verts)} loose vertices, {len(loose_edges)} loose edges"
            )
            
            if auto_fix:
                if loose_verts:
                    bmesh.ops.delete(bm, geom=loose_verts, context='VERTS')
                if loose_edges:
                    bmesh.ops.delete(bm, geom=loose_edges, context='EDGES')
                
                issue.auto_fixed = True
                issue.fix_description = "Deleted loose geometry"
                self.fixes_applied.append("Deleted loose vertices/edges")
            
            self.issues.append(issue)
    
    def _check_normals(self, bm: bmesh.types.BMesh, stats: GeometryStatistics, auto_fix: bool):
        """Check for inverted normals."""
        # Simple heuristic: if most faces point inward, likely inverted
        # This is approximate but catches obvious cases
        
        if not bm.faces:
            return
        
        # Calculate mesh center
        center = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
        
        # Check if normals point away from center
        outward_count = 0
        for face in bm.faces:
            face_to_center = center - face.calc_center_median()
            if face.normal.dot(face_to_center) < 0:
                outward_count += 1
        
        inward_ratio = 1.0 - (outward_count / len(bm.faces))
        
        if inward_ratio > 0.7:  # >70% faces pointing inward
            issue = SanitizationIssue(
                category=IssueCategory.TOPOLOGY,
                severity=SanitizationSeverity.WARN,
                issue_id="TOPO_004_INVERTED_NORMALS",
                message=f"Likely inverted normals ({inward_ratio*100:.0f}% faces pointing inward)"
            )
            
            if auto_fix:
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                issue.auto_fixed = True
                issue.fix_description = "Recalculated face normals"
                self.fixes_applied.append("Recalculated normals (likely inverted)")
            
            self.issues.append(issue)


# ═══════════════════════════════════════════════════════════════════════════
# TRANSFORM NORMALIZATION
# ═══════════════════════════════════════════════════════════════════════════

class TransformNormalizer:
    """Normalizes object transforms to pipeline standards."""
    
    def __init__(self, obj: bpy.types.Object):
        self.obj = obj
        self.transform_info = TransformInfo()
    
    def normalize(self, request: IngestRequest) -> TransformInfo:
        """Apply transform normalization."""
        # Record original transforms
        self.transform_info.original_scale = tuple(self.obj.scale)
        self.transform_info.original_rotation = tuple(self.obj.rotation_euler)
        self.transform_info.original_location = tuple(self.obj.location)
        
        # Apply all transforms (bake into mesh)
        if self.obj.type == 'MESH':
            # Check if transforms need applying
            has_transform = (
                self.obj.scale != Vector((1, 1, 1)) or
                self.obj.rotation_euler != Vector((0, 0, 0)) or
                self.obj.location != Vector((0, 0, 0))
            )
            
            if has_transform:
                bpy.ops.object.select_all(action='DESELECT')
                self.obj.select_set(True)
                bpy.context.view_layer.objects.active = self.obj
                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
                self.transform_info.scale_normalized = True
                self.transform_info.rotation_applied = True
        
        # Reset origin to geometry center
        bpy.ops.object.select_all(action='DESELECT')
        self.obj.select_set(True)
        bpy.context.view_layer.objects.active = self.obj
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
        self.transform_info.origin_reset = True
        
        # Normalize scale to target range (1.0-2.0 meters)
        if request.normalize_scale and self.obj.type == 'MESH':
            self._normalize_scale()
        
        # Center to world origin
        self.obj.location = (0, 0, 0)
        
        # Record final transforms
        self.transform_info.final_scale = tuple(self.obj.scale)
        self.transform_info.final_rotation = tuple(self.obj.rotation_euler)
        self.transform_info.final_location = tuple(self.obj.location)
        
        return self.transform_info
    
    def _normalize_scale(self):
        """Scale object to fit in 1.0-2.0 meter range."""
        if not self.obj.data or not self.obj.data.vertices:
            return
        
        # Calculate bounding box in world space
        bbox = [self.obj.matrix_world @ Vector(corner) for corner in self.obj.bound_box]
        min_co = Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
        max_co = Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
        dimensions = max_co - min_co
        
        # Find longest dimension
        max_dimension = max(dimensions)
        
        if max_dimension < EPSILON:
            return  # Avoid division by zero
        
        # Target: longest dimension should be ~1.5 meters
        target_size = 1.5
        scale_factor = target_size / max_dimension
        
        # Apply scale if needed (allow 10% tolerance)
        if abs(scale_factor - 1.0) > 0.1:
            self.obj.scale *= scale_factor
            bpy.ops.object.transform_apply(scale=True)
            self.transform_info.scale_normalized = True


# ═══════════════════════════════════════════════════════════════════════════
# MATERIAL HANDLING
# ═══════════════════════════════════════════════════════════════════════════

class MaterialStripper:
    """Strips or validates materials based on policy."""
    
    @staticmethod
    def process(obj: bpy.types.Object, policy: MaterialPolicy) -> List[str]:
        """
        Process materials according to policy.
        
        Returns list of stripped material names.
        """
        stripped = []
        
        if policy in [MaterialPolicy.STRIP, MaterialPolicy.STRIP_FORCE]:
            # Remove all materials
            original_count = len(obj.material_slots)
            obj.data.materials.clear()
            
            if original_count > 0:
                stripped.append(f"Stripped {original_count} materials")
                
                # Assign default gray material
                default_mat = MaterialStripper._get_default_material()
                obj.data.materials.append(default_mat)
        
        elif policy == MaterialPolicy.VALIDATE_PATHS:
            # Check texture paths are valid
            for slot in obj.material_slots:
                if slot.material and slot.material.node_tree:
                    for node in slot.material.node_tree.nodes:
                        if node.type == 'TEX_IMAGE' and node.image:
                            if not Path(node.image.filepath).exists():
                                stripped.append(f"Invalid texture path: {node.image.filepath}")
        
        return stripped
    
    @staticmethod
    def _get_default_material() -> bpy.types.Material:
        """Get or create default clay material."""
        mat_name = "DefaultClay_Ingested"
        
        if mat_name in bpy.data.materials:
            return bpy.data.materials[mat_name]
        
        mat = bpy.data.materials.new(name=mat_name)
        mat.use_nodes = True
        
        # Set to neutral gray
        if mat.node_tree:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs['Base Color'].default_value = (0.5, 0.5, 0.5, 1.0)
                bsdf.inputs['Roughness'].default_value = 0.8
        
        return mat


# ═══════════════════════════════════════════════════════════════════════════
# TRUST CLASSIFICATION
# ═══════════════════════════════════════════════════════════════════════════

class TrustClassifier:
    """Classifies asset trust level based on sanitization results."""
    
    @staticmethod
    def classify(issues: List[SanitizationIssue], stats: GeometryStatistics, 
                 request: IngestRequest) -> Tuple[TrustClassification, int, Optional[str]]:
        """
        Classify asset trust level.
        
        Returns:
            (classification, risk_score, rejection_reason)
        """
        risk_score = 0
        rejection_reason = None
        
        # Calculate risk score
        for issue in issues:
            if issue.severity == SanitizationSeverity.FAIL and not issue.auto_fixed:
                risk_score += 10
            elif issue.severity == SanitizationSeverity.WARN:
                risk_score += 3
            elif issue.severity == SanitizationSeverity.INFO:
                risk_score += 0
        
        # Check poly budget
        if stats.faces > request.poly_budget:
            risk_score += 15
            rejection_reason = f"Poly count {stats.faces} exceeds budget {request.poly_budget}"
        
        # Check for blocking issues based on reject_on list
        for issue in issues:
            if issue.severity == SanitizationSeverity.FAIL and not issue.auto_fixed:
                # Check if this issue type should block
                issue_type = issue.issue_id.split('_')[2].lower()  # Extract type from ID
                if issue_type in [r.lower() for r in request.reject_on]:
                    rejection_reason = issue.message
                    risk_score = max(risk_score, 51)  # Force rejection
        
        # Cap risk score at 100
        risk_score = min(risk_score, 100)
        
        # Classify based on risk score
        if risk_score <= 20:
            classification = TrustClassification.TRUSTED
        elif risk_score <= 50:
            classification = TrustClassification.CONDITIONALLY_TRUSTED
        else:
            classification = TrustClassification.REJECTED
        
        return classification, risk_score, rejection_reason


# ═══════════════════════════════════════════════════════════════════════════
# ASSET FINGERPRINTING
# ═══════════════════════════════════════════════════════════════════════════

class AssetFingerprinter:
    """Generates unique fingerprint hash for assets."""
    
    @staticmethod
    def generate(obj: bpy.types.Object) -> str:
        """Generate SHA256 fingerprint from mesh data."""
        if obj.type != 'MESH' or not obj.data:
            return ""
        
        mesh = obj.data
        
        # Collect data for hashing
        hash_input = []
        
        # Vertex positions (rounded to 6 decimals for consistency)
        for vert in mesh.vertices:
            hash_input.append(f"{vert.co.x:.6f},{vert.co.y:.6f},{vert.co.z:.6f}")
        
        # Face indices
        for poly in mesh.polygons:
            hash_input.append(','.join(str(v) for v in poly.vertices))
        
        # Vertex and face counts
        hash_input.append(f"v{len(mesh.vertices)}f{len(mesh.polygons)}")
        
        # Bone names if rigged
        if obj.find_armature():
            armature = obj.find_armature()
            if armature and armature.type == 'ARMATURE':
                bone_names = sorted([bone.name for bone in armature.data.bones])
                hash_input.extend(bone_names)
        
        # Generate hash
        hash_string = '|'.join(hash_input)
        fingerprint = hashlib.sha256(hash_string.encode('utf-8')).hexdigest()
        
        return f"sha256:{fingerprint[:16]}"  # Truncate for readability


# ═══════════════════════════════════════════════════════════════════════════
# MAIN MODULE
# ═══════════════════════════════════════════════════════════════════════════

class ExternalMeshIngestModule:
    """
    Main ingestion module - the FRONT DOOR of the asset pipeline.
    
    This module transforms untrusted external 3D assets into clean,
    pipeline-compliant Blender objects.
    """
    
    @staticmethod
    def ingest(request: IngestRequest) -> IngestReport:
        """
        Ingest and sanitize an external mesh.
        
        This is the main entry point for all external asset ingestion.
        """
        start_time = time.time()
        report = IngestReport(
            request_id=request.request_id,
            source_type=request.source_type,
            source_identifier=request.source_identifier,
            file_format=request.file_format,
            sanitization_profile=request.target_pipeline.value.upper(),
            module_version=MODULE_VERSION,
            blender_version=bpy.app.version_string
        )
        
        try:
            # ─── STAGE 1: Format Detection ───
            if request.file_format == FileFormat.UNKNOWN:
                detected_format = FormatDetector.detect(request.file_path, request.file_data)
                if detected_format == FileFormat.UNKNOWN:
                    report.trust_classification = TrustClassification.REJECTED
                    report.rejection_reason = "Unknown file format"
                    report.pipeline_ready = False
                    return report
                request.file_format = detected_format
                report.file_format = detected_format
            
            # ─── STAGE 2: Sandboxed Import ───
            imported_obj, import_error = SandboxedImporter.import_file(request)
            
            if import_error or not imported_obj:
                report.trust_classification = TrustClassification.REJECTED
                report.rejection_reason = import_error or "Import failed"
                report.pipeline_ready = False
                return report
            
            report.blender_object_name = imported_obj.name
            
            # Get file size
            if request.file_path:
                report.file_size_bytes = Path(request.file_path).stat().st_size
            
            # ─── STAGE 3: Transform Normalization ───
            normalizer = TransformNormalizer(imported_obj)
            report.transform_info = normalizer.normalize(request)
            
            if report.transform_info.scale_normalized:
                report.fixes_applied.append("Normalized scale to 1.0-2.0m range")
            if report.transform_info.rotation_applied:
                report.fixes_applied.append("Applied rotation transforms")
            if report.transform_info.origin_reset:
                report.fixes_applied.append("Reset origin to geometry center")
            
            # ─── STAGE 4: Geometry Sanitization ───
            sanitizer = GeometrySanitizer(imported_obj)
            report.geometry_stats = sanitizer.sanitize(auto_fix=request.auto_fix_enabled)
            report.issues_detected.extend(sanitizer.issues)
            report.fixes_applied.extend(sanitizer.fixes_applied)
            
            # ─── STAGE 5: Material Handling ───
            stripped_materials = MaterialStripper.process(imported_obj, request.material_policy)
            report.fixes_applied.extend(stripped_materials)
            report.geometry_stats.materials_stripped = len(stripped_materials)
            
            # ─── STAGE 6: Trust Classification ───
            classification, risk_score, rejection_reason = TrustClassifier.classify(
                report.issues_detected,
                report.geometry_stats,
                request
            )
            
            report.trust_classification = classification
            report.risk_score = risk_score
            report.rejection_reason = rejection_reason
            report.pipeline_ready = (classification != TrustClassification.REJECTED)
            
            # ─── STAGE 7: Fingerprinting ───
            report.asset_fingerprint = AssetFingerprinter.generate(imported_obj)
            
            # ─── STAGE 8: Performance Metrics ───
            report.ingest_time_seconds = time.time() - start_time
            
            # Calculate poly budget usage
            if request.poly_budget > 0:
                report.geometry_stats.poly_budget_used = min(
                    report.geometry_stats.faces / request.poly_budget,
                    1.0
                )
            
        except Exception as e:
            # Catastrophic failure
            report.trust_classification = TrustClassification.REJECTED
            report.rejection_reason = f"Ingest exception: {str(e)}"
            report.pipeline_ready = False
            
            # Log traceback for debugging
            print(f"[ExternalMeshIngest] CRITICAL ERROR: {traceback.format_exc()}")
        
        return report
    
    @staticmethod
    def ingest_batch(requests: List[IngestRequest]) -> List[IngestReport]:
        """Ingest multiple assets in batch."""
        reports = []
        for request in requests:
            report = ExternalMeshIngestModule.ingest(request)
            reports.append(report)
        return reports


# ═══════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def ingest_for_pixelsynth(file_path: str) -> IngestReport:
    """Quick function: Ingest asset for PixelSynth pipeline."""
    from .external_mesh_ingest_schemas import create_pixelsynth_request
    request = create_pixelsynth_request(file_path)
    return ExternalMeshIngestModule.ingest(request)


def ingest_for_game_engine(file_path: str, format: FileFormat = FileFormat.GLB) -> IngestReport:
    """Quick function: Ingest asset for game engine export."""
    from .external_mesh_ingest_schemas import create_game_engine_request
    request = create_game_engine_request(file_path, format)
    return ExternalMeshIngestModule.ingest(request)


def ingest_for_ml_dataset(file_path: str) -> IngestReport:
    """Quick function: Ingest asset for ML dataset generation."""
    from .external_mesh_ingest_schemas import create_ml_dataset_request
    request = create_ml_dataset_request(file_path)
    return ExternalMeshIngestModule.ingest(request)
