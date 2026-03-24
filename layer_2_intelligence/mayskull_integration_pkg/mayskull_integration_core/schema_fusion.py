"""
MaySkull Schema Fusion v1.0.0

Schema unification layer for canonical schemas,
shared data contracts, and schema translation.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple, Callable, Type
from uuid import UUID, uuid4
from dataclasses import dataclass, field, fields, is_dataclass
import threading
import json
import hashlib
import inspect

from .schemas import (
    SchemaDefinition, SchemaMapping, SchemaVersion,
    FusionState, FusionResult, CompatibilityMode
)


class SchemaFusionEngine:
    """
    MaySkull Schema Fusion Engine
    
    Provides:
    - Canonical schema registry
    - Shared data contracts
    - Versioned schemas
    - Backward compatibility mapping
    - Schema translation layer
    """
    
    def __init__(self):
        self._schemas: Dict[UUID, SchemaDefinition] = {}
        self._mappings: Dict[UUID, SchemaMapping] = {}
        self._name_index: Dict[str, UUID] = {}  # qualified_name -> schema_id
        self._version_index: Dict[str, Dict[str, UUID]] = {}  # name -> version -> schema_id
        self._compatibility_matrix: Dict[Tuple[UUID, UUID], bool] = {}
        self._transformers: Dict[str, Callable] = {}
        self._lock = threading.RLock()
    
    # =========================================================================
    # SCHEMA REGISTRATION
    # =========================================================================
    
    def register_schema(
        self,
        name: str,
        version: str,
        namespace: str = "mayskull",
        fields: Optional[Dict[str, Dict[str, Any]]] = None,
        required: Optional[List[str]] = None,
        constraints: Optional[Dict[str, Any]] = None,
        extends: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> SchemaDefinition:
        """Register a new schema"""
        with self._lock:
            schema = SchemaDefinition(
                schema_id=uuid4(),
                name=name,
                version=version,
                namespace=namespace,
                fields=fields or {},
                required=required or [],
                constraints=constraints or {},
                extends=extends,
                metadata=metadata or {}
            )
            
            self._schemas[schema.schema_id] = schema
            
            qualified_name = f"{namespace}.{name}"
            self._name_index[qualified_name] = schema.schema_id
            
            if qualified_name not in self._version_index:
                self._version_index[qualified_name] = {}
            self._version_index[qualified_name][version] = schema.schema_id
            
            return schema
    
    def register_from_dataclass(
        self,
        dataclass_type: Type,
        namespace: str = "mayskull",
        version: str = "1.0.0"
    ) -> SchemaDefinition:
        """Register schema from a dataclass"""
        if not is_dataclass(dataclass_type):
            raise ValueError(f"{dataclass_type} is not a dataclass")
        
        schema_fields = {}
        required = []
        
        for f in fields(dataclass_type):
            field_type = str(f.type)
            has_default = f.default is not f.default_factory
            
            schema_fields[f.name] = {
                "type": field_type,
                "nullable": "Optional" in field_type,
                "default": f.default if has_default else None
            }
            
            if not has_default and "Optional" not in field_type:
                required.append(f.name)
        
        return self.register_schema(
            name=dataclass_type.__name__,
            version=version,
            namespace=namespace,
            fields=schema_fields,
            required=required,
            metadata={"source": "dataclass", "module": dataclass_type.__module__}
        )
    
    def register_from_dict(
        self,
        name: str,
        sample_data: Dict[str, Any],
        namespace: str = "mayskull",
        version: str = "1.0.0"
    ) -> SchemaDefinition:
        """Infer and register schema from sample data"""
        schema_fields = {}
        
        for key, value in sample_data.items():
            schema_fields[key] = {
                "type": type(value).__name__,
                "nullable": value is None,
                "sample": str(value)[:100] if value is not None else None
            }
        
        return self.register_schema(
            name=name,
            version=version,
            namespace=namespace,
            fields=schema_fields,
            required=list(sample_data.keys()),
            metadata={"source": "inference"}
        )
    
    # =========================================================================
    # SCHEMA LOOKUP
    # =========================================================================
    
    def get_schema(self, schema_id: UUID) -> Optional[SchemaDefinition]:
        """Get schema by ID"""
        return self._schemas.get(schema_id)
    
    def get_schema_by_name(
        self,
        name: str,
        namespace: str = "mayskull",
        version: Optional[str] = None
    ) -> Optional[SchemaDefinition]:
        """Get schema by name and optional version"""
        qualified_name = f"{namespace}.{name}"
        
        if version:
            versions = self._version_index.get(qualified_name, {})
            schema_id = versions.get(version)
        else:
            schema_id = self._name_index.get(qualified_name)
        
        if schema_id:
            return self._schemas.get(schema_id)
        return None
    
    def get_all_versions(self, name: str, namespace: str = "mayskull") -> List[SchemaDefinition]:
        """Get all versions of a schema"""
        qualified_name = f"{namespace}.{name}"
        versions = self._version_index.get(qualified_name, {})
        return [self._schemas[sid] for sid in versions.values() if sid in self._schemas]
    
    def list_schemas(self, namespace: Optional[str] = None) -> List[SchemaDefinition]:
        """List all schemas, optionally filtered by namespace"""
        if namespace:
            return [s for s in self._schemas.values() if s.namespace == namespace]
        return list(self._schemas.values())
    
    # =========================================================================
    # SCHEMA MAPPING
    # =========================================================================
    
    def create_mapping(
        self,
        source_schema_id: UUID,
        target_schema_id: UUID,
        field_mappings: Dict[str, str],
        transformations: Optional[Dict[str, Callable]] = None,
        defaults: Optional[Dict[str, Any]] = None,
        bidirectional: bool = False,
        metadata: Optional[Dict[str, Any]] = None
    ) -> SchemaMapping:
        """Create a mapping between schemas"""
        with self._lock:
            mapping = SchemaMapping(
                mapping_id=uuid4(),
                source_schema=source_schema_id,
                target_schema=target_schema_id,
                field_mappings=field_mappings,
                transformations=transformations or {},
                defaults=defaults or {},
                bidirectional=bidirectional,
                metadata=metadata or {}
            )
            
            self._mappings[mapping.mapping_id] = mapping
            return mapping
    
    def auto_map_schemas(
        self,
        source_schema_id: UUID,
        target_schema_id: UUID,
        match_threshold: float = 0.8
    ) -> Optional[SchemaMapping]:
        """Automatically create mapping between schemas based on field similarity"""
        source = self._schemas.get(source_schema_id)
        target = self._schemas.get(target_schema_id)
        
        if not source or not target:
            return None
        
        field_mappings = {}
        
        for source_field in source.fields:
            best_match = None
            best_score = 0.0
            
            for target_field in target.fields:
                score = self._calculate_field_similarity(source_field, target_field)
                if score > best_score and score >= match_threshold:
                    best_score = score
                    best_match = target_field
            
            if best_match:
                field_mappings[source_field] = best_match
        
        if field_mappings:
            return self.create_mapping(
                source_schema_id=source_schema_id,
                target_schema_id=target_schema_id,
                field_mappings=field_mappings,
                metadata={"auto_generated": True, "match_threshold": match_threshold}
            )
        
        return None
    
    def _calculate_field_similarity(self, field1: str, field2: str) -> float:
        """Calculate similarity between field names"""
        f1 = field1.lower().replace("_", "")
        f2 = field2.lower().replace("_", "")
        
        if f1 == f2:
            return 1.0
        
        if f1 in f2 or f2 in f1:
            return 0.8
        
        # Levenshtein distance ratio
        len1, len2 = len(f1), len(f2)
        if len1 == 0 or len2 == 0:
            return 0.0
        
        matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]
        for i in range(len1 + 1):
            matrix[i][0] = i
        for j in range(len2 + 1):
            matrix[0][j] = j
        
        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = 0 if f1[i-1] == f2[j-1] else 1
                matrix[i][j] = min(
                    matrix[i-1][j] + 1,
                    matrix[i][j-1] + 1,
                    matrix[i-1][j-1] + cost
                )
        
        distance = matrix[len1][len2]
        max_len = max(len1, len2)
        return 1.0 - (distance / max_len)
    
    def get_mapping(
        self,
        source_schema_id: UUID,
        target_schema_id: UUID
    ) -> Optional[SchemaMapping]:
        """Get mapping between two schemas"""
        for mapping in self._mappings.values():
            if mapping.source_schema == source_schema_id and mapping.target_schema == target_schema_id:
                return mapping
            if mapping.bidirectional and mapping.source_schema == target_schema_id and mapping.target_schema == source_schema_id:
                return mapping
        return None
    
    # =========================================================================
    # SCHEMA TRANSLATION
    # =========================================================================
    
    def translate(
        self,
        data: Dict[str, Any],
        source_schema_id: UUID,
        target_schema_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """Translate data from source schema to target schema"""
        mapping = self.get_mapping(source_schema_id, target_schema_id)
        if not mapping:
            return None
        
        target_schema = self._schemas.get(target_schema_id)
        if not target_schema:
            return None
        
        result = {}
        
        # Apply defaults
        for field, default_value in mapping.defaults.items():
            result[field] = default_value
        
        # Apply field mappings
        for source_field, target_field in mapping.field_mappings.items():
            if source_field in data:
                value = data[source_field]
                
                # Apply transformation if exists
                if source_field in mapping.transformations:
                    transformer = mapping.transformations[source_field]
                    value = transformer(value)
                
                result[target_field] = value
        
        return result
    
    def translate_batch(
        self,
        data_list: List[Dict[str, Any]],
        source_schema_id: UUID,
        target_schema_id: UUID
    ) -> List[Dict[str, Any]]:
        """Translate a batch of data"""
        return [
            translated
            for item in data_list
            if (translated := self.translate(item, source_schema_id, target_schema_id)) is not None
        ]
    
    # =========================================================================
    # COMPATIBILITY
    # =========================================================================
    
    def check_compatibility(
        self,
        schema_id_v1: UUID,
        schema_id_v2: UUID
    ) -> Tuple[bool, List[str]]:
        """Check backward compatibility between schema versions"""
        cache_key = (schema_id_v1, schema_id_v2)
        
        schema_v1 = self._schemas.get(schema_id_v1)
        schema_v2 = self._schemas.get(schema_id_v2)
        
        if not schema_v1 or not schema_v2:
            return False, ["One or both schemas not found"]
        
        issues = []
        
        # Check for removed required fields
        for field in schema_v1.required:
            if field not in schema_v2.fields:
                issues.append(f"Required field '{field}' was removed")
        
        # Check for type changes
        for field, v1_spec in schema_v1.fields.items():
            if field in schema_v2.fields:
                v2_spec = schema_v2.fields[field]
                if v1_spec.get("type") != v2_spec.get("type"):
                    issues.append(f"Field '{field}' type changed from {v1_spec.get('type')} to {v2_spec.get('type')}")
        
        # Check for new required fields without defaults
        for field in schema_v2.required:
            if field not in schema_v1.fields:
                if field not in schema_v2.fields or schema_v2.fields[field].get("default") is None:
                    issues.append(f"New required field '{field}' has no default")
        
        compatible = len(issues) == 0
        self._compatibility_matrix[cache_key] = compatible
        
        return compatible, issues
    
    def get_compatible_versions(self, schema_id: UUID) -> List[SchemaDefinition]:
        """Get all compatible versions of a schema"""
        schema = self._schemas.get(schema_id)
        if not schema:
            return []
        
        qualified_name = f"{schema.namespace}.{schema.name}"
        versions = self._version_index.get(qualified_name, {})
        
        compatible = []
        for version, other_id in versions.items():
            if other_id != schema_id:
                is_compatible, _ = self.check_compatibility(schema_id, other_id)
                if is_compatible:
                    compatible.append(self._schemas[other_id])
        
        return compatible
    
    # =========================================================================
    # SCHEMA FUSION
    # =========================================================================
    
    def fuse_schemas(
        self,
        schema_ids: List[UUID],
        fused_name: str,
        fused_namespace: str = "mayskull.fused",
        conflict_resolution: str = "prefer_first"
    ) -> FusionResult:
        """Fuse multiple schemas into a canonical schema"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="schema",
            state=FusionState.FUSING,
            source_systems=[str(sid) for sid in schema_ids],
            target_system=fused_name
        )
        
        try:
            fused_fields: Dict[str, Dict[str, Any]] = {}
            fused_required: List[str] = []
            
            for schema_id in schema_ids:
                schema = self._schemas.get(schema_id)
                if not schema:
                    continue
                
                for field_name, field_spec in schema.fields.items():
                    if field_name not in fused_fields:
                        fused_fields[field_name] = field_spec.copy()
                        fused_fields[field_name]["sources"] = [str(schema_id)]
                    else:
                        # Conflict resolution
                        if conflict_resolution == "prefer_first":
                            fused_fields[field_name]["sources"].append(str(schema_id))
                        elif conflict_resolution == "prefer_last":
                            fused_fields[field_name] = field_spec.copy()
                            fused_fields[field_name]["sources"] = [str(schema_id)]
                        elif conflict_resolution == "merge":
                            fused_fields[field_name]["sources"].append(str(schema_id))
                            # Merge type to Union if different
                            if fused_fields[field_name].get("type") != field_spec.get("type"):
                                fused_fields[field_name]["type"] = f"Union[{fused_fields[field_name].get('type')}, {field_spec.get('type')}]"
                        
                        result.conflicts_resolved += 1
                
                for req_field in schema.required:
                    if req_field not in fused_required:
                        fused_required.append(req_field)
            
            # Create fused schema
            fused_schema = self.register_schema(
                name=fused_name,
                version="1.0.0",
                namespace=fused_namespace,
                fields=fused_fields,
                required=fused_required,
                metadata={
                    "fused": True,
                    "source_schemas": [str(sid) for sid in schema_ids],
                    "fusion_id": str(fusion_id)
                }
            )
            
            # Create mappings from source schemas to fused
            for schema_id in schema_ids:
                source_schema = self._schemas.get(schema_id)
                if source_schema:
                    field_mappings = {f: f for f in source_schema.fields if f in fused_fields}
                    self.create_mapping(
                        source_schema_id=schema_id,
                        target_schema_id=fused_schema.schema_id,
                        field_mappings=field_mappings,
                        bidirectional=True,
                        metadata={"fusion_id": str(fusion_id)}
                    )
                    result.mappings_created += 1
            
            result.state = FusionState.ACTIVE
            result.nodes_fused = len(schema_ids)
            result.completed_at = datetime.utcnow()
            
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # VALIDATION
    # =========================================================================
    
    def validate(
        self,
        data: Dict[str, Any],
        schema_id: UUID
    ) -> Tuple[bool, List[str]]:
        """Validate data against a schema"""
        schema = self._schemas.get(schema_id)
        if not schema:
            return False, ["Schema not found"]
        
        errors = []
        
        # Check required fields
        for field in schema.required:
            if field not in data or data[field] is None:
                errors.append(f"Missing required field: {field}")
        
        # Check field types (basic)
        for field, value in data.items():
            if field in schema.fields:
                expected_type = schema.fields[field].get("type", "Any")
                if not self._check_type(value, expected_type):
                    errors.append(f"Field '{field}' has wrong type: expected {expected_type}, got {type(value).__name__}")
        
        # Check constraints
        for constraint_name, constraint_spec in schema.constraints.items():
            if not self._check_constraint(data, constraint_name, constraint_spec):
                errors.append(f"Constraint '{constraint_name}' violated")
        
        return len(errors) == 0, errors
    
    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Check if value matches expected type"""
        if expected_type == "Any":
            return True
        if "Optional" in expected_type and value is None:
            return True
        if expected_type in ("str", "string"):
            return isinstance(value, str)
        if expected_type in ("int", "integer"):
            return isinstance(value, int)
        if expected_type in ("float", "number"):
            return isinstance(value, (int, float))
        if expected_type in ("bool", "boolean"):
            return isinstance(value, bool)
        if expected_type in ("list", "List"):
            return isinstance(value, list)
        if expected_type in ("dict", "Dict"):
            return isinstance(value, dict)
        return True
    
    def _check_constraint(
        self,
        data: Dict[str, Any],
        constraint_name: str,
        constraint_spec: Any
    ) -> bool:
        """Check a constraint"""
        if constraint_name == "min_length":
            field = constraint_spec.get("field")
            min_len = constraint_spec.get("value", 0)
            return len(data.get(field, "")) >= min_len
        if constraint_name == "max_length":
            field = constraint_spec.get("field")
            max_len = constraint_spec.get("value", float("inf"))
            return len(data.get(field, "")) <= max_len
        if constraint_name == "range":
            field = constraint_spec.get("field")
            min_val = constraint_spec.get("min", float("-inf"))
            max_val = constraint_spec.get("max", float("inf"))
            value = data.get(field, 0)
            return min_val <= value <= max_val
        return True
    
    # =========================================================================
    # SERIALIZATION
    # =========================================================================
    
    def export_schemas(self, path: Path) -> None:
        """Export all schemas to file"""
        data = {
            "schemas": {
                str(sid): {
                    "schema_id": str(s.schema_id),
                    "name": s.name,
                    "version": s.version,
                    "namespace": s.namespace,
                    "fields": s.fields,
                    "required": s.required,
                    "constraints": s.constraints,
                    "extends": str(s.extends) if s.extends else None,
                    "metadata": s.metadata
                }
                for sid, s in self._schemas.items()
            },
            "mappings": {
                str(mid): {
                    "mapping_id": str(m.mapping_id),
                    "source_schema": str(m.source_schema),
                    "target_schema": str(m.target_schema),
                    "field_mappings": m.field_mappings,
                    "defaults": m.defaults,
                    "bidirectional": m.bidirectional,
                    "metadata": m.metadata
                }
                for mid, m in self._mappings.items()
            }
        }
        
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
    
    def get_schema_hash(self, schema_id: UUID) -> str:
        """Get hash of schema for comparison"""
        schema = self._schemas.get(schema_id)
        if not schema:
            return ""
        
        content = json.dumps({
            "name": schema.name,
            "fields": schema.fields,
            "required": schema.required
        }, sort_keys=True)
        
        return hashlib.sha256(content.encode()).hexdigest()[:16]
