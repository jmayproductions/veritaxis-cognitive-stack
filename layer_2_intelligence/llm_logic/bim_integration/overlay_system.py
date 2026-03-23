"""
BIM Integration - Visual Overlay System

Visual overlay system for defect mapping on BIM models.
Generates color-coded visual representations of QA data on BIM geometry.
"""

from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime

from core.intelligence.llm_logic.bim_integration.core import (
    BIMObject,
    QABinding,
    SpatialCoordinate
)


class OverlayStatus(Enum):
    """QA detection status for visualization"""
    NEW = "new"  # Newly detected
    PENDING = "pending"  # Under review
    IN_PROGRESS = "in_progress"  # Being addressed
    RESOLVED = "resolved"  # Fixed
    VERIFIED = "verified"  # Verified fixed
    CLOSED = "closed"  # Closed out


class VisualizationFormat(Enum):
    """Output formats for overlay visualization"""
    GEOJSON = "geojson"  # GeoJSON with coordinates
    IFC_ANNOTATED = "ifc_annotated"  # IFC with annotations
    SVG = "svg"  # SVG visualization
    JSON = "json"  # Simple JSON format


@dataclass
class OverlayAnnotation:
    """Visual annotation for BIM overlay"""
    annotation_id: str
    binding: QABinding
    status: OverlayStatus
    color: str  # Hex color code
    label: str
    description: str
    created_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class BIMOverlaySystem:
    """
    Visual overlay system for QA data on BIM models
    
    Features:
    - Color-coded status visualization
    - Multiple output formats (GeoJSON, IFC, SVG)
    - Annotation management
    - Spatial clustering for readability
    
    From aidev.md:
    - Field defects visually overlaid on BIM via IFC-linked viewer
    - Color-coded by status: new, pending, resolved
    - BIM overlay logs (GeoJSON + IFC-annotated snapshots)
    """
    
    def __init__(self):
        # Status color scheme
        self._status_colors = {
            OverlayStatus.NEW: "#FF0000",  # Red
            OverlayStatus.PENDING: "#FFA500",  # Orange
            OverlayStatus.IN_PROGRESS: "#FFFF00",  # Yellow
            OverlayStatus.RESOLVED: "#00FF00",  # Green
            OverlayStatus.VERIFIED: "#0000FF",  # Blue
            OverlayStatus.CLOSED: "#808080",  # Gray
        }
        
        self._annotations: Dict[str, OverlayAnnotation] = {}
    
    def create_annotation(
        self,
        binding: QABinding,
        status: OverlayStatus,
        label: str,
        description: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> OverlayAnnotation:
        """
        Create visual annotation for QA binding
        
        Args:
            binding: QA-BIM binding
            status: Current status
            label: Short label
            description: Full description
            metadata: Additional metadata
        
        Returns:
            Created annotation
        """
        annotation = OverlayAnnotation(
            annotation_id=f"annot_{binding.binding_id}",
            binding=binding,
            status=status,
            color=self._status_colors[status],
            label=label,
            description=description,
            created_at=datetime.now(),
            metadata=metadata or {}
        )
        
        self._annotations[annotation.annotation_id] = annotation
        
        return annotation
    
    def update_annotation_status(
        self,
        annotation_id: str,
        new_status: OverlayStatus
    ) -> OverlayAnnotation:
        """Update annotation status and color"""
        annotation = self._annotations.get(annotation_id)
        if not annotation:
            raise ValueError(f"Annotation {annotation_id} not found")
        
        annotation.status = new_status
        annotation.color = self._status_colors[new_status]
        
        return annotation
    
    def export_geojson(
        self,
        annotations: Optional[List[OverlayAnnotation]] = None
    ) -> Dict[str, Any]:
        """
        Export annotations as GeoJSON
        
        Args:
            annotations: Specific annotations to export (all if None)
        
        Returns:
            GeoJSON FeatureCollection
        """
        if annotations is None:
            annotations = list(self._annotations.values())
        
        features = []
        
        for annotation in annotations:
            loc = annotation.binding.detection_location
            
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [loc.x, loc.y, loc.z]
                },
                "properties": {
                    "id": annotation.annotation_id,
                    "qa_detection_id": annotation.binding.qa_detection_id,
                    "bim_object_id": annotation.binding.bim_object_id,
                    "status": annotation.status.value,
                    "color": annotation.color,
                    "label": annotation.label,
                    "description": annotation.description,
                    "confidence": annotation.binding.confidence,
                    "created_at": annotation.created_at.isoformat(),
                    **annotation.metadata
                }
            }
            
            features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features,
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "count": len(features)
            }
        }
    
    def export_for_ifc_viewer(
        self,
        annotations: Optional[List[OverlayAnnotation]] = None
    ) -> List[Dict[str, Any]]:
        """
        Export annotations for IFC viewer integration
        
        Args:
            annotations: Specific annotations to export
        
        Returns:
            List of annotation objects for IFC viewer
        """
        if annotations is None:
            annotations = list(self._annotations.values())
        
        viewer_annotations = []
        
        for annotation in annotations:
            loc = annotation.binding.detection_location
            
            viewer_annot = {
                "id": annotation.annotation_id,
                "bimObjectId": annotation.binding.bim_object_id,
                "position": {
                    "x": loc.x,
                    "y": loc.y,
                    "z": loc.z
                },
                "color": annotation.color,
                "label": annotation.label,
                "description": annotation.description,
                "status": annotation.status.value,
                "metadata": annotation.metadata
            }
            
            viewer_annotations.append(viewer_annot)
        
        return viewer_annotations
    
    def filter_by_status(
        self,
        status: OverlayStatus
    ) -> List[OverlayAnnotation]:
        """Get annotations by status"""
        return [
            annot for annot in self._annotations.values()
            if annot.status == status
        ]
    
    def get_status_summary(self) -> Dict[str, int]:
        """Get count of annotations by status"""
        summary = {status.value: 0 for status in OverlayStatus}
        
        for annotation in self._annotations.values():
            summary[annotation.status.value] += 1
        
        return summary
