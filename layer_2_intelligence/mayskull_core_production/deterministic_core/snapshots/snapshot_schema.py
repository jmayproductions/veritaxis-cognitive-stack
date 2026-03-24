# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Snapshot Schema
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type
from enum import Enum


class SnapshotFieldType(str, Enum):
    """Snapshot field types."""
    STATE = "state"
    CONFIG = "config"
    METADATA = "metadata"
    BINARY = "binary"
    REFERENCE = "reference"


@dataclass
class SnapshotField:
    """Snapshot field definition."""
    name: str
    field_type: SnapshotFieldType
    required: bool = False
    compressed: bool = False
    encrypted: bool = False
    description: str = ""


@dataclass
class SnapshotSchema:
    """
    Schema for snapshot structure.
    
    Defines:
    - Required components
    - Field types
    - Compression settings
    - Validation rules
    """
    
    name: str
    version: str
    fields: Dict[str, SnapshotField] = field(default_factory=dict)
    
    def add_field(
        self,
        name: str,
        field_type: SnapshotFieldType,
        required: bool = False,
        compressed: bool = False,
        description: str = "",
    ) -> SnapshotField:
        """Add a field to schema."""
        snapshot_field = SnapshotField(
            name=name,
            field_type=field_type,
            required=required,
            compressed=compressed,
            description=description,
        )
        self.fields[name] = snapshot_field
        return snapshot_field
    
    def validate(self, data: Dict[str, Any]) -> List[str]:
        """Validate snapshot against schema."""
        errors = []
        
        for field_name, snapshot_field in self.fields.items():
            if snapshot_field.required and field_name not in data:
                errors.append(f"Missing required field: {field_name}")
        
        return errors
    
    def get_required_fields(self) -> List[str]:
        """Get list of required field names."""
        return [f.name for f in self.fields.values() if f.required]
    
    def get_compressed_fields(self) -> List[str]:
        """Get list of compressed field names."""
        return [f.name for f in self.fields.values() if f.compressed]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "version": self.version,
            "fields": {
                name: {
                    "type": f.field_type.value,
                    "required": f.required,
                    "compressed": f.compressed,
                    "description": f.description,
                }
                for name, f in self.fields.items()
            },
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SnapshotSchema:
        """Create from dictionary."""
        schema = cls(name=data["name"], version=data["version"])
        for name, field_data in data.get("fields", {}).items():
            schema.add_field(
                name=name,
                field_type=SnapshotFieldType(field_data["type"]),
                required=field_data.get("required", False),
                compressed=field_data.get("compressed", False),
                description=field_data.get("description", ""),
            )
        return schema


def create_default_snapshot_schema() -> SnapshotSchema:
    """Create default snapshot schema."""
    schema = SnapshotSchema(name="default", version="1.0.0")
    schema.add_field("input_state", SnapshotFieldType.STATE, required=True)
    schema.add_field("agents_state", SnapshotFieldType.STATE, required=True)
    schema.add_field("memory_state", SnapshotFieldType.STATE, compressed=True)
    schema.add_field("tools_state", SnapshotFieldType.STATE)
    schema.add_field("model_state", SnapshotFieldType.CONFIG)
    schema.add_field("pipeline_state", SnapshotFieldType.STATE)
    schema.add_field("execution_state", SnapshotFieldType.STATE)
    schema.add_field("metadata", SnapshotFieldType.METADATA)
    return schema
