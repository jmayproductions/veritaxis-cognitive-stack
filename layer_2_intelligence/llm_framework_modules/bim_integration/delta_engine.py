"""
BIM Integration - Delta Engine

Detects changes between BIM model versions:
- Geometry modifications
- Object additions/deletions
- Property changes
- Status updates

Triggers re-sync when significant changes detected.
"""

from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field

from core.intelligence.llm_logic.bim_integration.core import (
    BIMObject,
    BIMModel,
    BIMObjectType,
    SpatialCoordinate
)


class ChangeType(Enum):
    """Types of BIM model changes"""
    OBJECT_ADDED = "object_added"
    OBJECT_REMOVED = "object_removed"
    OBJECT_MOVED = "object_moved"
    OBJECT_MODIFIED = "object_modified"
    PROPERTY_CHANGED = "property_changed"
    STATUS_CHANGED = "status_changed"
    PHASE_CHANGED = "phase_changed"


@dataclass
class BIMChange:
    """Detected change in BIM model"""
    change_id: str
    change_type: ChangeType
    object_id: str
    object_type: BIMObjectType
    timestamp: datetime
    old_value: Optional[Any] = None
    new_value: Optional[Any] = None
    details: Dict[str, Any] = field(default_factory=dict)
    requires_resync: bool = False


@dataclass
class DeltaReport:
    """Report of changes between BIM versions"""
    report_id: str
    old_version: str
    new_version: str
    timestamp: datetime
    changes: List[BIMChange]
    summary: Dict[str, int]  # change_type -> count
    requires_resync: bool


class BIMDeltaEngine:
    """
    Detects and reports changes between BIM model versions
    
    Features:
    - Object-level change detection
    - Geometry comparison with tolerance
    - Property diff analysis
    - Re-sync triggering
    - Change impact assessment
    
    From aidev.md:
    - Triggers resync if: object modified, status changed
    - Compares last BIM pull with current
    - Geometry change detection
    """
    
    def __init__(
        self,
        position_tolerance_meters: float = 0.01,
        property_change_threshold: float = 0.05
    ):
        self.position_tolerance = position_tolerance_meters
        self.property_threshold = property_change_threshold
        
        # Change tracking
        self._change_history: List[DeltaReport] = []
        self._change_id_counter = 0
    
    def compare_models(
        self,
        old_model: BIMModel,
        new_model: BIMModel
    ) -> DeltaReport:
        """
        Compare two BIM models and detect changes
        
        Args:
            old_model: Previous BIM model version
            new_model: Current BIM model version
        
        Returns:
            Delta report with all detected changes
        """
        changes = []
        
        old_objects = set(old_model.objects.keys())
        new_objects = set(new_model.objects.keys())
        
        # Detect added objects
        added = new_objects - old_objects
        for obj_id in added:
            changes.append(self._create_change(
                ChangeType.OBJECT_ADDED,
                obj_id,
                new_model.objects[obj_id].object_type,
                new_value=new_model.objects[obj_id],
                requires_resync=True
            ))
        
        # Detect removed objects
        removed = old_objects - new_objects
        for obj_id in removed:
            changes.append(self._create_change(
                ChangeType.OBJECT_REMOVED,
                obj_id,
                old_model.objects[obj_id].object_type,
                old_value=old_model.objects[obj_id],
                requires_resync=True
            ))
        
        # Detect modified objects
        common = old_objects & new_objects
        for obj_id in common:
            old_obj = old_model.objects[obj_id]
            new_obj = new_model.objects[obj_id]
            
            object_changes = self._compare_objects(old_obj, new_obj)
            changes.extend(object_changes)
        
        # Create summary
        summary = {}
        for change in changes:
            change_type_key = change.change_type.value
            summary[change_type_key] = summary.get(change_type_key, 0) + 1
        
        # Determine if resync required
        requires_resync = any(change.requires_resync for change in changes)
        
        # Create report
        report = DeltaReport(
            report_id=f"delta_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            old_version=old_model.version,
            new_version=new_model.version,
            timestamp=datetime.now(),
            changes=changes,
            summary=summary,
            requires_resync=requires_resync
        )
        
        self._change_history.append(report)
        
        return report
    
    def _compare_objects(
        self,
        old_obj: BIMObject,
        new_obj: BIMObject
    ) -> List[BIMChange]:
        """
        Compare two versions of same object
        
        Args:
            old_obj: Previous object version
            new_obj: Current object version
        
        Returns:
            List of detected changes
        """
        changes = []
        
        # Check for position change
        try:
            distance = old_obj.location.distance_to(new_obj.location)
            if distance > self.position_tolerance:
                changes.append(self._create_change(
                    ChangeType.OBJECT_MOVED,
                    old_obj.object_id,
                    old_obj.object_type,
                    old_value=old_obj.location,
                    new_value=new_obj.location,
                    details={'distance_moved': distance},
                    requires_resync=True
                ))
        except ValueError:
            # Unit mismatch, can't compare
            pass
        
        # Check for phase change
        if old_obj.phase != new_obj.phase:
            changes.append(self._create_change(
                ChangeType.PHASE_CHANGED,
                old_obj.object_id,
                old_obj.object_type,
                old_value=old_obj.phase.value if old_obj.phase else None,
                new_value=new_obj.phase.value if new_obj.phase else None,
                requires_resync=True  # Phase changes trigger resync
            ))
        
        # Check for property changes
        property_changes = self._compare_properties(
            old_obj.properties,
            new_obj.properties
        )
        
        for prop_name, (old_val, new_val) in property_changes.items():
            changes.append(self._create_change(
                ChangeType.PROPERTY_CHANGED,
                old_obj.object_id,
                old_obj.object_type,
                old_value=old_val,
                new_value=new_val,
                details={'property_name': prop_name},
                requires_resync=self._is_significant_property(prop_name)
            ))
        
        # Check for metadata status changes
        old_status = old_obj.metadata.get('status')
        new_status = new_obj.metadata.get('status')
        if old_status != new_status:
            changes.append(self._create_change(
                ChangeType.STATUS_CHANGED,
                old_obj.object_id,
                old_obj.object_type,
                old_value=old_status,
                new_value=new_status,
                requires_resync=True  # Status changes trigger resync
            ))
        
        return changes
    
    def _compare_properties(
        self,
        old_props: Dict[str, Any],
        new_props: Dict[str, Any]
    ) -> Dict[str, Tuple[Any, Any]]:
        """
        Compare property dictionaries
        
        Args:
            old_props: Previous properties
            new_props: Current properties
        
        Returns:
            Dictionary of property_name -> (old_value, new_value) for changed properties
        """
        changes = {}
        
        all_keys = set(old_props.keys()) | set(new_props.keys())
        
        for key in all_keys:
            old_val = old_props.get(key)
            new_val = new_props.get(key)
            
            if old_val != new_val:
                # For numeric values, check if change exceeds threshold
                if isinstance(old_val, (int, float)) and isinstance(new_val, (int, float)):
                    if old_val == 0:
                        # Avoid division by zero
                        if abs(new_val) > self.property_threshold:
                            changes[key] = (old_val, new_val)
                    else:
                        relative_change = abs((new_val - old_val) / old_val)
                        if relative_change > self.property_threshold:
                            changes[key] = (old_val, new_val)
                else:
                    # Non-numeric or None values
                    changes[key] = (old_val, new_val)
        
        return changes
    
    def _is_significant_property(self, property_name: str) -> bool:
        """
        Determine if property change requires resync
        
        Args:
            property_name: Name of changed property
        
        Returns:
            True if property change is significant
        """
        # Significant properties that trigger resync
        significant = {
            'status',
            'phase',
            'loadBearing',
            'structural',
            'fireRating',
            'material'
        }
        
        return property_name.lower() in significant
    
    def _create_change(
        self,
        change_type: ChangeType,
        object_id: str,
        object_type: BIMObjectType,
        old_value: Any = None,
        new_value: Any = None,
        details: Optional[Dict[str, Any]] = None,
        requires_resync: bool = False
    ) -> BIMChange:
        """Create a BIMChange record"""
        self._change_id_counter += 1
        
        return BIMChange(
            change_id=f"change_{self._change_id_counter:06d}",
            change_type=change_type,
            object_id=object_id,
            object_type=object_type,
            timestamp=datetime.now(),
            old_value=old_value,
            new_value=new_value,
            details=details or {},
            requires_resync=requires_resync
        )
    
    def get_changes_for_object(
        self,
        object_id: str,
        since: Optional[datetime] = None
    ) -> List[BIMChange]:
        """
        Get all changes for a specific object
        
        Args:
            object_id: BIM object ID
            since: Optional cutoff time
        
        Returns:
            List of changes for object
        """
        changes = []
        
        for report in self._change_history:
            if since and report.timestamp < since:
                continue
            
            for change in report.changes:
                if change.object_id == object_id:
                    changes.append(change)
        
        return changes
    
    def get_latest_report(self) -> Optional[DeltaReport]:
        """Get most recent delta report"""
        return self._change_history[-1] if self._change_history else None
    
    def should_trigger_resync(
        self,
        report: DeltaReport,
        critical_object_ids: Optional[Set[str]] = None
    ) -> bool:
        """
        Determine if changes warrant full resync
        
        Args:
            report: Delta report to evaluate
            critical_object_ids: Optional set of critical object IDs
        
        Returns:
            True if resync should be triggered
        """
        if report.requires_resync:
            return True
        
        # Check if critical objects affected
        if critical_object_ids:
            affected_critical = any(
                change.object_id in critical_object_ids
                for change in report.changes
            )
            if affected_critical:
                return True
        
        # Check change volume
        total_changes = len(report.changes)
        if total_changes > 50:  # Threshold for bulk changes
            return True
        
        return False
