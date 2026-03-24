"""
Enum Validation Framework - Cross-Module Enum Safety
=====================================================

Validates enum transitions and combinations to prevent invalid states.
Used across all modules with enum-based state.

HARDENING (Phase 3):
- Validates legal enum transitions (CROSS-008)
- Prevents incompatible enum combinations
- Provides transition rules and validation
"""

from enum import Enum
from typing import Dict, Set, Tuple, Type, Optional, Any
import logging

logger = logging.getLogger(__name__)


class EnumTransitionValidator:
    """Validates legal enum state transitions."""
    
    def __init__(self):
        """Initialize validator with no restrictions by default."""
        self._rules: Dict[Type[Enum], Dict[Enum, Set[Enum]]] = {}
        self._incompatible_pairs: Dict[Tuple[Type[Enum], Type[Enum]], Set[Tuple[Enum, Enum]]] = {}
    
    def add_transition_rule(
        self,
        enum_class: Type[Enum],
        from_state: Enum,
        to_states: Set[Enum]
    ):
        """Register valid transitions from one state to others.
        
        Args:
            enum_class: The Enum class
            from_state: Current state
            to_states: Set of valid next states
        """
        if enum_class not in self._rules:
            self._rules[enum_class] = {}
        self._rules[enum_class][from_state] = to_states
    
    def add_incompatible_pair(
        self,
        enum_class1: Type[Enum],
        enum_class2: Type[Enum],
        incompatible_values: Set[Tuple[Enum, Enum]]
    ):
        """Register incompatible enum value combinations.
        
        Args:
            enum_class1: First enum class
            enum_class2: Second enum class
            incompatible_values: Set of incompatible (value1, value2) tuples
        """
        key = (enum_class1, enum_class2)
        if key not in self._incompatible_pairs:
            self._incompatible_pairs[key] = set()
        self._incompatible_pairs[key].update(incompatible_values)
    
    def is_valid_transition(
        self,
        enum_class: Type[Enum],
        from_state: Enum,
        to_state: Enum
    ) -> bool:
        """Check if transition is valid.
        
        Args:
            enum_class: The enum class
            from_state: Current state
            to_state: Desired next state
        
        Returns:
            True if transition is valid or no rules exist
        """
        if enum_class not in self._rules:
            # No restrictions, allow transition
            return True
        
        if from_state not in self._rules[enum_class]:
            # No rule for this from_state, allow it
            return True
        
        allowed_states = self._rules[enum_class][from_state]
        return to_state in allowed_states
    
    def validate_transition(
        self,
        enum_class: Type[Enum],
        from_state: Enum,
        to_state: Enum
    ) -> Tuple[bool, Optional[str]]:
        """Validate transition and return error message if invalid.
        
        Args:
            enum_class: The enum class
            from_state: Current state
            to_state: Desired next state
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if self.is_valid_transition(enum_class, from_state, to_state):
            return True, None
        
        allowed = self._rules[enum_class][from_state]
        error = (
            f"Invalid {enum_class.__name__} transition: "
            f"{from_state.value} → {to_state.value}. "
            f"Valid transitions: {[s.value for s in allowed]}"
        )
        return False, error
    
    def are_compatible(
        self,
        enum_class1: Type[Enum],
        value1: Enum,
        enum_class2: Type[Enum],
        value2: Enum
    ) -> bool:
        """Check if enum values are compatible.
        
        Args:
            enum_class1: First enum class
            value1: First enum value
            enum_class2: Second enum class
            value2: Second enum value
        
        Returns:
            True if compatible or no incompatibility rules exist
        """
        key = (enum_class1, enum_class2)
        if key not in self._incompatible_pairs:
            # No restrictions, allow combination
            return True
        
        incompatible = self._incompatible_pairs[key]
        return (value1, value2) not in incompatible
    
    def validate_compatibility(
        self,
        enum_class1: Type[Enum],
        value1: Enum,
        enum_class2: Type[Enum],
        value2: Enum
    ) -> Tuple[bool, Optional[str]]:
        """Validate compatibility and return error if invalid.
        
        Args:
            enum_class1: First enum class
            value1: First enum value
            enum_class2: Second enum class
            value2: Second enum value
        
        Returns:
            Tuple of (is_compatible, error_message)
        """
        if self.are_compatible(enum_class1, value1, enum_class2, value2):
            return True, None
        
        error = (
            f"Incompatible enum combination: "
            f"{enum_class1.__name__}.{value1.value} "
            f"with {enum_class2.__name__}.{value2.value}"
        )
        return False, error


# Global validator instance
_global_validator: Optional[EnumTransitionValidator] = None


def get_validator() -> EnumTransitionValidator:
    """Get or create global enum validator."""
    global _global_validator
    if _global_validator is None:
        _global_validator = EnumTransitionValidator()
    return _global_validator


def validate_enum_value(
    enum_class: Type[Enum],
    value: Any
) -> bool:
    """Validate that a value is a valid enum member.
    
    Args:
        enum_class: The enum class
        value: Value to validate
    
    Returns:
        True if value is a valid enum member
    """
    try:
        return isinstance(value, enum_class)
    except (TypeError, ValueError):
        return False
