"""
Schema Parser Module
====================

Extracts and documents system schemas from JSON/YAML files.
Auto-generates data model documentation from schema definitions.

Author: JMAY Framework
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from pathlib import Path
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class FieldType(str, Enum):
    """Field data types."""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    OBJECT = "object"
    ARRAY = "array"
    DATE = "date"
    DATETIME = "datetime"
    UUID = "uuid"
    EMAIL = "email"
    URL = "url"
    ENUM = "enum"
    REFERENCE = "reference"  # References another model
    UNKNOWN = "unknown"


@dataclass
class Constraint:
    """Field constraint (min, max, pattern, etc.)."""
    constraint_type: str  # "min", "max", "pattern", "enum", "required"
    value: Any
    description: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.constraint_type,
            "value": str(self.value),
            "description": self.description
        }


@dataclass
class Field:
    """A field in a data model."""
    name: str
    field_type: FieldType
    description: str = ""
    required: bool = True
    default_value: Optional[Any] = None
    constraints: List[Constraint] = field(default_factory=list)
    example: Optional[str] = None
    nested_model: Optional[str] = None  # For object types
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": self.field_type.value,
            "description": self.description,
            "required": self.required,
            "default": self.default_value,
            "constraints": [c.to_dict() for c in self.constraints],
            "example": self.example,
            "nested_model": self.nested_model
        }


@dataclass
class DataModel:
    """A complete data model extracted from schema."""
    name: str
    description: str
    version: str
    fields: List[Field]
    relationships: Dict[str, str] = field(default_factory=dict)  # field -> related_model
    examples: List[Dict[str, Any]] = field(default_factory=list)
    source_file: str = ""
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def __post_init__(self):
        """Validate model on initialization."""
        if not self.name or len(self.name) > 100:
            raise ValueError(f"Invalid model name: {self.name}")
        if not self.version or len(self.version) > 20:
            raise ValueError(f"Invalid version: {self.version}")
        if not isinstance(self.fields, list):
            raise TypeError(f"fields must be list")
        for field in self.fields:
            if not isinstance(field, Field):
                raise TypeError(f"All fields must be Field instances")
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "fields": [f.to_dict() for f in self.fields],
            "relationships": self.relationships,
            "examples": self.examples,
            "source_file": self.source_file,
            "last_updated": self.last_updated
        }


class SchemaParser:
    """
    Parses JSON/YAML schemas and extracts data models.
    
    Example:
        parser = SchemaParser(schema_dir="./schemas/")
        models = parser.parse_all()
        
        for model in models:
            print(f"Model: {model.name}")
            for field in model.fields:
                print(f"  - {field.name}: {field.field_type.value}")
    """
    
    def __init__(self, schema_dir: str = ""):
        """Initialize schema parser."""
        self.schema_dir = Path(schema_dir) if schema_dir else Path(".")
        self.models: Dict[str, DataModel] = {}
        
        logger.info(f"[OK] Schema parser initialized (dir: {self.schema_dir})")
    
    def parse_file(self, file_path: str) -> List[DataModel]:
        """
        Parse a single schema file.
        
        Args:
            file_path: Path to JSON/YAML schema file
            
        Returns:
            List of DataModel instances extracted from file
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Schema file not found: {file_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {file_path}: {e}")
        
        models = []
        
        # Handle both single schema and schema array
        schemas = content if isinstance(content, list) else [content]
        
        for schema in schemas:
            if isinstance(schema, dict) and 'name' in schema:
                model = self._extract_model(schema, str(path))
                models.append(model)
                self.models[model.name] = model
        
        logger.info(f"[OK] Parsed {len(models)} models from {path.name}")
        return models
    
    def parse_all(self) -> List[DataModel]:
        """Parse all schema files in directory."""
        all_models = []
        
        if not self.schema_dir.exists():
            logger.warning(f"[WARN] Schema directory not found: {self.schema_dir}")
            return all_models
        
        json_files = list(self.schema_dir.glob("*.json"))
        
        for json_file in json_files:
            try:
                models = self.parse_file(str(json_file))
                all_models.extend(models)
            except Exception as e:
                logger.error(f"[ERROR] Failed to parse {json_file}: {e}")
        
        logger.info(f"[OK] Parsed {len(all_models)} total models")
        return all_models
    
    def _extract_model(self, schema: Dict[str, Any], source_file: str) -> DataModel:
        """Extract a DataModel from raw schema dict."""
        name = schema.get('name', 'Unknown')
        description = schema.get('description', '')
        version = schema.get('version', '1.0.0')
        fields_data = schema.get('fields', [])
        examples = schema.get('examples', [])
        
        fields = []
        relationships = {}
        
        for field_data in fields_data:
            if not isinstance(field_data, dict):
                continue
            
            field = self._extract_field(field_data)
            fields.append(field)
            
            # Track relationships
            if field.nested_model:
                relationships[field.name] = field.nested_model
        
        model = DataModel(
            name=name,
            description=description,
            version=version,
            fields=fields,
            relationships=relationships,
            examples=examples,
            source_file=source_file
        )
        
        return model
    
    def _extract_field(self, field_data: Dict[str, Any]) -> Field:
        """Extract a Field from raw field dict."""
        name = field_data.get('name', 'unknown')
        field_type_str = field_data.get('type', 'unknown')
        description = field_data.get('description', '')
        required = field_data.get('required', True)
        default_value = field_data.get('default', None)
        example = field_data.get('example', None)
        nested_model = field_data.get('nested_model', None)
        
        # Parse field type
        try:
            field_type = FieldType(field_type_str)
        except ValueError:
            field_type = FieldType.UNKNOWN
        
        # Extract constraints
        constraints = []
        constraints_data = field_data.get('constraints', [])
        
        for constraint_data in constraints_data:
            if isinstance(constraint_data, dict):
                constraint = Constraint(
                    constraint_type=constraint_data.get('type', ''),
                    value=constraint_data.get('value', ''),
                    description=constraint_data.get('description', '')
                )
                constraints.append(constraint)
        
        return Field(
            name=name,
            field_type=field_type,
            description=description,
            required=required,
            default_value=default_value,
            constraints=constraints,
            example=example,
            nested_model=nested_model
        )
    
    def get_model(self, name: str) -> Optional[DataModel]:
        """Get a model by name."""
        return self.models.get(name)
    
    def get_all_models(self) -> List[DataModel]:
        """Get all parsed models."""
        return list(self.models.values())
    
    def get_model_relationships(self, model_name: str) -> Dict[str, str]:
        """Get all relationships for a model."""
        model = self.get_model(model_name)
        return model.relationships if model else {}
    
    def validate_schema(self) -> Dict[str, Any]:
        """
        Validate all parsed schemas.
        
        Returns:
            Dict with validation results including errors and warnings
        """
        errors = []
        warnings = []
        
        # Check for duplicate field names within models
        for model in self.models.values():
            field_names = [f.name for f in model.fields]
            duplicates = [name for name in field_names if field_names.count(name) > 1]
            if duplicates:
                errors.append(f"Model {model.name} has duplicate fields: {duplicates}")
        
        # Check for circular relationships
        for model_name, model in self.models.items():
            related = self._get_all_related(model_name, set())
            if model_name in related:
                warnings.append(f"Model {model_name} has circular relationship")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "model_count": len(self.models),
            "total_fields": sum(len(m.fields) for m in self.models.values())
        }
    
    def _get_all_related(self, model_name: str, visited: Set[str]) -> Set[str]:
        """Get all models related to a model (recursive)."""
        if model_name in visited:
            return visited
        
        visited.add(model_name)
        model = self.get_model(model_name)
        
        if model:
            for related_name in model.relationships.values():
                self._get_all_related(related_name, visited)
        
        return visited
