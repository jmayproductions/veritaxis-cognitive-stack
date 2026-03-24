"""
Schema Analyzer Module

Extracts documentation insights from:
- Python type annotations
- Dataclasses and Pydantic models
- JSON schemas
- Database schemas
- API specifications (OpenAPI)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Type, get_type_hints, Union
from enum import Enum
import ast
import inspect
import json


class FieldType(Enum):
    """Types of schema fields"""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    LIST = "list"
    DICT = "dict"
    OBJECT = "object"
    ENUM = "enum"
    OPTIONAL = "optional"
    UNION = "union"
    ANY = "any"


@dataclass
class FieldInfo:
    """Information about a schema field"""
    name: str
    type: FieldType
    required: bool = True
    default: Optional[Any] = None
    description: Optional[str] = None
    constraints: Dict[str, Any] = field(default_factory=dict)
    nested_type: Optional['TypeInfo'] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "name": self.name,
            "type": self.type.value,
            "required": self.required,
            "default": str(self.default) if self.default is not None else None,
            "description": self.description,
            "constraints": self.constraints,
            "nested_type": self.nested_type.to_dict() if self.nested_type else None,
        }


@dataclass
class TypeInfo:
    """Information about a type/schema"""
    name: str
    fields: List[FieldInfo] = field(default_factory=list)
    description: Optional[str] = None
    base_types: List[str] = field(default_factory=list)
    methods: List[str] = field(default_factory=list)
    is_dataclass: bool = False
    is_enum: bool = False
    source_file: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "name": self.name,
            "fields": [f.to_dict() for f in self.fields],
            "description": self.description,
            "base_types": self.base_types,
            "methods": self.methods,
            "is_dataclass": self.is_dataclass,
            "is_enum": self.is_enum,
            "source_file": self.source_file,
        }


@dataclass
class SchemaInfo:
    """Complete schema information"""
    types: List[TypeInfo] = field(default_factory=list)
    relationships: Dict[str, List[str]] = field(default_factory=dict)
    entry_points: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "types": [t.to_dict() for t in self.types],
            "relationships": self.relationships,
            "entry_points": self.entry_points,
        }


class SchemaAnalyzer:
    """
    Analyzes schemas and type definitions
    
    Supports multiple schema formats:
    - Python classes with type hints
    - Dataclasses
    - JSON Schema
    - Database table definitions
    
    Extracts:
    - Field types and constraints
    - Required vs optional fields
    - Relationships between types
    - Documentation strings
    """
    
    def __init__(self):
        """Initialize schema analyzer"""
        self.schemas: Dict[str, SchemaInfo] = {}
        
    def analyze_python_class(self, cls: Type) -> TypeInfo:
        """
        Analyze a Python class for schema information
        
        Args:
            cls: Python class to analyze
            
        Returns:
            TypeInfo with extracted schema information
            
        Example:
            >>> @dataclass
            >>> class User:
            ...     name: str
            ...     age: int
            ...     email: Optional[str] = None
            >>> analyzer = SchemaAnalyzer()
            >>> info = analyzer.analyze_python_class(User)
            >>> print(info.name)
            'User'
        """
        type_info = TypeInfo(
            name=cls.__name__,
            description=inspect.getdoc(cls),
            is_dataclass=hasattr(cls, '__dataclass_fields__'),
            is_enum=issubclass(cls, Enum) if inspect.isclass(cls) else False,
        )
        
        # Get type hints
        try:
            hints = get_type_hints(cls)
        except Exception:
            hints = {}
        
        # Extract fields
        if hasattr(cls, '__dataclass_fields__'):
            # Dataclass
            for field_name, field_obj in cls.__dataclass_fields__.items():
                field_info = self._extract_field_info(
                    name=field_name,
                    field_type=hints.get(field_name, Any),
                    default=field_obj.default if field_obj.default is not field_obj.default_factory else None,
                    required=field_obj.default is field_obj.default_factory and field_obj.default_factory is field_obj.default_factory,
                )
                type_info.fields.append(field_info)
                
        elif hints:
            # Regular class with type hints
            for field_name, field_type in hints.items():
                field_info = self._extract_field_info(
                    name=field_name,
                    field_type=field_type,
                )
                type_info.fields.append(field_info)
        
        # Extract methods
        for name, method in inspect.getmembers(cls, predicate=inspect.isfunction):
            if not name.startswith('_'):
                type_info.methods.append(name)
        
        # Extract base types
        if hasattr(cls, '__bases__'):
            type_info.base_types = [base.__name__ for base in cls.__bases__ if base.__name__ != 'object']
        
        return type_info
    
    def analyze_json_schema(self, schema: Dict[str, Any], name: str = "Schema") -> TypeInfo:
        """
        Analyze a JSON schema
        
        Args:
            schema: JSON schema dictionary
            name: Name for the schema
            
        Returns:
            TypeInfo with extracted schema information
            
        Example:
            >>> schema = {
            ...     "type": "object",
            ...     "properties": {
            ...         "name": {"type": "string"},
            ...         "age": {"type": "integer", "minimum": 0}
            ...     },
            ...     "required": ["name"]
            ... }
            >>> analyzer = SchemaAnalyzer()
            >>> info = analyzer.analyze_json_schema(schema, "User")
        """
        type_info = TypeInfo(
            name=name,
            description=schema.get("description"),
        )
        
        properties = schema.get("properties", {})
        required_fields = set(schema.get("required", []))
        
        for field_name, field_schema in properties.items():
            field_type = self._json_type_to_field_type(field_schema.get("type", "any"))
            field_info = FieldInfo(
                name=field_name,
                type=field_type,
                required=field_name in required_fields,
                description=field_schema.get("description"),
                constraints={
                    k: v for k, v in field_schema.items()
                    if k not in ["type", "description"]
                },
            )
            type_info.fields.append(field_info)
        
        return type_info
    
    def analyze_module(self, module_path: str) -> SchemaInfo:
        """
        Analyze all schemas in a Python module
        
        Args:
            module_path: Path to Python module file
            
        Returns:
            SchemaInfo with all extracted types
        """
        schema_info = SchemaInfo()
        
        # Parse the module
        with open(module_path, 'r', encoding='utf-8') as f:
            source = f.read()
        
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return schema_info
        
        # Find all class definitions
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                type_info = TypeInfo(
                    name=node.name,
                    description=ast.get_docstring(node),
                    source_file=module_path,
                )
                
                # Extract fields from annotations
                for item in node.body:
                    if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                        field_name = item.target.id
                        field_type = self._ast_type_to_field_type(item.annotation)
                        field_info = FieldInfo(
                            name=field_name,
                            type=field_type,
                            required=item.value is None,
                        )
                        type_info.fields.append(field_info)
                
                # Extract methods
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and not item.name.startswith('_'):
                        type_info.methods.append(item.name)
                
                # Extract base classes
                for base in node.bases:
                    if isinstance(base, ast.Name):
                        type_info.base_types.append(base.id)
                
                schema_info.types.append(type_info)
        
        return schema_info
    
    def extract_assumptions(self, type_info: TypeInfo) -> List[str]:
        """
        Extract assumptions from schema
        
        Args:
            type_info: Type information to analyze
            
        Returns:
            List of assumption statements
        """
        assumptions = []
        
        # Required fields create assumptions
        required_fields = [f for f in type_info.fields if f.required]
        if required_fields:
            assumptions.append(
                f"Requires {len(required_fields)} mandatory fields: " +
                ", ".join(f.name for f in required_fields[:3]) +
                ("..." if len(required_fields) > 3 else "")
            )
        
        # Type constraints create assumptions
        for field in type_info.fields:
            if field.constraints:
                assumptions.append(
                    f"Field '{field.name}' must satisfy: " +
                    ", ".join(f"{k}={v}" for k, v in list(field.constraints.items())[:2])
                )
        
        # Inheritance creates assumptions
        if type_info.base_types:
            assumptions.append(
                f"Extends {', '.join(type_info.base_types)} - inherits their contracts"
            )
        
        return assumptions
    
    def extract_extension_points(self, type_info: TypeInfo) -> List[Dict[str, str]]:
        """
        Extract extension points from schema
        
        Args:
            type_info: Type information to analyze
            
        Returns:
            List of extension point descriptions
        """
        extensions = []
        
        # Base classes indicate extension via inheritance
        if type_info.base_types:
            extensions.append({
                "name": f"Extend {type_info.name}",
                "description": f"Subclass {type_info.name} and override methods: " +
                             ", ".join(type_info.methods[:3]) +
                             ("..." if len(type_info.methods) > 3 else ""),
            })
        
        # Optional fields indicate configuration points
        optional_fields = [f for f in type_info.fields if not f.required]
        if optional_fields:
            extensions.append({
                "name": "Optional Configuration",
                "description": f"Configure via optional fields: " +
                             ", ".join(f.name for f in optional_fields[:3]) +
                             ("..." if len(optional_fields) > 3 else ""),
            })
        
        # Methods indicate behavioral extension
        if type_info.methods:
            extensions.append({
                "name": "Method Overriding",
                "description": f"Override methods to customize behavior: " +
                             ", ".join(type_info.methods[:3]) +
                             ("..." if len(type_info.methods) > 3 else ""),
            })
        
        return extensions
    
    def extract_validation_rules(self, type_info: TypeInfo) -> List[Dict[str, str]]:
        """
        Extract validation rules that could cause failures
        
        Args:
            type_info: Type information to analyze
            
        Returns:
            List of validation rule descriptions
        """
        rules = []
        
        # Required field violations
        required_fields = [f for f in type_info.fields if f.required]
        if required_fields:
            rules.append({
                "name": "Missing Required Fields",
                "description": f"Fails if missing: {', '.join(f.name for f in required_fields)}",
            })
        
        # Type mismatches
        for field in type_info.fields:
            if field.type != FieldType.ANY:
                rules.append({
                    "name": f"Type Mismatch: {field.name}",
                    "description": f"Must be {field.type.value}, not other types",
                })
        
        # Constraint violations
        for field in type_info.fields:
            if field.constraints:
                for constraint, value in field.constraints.items():
                    rules.append({
                        "name": f"Constraint Violation: {field.name}",
                        "description": f"Must satisfy {constraint} = {value}",
                    })
        
        return rules
    
    def _extract_field_info(
        self,
        name: str,
        field_type: Any,
        default: Any = None,
        required: bool = True,
    ) -> FieldInfo:
        """Extract field information from Python type"""
        # Determine if optional
        is_optional = False
        actual_type = field_type
        
        # Check for Optional[T] pattern
        if hasattr(field_type, '__origin__'):
            if field_type.__origin__ is Union:
                args = field_type.__args__
                if type(None) in args:
                    is_optional = True
                    actual_type = next(t for t in args if t is not type(None))
        
        # Map type to FieldType
        python_type = self._python_type_to_field_type(actual_type)
        
        return FieldInfo(
            name=name,
            type=python_type,
            required=required and not is_optional,
            default=default,
        )
    
    def _python_type_to_field_type(self, py_type: Any) -> FieldType:
        """Convert Python type to FieldType"""
        if py_type == str:
            return FieldType.STRING
        elif py_type == int:
            return FieldType.INTEGER
        elif py_type == float:
            return FieldType.FLOAT
        elif py_type == bool:
            return FieldType.BOOLEAN
        elif py_type == list or (hasattr(py_type, '__origin__') and py_type.__origin__ == list):
            return FieldType.LIST
        elif py_type == dict or (hasattr(py_type, '__origin__') and py_type.__origin__ == dict):
            return FieldType.DICT
        elif inspect.isclass(py_type) and issubclass(py_type, Enum):
            return FieldType.ENUM
        else:
            return FieldType.OBJECT
    
    def _json_type_to_field_type(self, json_type: str) -> FieldType:
        """Convert JSON schema type to FieldType"""
        mapping = {
            "string": FieldType.STRING,
            "integer": FieldType.INTEGER,
            "number": FieldType.FLOAT,
            "boolean": FieldType.BOOLEAN,
            "array": FieldType.LIST,
            "object": FieldType.DICT,
        }
        return mapping.get(json_type, FieldType.ANY)
    
    def _ast_type_to_field_type(self, node: ast.expr) -> FieldType:
        """Convert AST type annotation to FieldType"""
        if isinstance(node, ast.Name):
            type_name = node.id
            mapping = {
                "str": FieldType.STRING,
                "int": FieldType.INTEGER,
                "float": FieldType.FLOAT,
                "bool": FieldType.BOOLEAN,
                "list": FieldType.LIST,
                "dict": FieldType.DICT,
            }
            return mapping.get(type_name, FieldType.OBJECT)
        elif isinstance(node, ast.Subscript):
            # Handle List[T], Dict[K,V], Optional[T], etc.
            if isinstance(node.value, ast.Name):
                if node.value.id == "List":
                    return FieldType.LIST
                elif node.value.id == "Dict":
                    return FieldType.DICT
                elif node.value.id == "Optional":
                    return FieldType.OPTIONAL
        
        return FieldType.ANY
