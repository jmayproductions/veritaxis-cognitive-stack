"""
Core Set Construction
=====================

Fundamental set construction techniques.
"""

from typing import Dict, List, Optional, Any, Callable, Set as PySet
from dataclasses import dataclass, field
from enum import Enum
import uuid


class ConstructionMethod(Enum):
    """Set construction methods"""
    ENUMERATION = "enumeration"  # {1, 2, 3}
    COMPREHENSION = "comprehension"  # {x | P(x)}
    BUILDER = "builder"  # {f(x) | x ∈ S}
    RECURSIVE = "recursive"  # Defined recursively
    AXIOMATIC = "axiomatic"  # From ZFC axioms


@dataclass
class ComprehensionSchema:
    """
    Set comprehension schema
    
    {x ∈ S | P(x)} - elements of S satisfying property P
    """
    schema_id: str
    
    # Domain set
    domain: str
    
    # Variable
    variable: str = "x"
    
    # Property/predicate
    property: str = ""
    
    # Predicate function (optional)
    predicate: Optional[Callable[[Any], bool]] = None
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"{{{self.variable} ∈ {self.domain} | {self.property}}}"
    
    def evaluate(self, domain_elements: List[Any]) -> PySet[Any]:
        """Evaluate comprehension on domain"""
        if not self.predicate:
            return set()
        
        result = set()
        for elem in domain_elements:
            try:
                if self.predicate(elem):
                    result.add(elem)
            except:
                pass
        
        return result


@dataclass
class ConstructedSet:
    """
    Set constructed using specific method
    
    Tracks construction provenance
    """
    set_id: str
    
    # Construction method
    method: ConstructionMethod
    
    # Construction details
    construction: str
    
    # Elements (if enumerable)
    elements: Optional[PySet[Any]] = None
    
    # Properties
    properties: List[str] = field(default_factory=list)
    
    # Validation
    is_valid: bool = True
    
    def add_property(self, property: str):
        """Add property"""
        self.properties.append(property)
    
    def to_string(self) -> str:
        """Convert to readable string"""
        if self.elements is not None:
            return f"{{{', '.join(map(str, sorted(self.elements)))}}}"
        return self.construction


class SetBuilder:
    """
    Build sets using various construction methods
    
    {f(x) | x ∈ S, P(x)}
    """
    
    def __init__(self):
        # Built sets
        self.sets: Dict[str, ConstructedSet] = {}
        
        # Schemas
        self.schemas: Dict[str, ComprehensionSchema] = {}
        
        # Statistics
        self.stats = {
            'total_constructions': 0,
            'by_method': {method: 0 for method in ConstructionMethod}
        }
    
    def build_by_enumeration(
        self,
        elements: List[Any]
    ) -> ConstructedSet:
        """Build set by enumerating elements"""
        constructed = ConstructedSet(
            set_id=f"set_{uuid.uuid4().hex[:8]}",
            method=ConstructionMethod.ENUMERATION,
            construction=f"{{{', '.join(map(str, elements))}}}",
            elements=set(elements)
        )
        
        self.sets[constructed.set_id] = constructed
        self.stats['total_constructions'] += 1
        self.stats['by_method'][ConstructionMethod.ENUMERATION] += 1
        
        return constructed
    
    def build_by_comprehension(
        self,
        domain: str,
        property: str,
        variable: str = "x",
        predicate: Optional[Callable[[Any], bool]] = None
    ) -> ConstructedSet:
        """Build set by comprehension"""
        schema = ComprehensionSchema(
            schema_id=f"schema_{uuid.uuid4().hex[:8]}",
            domain=domain,
            variable=variable,
            property=property,
            predicate=predicate
        )
        
        self.schemas[schema.schema_id] = schema
        
        constructed = ConstructedSet(
            set_id=f"set_{uuid.uuid4().hex[:8]}",
            method=ConstructionMethod.COMPREHENSION,
            construction=schema.to_string()
        )
        
        self.sets[constructed.set_id] = constructed
        self.stats['total_constructions'] += 1
        self.stats['by_method'][ConstructionMethod.COMPREHENSION] += 1
        
        return constructed
    
    def build_by_builder(
        self,
        source_set: str,
        transformation: str,
        transform_func: Optional[Callable[[Any], Any]] = None
    ) -> ConstructedSet:
        """Build set using builder notation"""
        construction = f"{{{transformation} | x ∈ {source_set}}}"
        
        constructed = ConstructedSet(
            set_id=f"set_{uuid.uuid4().hex[:8]}",
            method=ConstructionMethod.BUILDER,
            construction=construction
        )
        
        self.sets[constructed.set_id] = constructed
        self.stats['total_constructions'] += 1
        self.stats['by_method'][ConstructionMethod.BUILDER] += 1
        
        return constructed
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class ConstructionValidator:
    """
    Validate set constructions
    
    Check for paradoxes and issues
    """
    
    def __init__(self):
        # Validation rules
        self.rules: List[str] = [
            "No unrestricted comprehension (Russell's paradox)",
            "Domain must be well-defined",
            "Predicate must be first-order",
            "No self-reference in definition"
        ]
        
        # Validation results
        self.validations: Dict[str, bool] = {}
    
    def validate_comprehension(
        self,
        schema: ComprehensionSchema
    ) -> bool:
        """Validate comprehension schema"""
        # Check domain is specified (no unrestricted comprehension)
        if not schema.domain:
            return False
        
        # Check property is well-formed
        if not schema.property:
            return False
        
        # Check for self-reference (simplified check)
        if "itself" in schema.property.lower():
            return False
        
        self.validations[schema.schema_id] = True
        return True
    
    def validate_construction(
        self,
        constructed: ConstructedSet
    ) -> bool:
        """Validate constructed set"""
        if constructed.method == ConstructionMethod.ENUMERATION:
            # Enumeration is always valid
            return True
        
        # Other methods need specific validation
        self.validations[constructed.set_id] = True
        return True


class SetConstructionModule:
    """
    Main module for set construction
    
    Provides various construction techniques
    """
    
    def __init__(self):
        self.module_id = f"set_construction_{uuid.uuid4().hex[:8]}"
        
        # Components
        self.builder = SetBuilder()
        self.validator = ConstructionValidator()
        
        # Constructed sets
        self.sets: Dict[str, ConstructedSet] = {}
        
        # Statistics
        self.stats = {
            'total_sets': 0,
            'valid_sets': 0,
            'invalid_sets': 0
        }
    
    def create_set_by_enumeration(
        self,
        elements: List[Any]
    ) -> ConstructedSet:
        """Create set by listing elements"""
        constructed = self.builder.build_by_enumeration(elements)
        
        if self.validator.validate_construction(constructed):
            self.sets[constructed.set_id] = constructed
            self.stats['total_sets'] += 1
            self.stats['valid_sets'] += 1
        else:
            self.stats['invalid_sets'] += 1
        
        return constructed
    
    def create_set_by_comprehension(
        self,
        domain: str,
        property: str,
        variable: str = "x"
    ) -> ConstructedSet:
        """Create set by comprehension"""
        constructed = self.builder.build_by_comprehension(
            domain, property, variable
        )
        
        if self.validator.validate_construction(constructed):
            self.sets[constructed.set_id] = constructed
            self.stats['total_sets'] += 1
            self.stats['valid_sets'] += 1
        else:
            self.stats['invalid_sets'] += 1
        
        return constructed
    
    def create_set_by_builder(
        self,
        source_set: str,
        transformation: str
    ) -> ConstructedSet:
        """Create set using builder notation"""
        constructed = self.builder.build_by_builder(
            source_set, transformation
        )
        
        if self.validator.validate_construction(constructed):
            self.sets[constructed.set_id] = constructed
            self.stats['total_sets'] += 1
            self.stats['valid_sets'] += 1
        else:
            self.stats['invalid_sets'] += 1
        
        return constructed
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()
