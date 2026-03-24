# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Deprecation Utilities
# ═══════════════════════════════════════════════════════════════════════════════
# Utilities for managing deprecation warnings during migration.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import functools
import warnings
from typing import Any, Callable, Optional, Type, TypeVar


T = TypeVar('T')
F = TypeVar('F', bound=Callable[..., Any])


def deprecated_module(
    new_path: str,
    version: str = "2.0.0",
    removal_version: Optional[str] = None,
) -> None:
    """
    Emit deprecation warning for module imports.
    
    Call this at the top of deprecated modules to warn users.
    
    Args:
        new_path: Path to the new canonical location
        version: Version when deprecation started
        removal_version: Version when module will be removed
        
    Example:
        # In old_module.py
        deprecated_module("S_TIER_LLM_CORE.new_module", "2.0.0", "3.0.0")
    """
    message = f"This module is deprecated. Use {new_path} instead (since v{version})."
    if removal_version:
        message += f" Will be removed in v{removal_version}."
    
    warnings.warn(
        message,
        DeprecationWarning,
        stacklevel=3
    )


def deprecated_class(
    new_class: Type[T],
    version: str = "2.0.0",
    removal_version: Optional[str] = None,
) -> Callable[[Type[T]], Type[T]]:
    """
    Decorator for deprecated classes that redirects to new class.
    
    Args:
        new_class: The new class to use instead
        version: Version when deprecation started
        removal_version: Version when class will be removed
        
    Returns:
        Decorator function
        
    Example:
        from S_TIER_LLM_CORE.new_module import NewClass
        
        @deprecated_class(NewClass, "2.0.0", "3.0.0")
        class OldClass:
            pass
    """
    def decorator(cls: Type[T]) -> Type[T]:
        @functools.wraps(cls, updated=())
        class DeprecatedClass(new_class):  # type: ignore
            def __init__(self, *args, **kwargs):
                message = (
                    f"{cls.__name__} is deprecated. "
                    f"Use {new_class.__module__}.{new_class.__name__} instead "
                    f"(since v{version})."
                )
                if removal_version:
                    message += f" Will be removed in v{removal_version}."
                
                warnings.warn(
                    message,
                    DeprecationWarning,
                    stacklevel=2
                )
                super().__init__(*args, **kwargs)
        
        DeprecatedClass.__name__ = cls.__name__
        DeprecatedClass.__qualname__ = cls.__qualname__
        
        return DeprecatedClass  # type: ignore
    
    return decorator


def deprecated_function(
    new_function: Optional[Callable] = None,
    message: Optional[str] = None,
    version: str = "2.0.0",
    removal_version: Optional[str] = None,
) -> Callable[[F], F]:
    """
    Decorator for deprecated functions.
    
    Args:
        new_function: Optional new function to redirect to
        message: Custom deprecation message
        version: Version when deprecation started
        removal_version: Version when function will be removed
        
    Returns:
        Decorator function
        
    Example:
        @deprecated_function(new_func, version="2.0.0", removal_version="3.0.0")
        def old_func():
            pass
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if message:
                warning_message = message
            elif new_function:
                warning_message = (
                    f"{func.__name__} is deprecated. "
                    f"Use {new_function.__module__}.{new_function.__name__} instead "
                    f"(since v{version})."
                )
            else:
                warning_message = (
                    f"{func.__name__} is deprecated (since v{version})."
                )
            
            if removal_version:
                warning_message += f" Will be removed in v{removal_version}."
            
            warnings.warn(
                warning_message,
                DeprecationWarning,
                stacklevel=2
            )
            
            if new_function:
                return new_function(*args, **kwargs)
            else:
                return func(*args, **kwargs)
        
        return wrapper  # type: ignore
    
    return decorator


def deprecated_argument(
    argument_name: str,
    version: str = "2.0.0",
    removal_version: Optional[str] = None,
    new_argument: Optional[str] = None,
) -> Callable[[F], F]:
    """
    Decorator to mark function arguments as deprecated.
    
    Args:
        argument_name: Name of the deprecated argument
        version: Version when deprecation started
        removal_version: Version when argument will be removed
        new_argument: Name of the new argument to use instead
        
    Returns:
        Decorator function
        
    Example:
        @deprecated_argument("old_param", "2.0.0", "3.0.0", "new_param")
        def my_func(new_param=None, old_param=None):
            if old_param is not None:
                new_param = old_param
            return new_param
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if argument_name in kwargs:
                message = (
                    f"Argument '{argument_name}' in {func.__name__} is deprecated "
                    f"(since v{version})."
                )
                if new_argument:
                    message += f" Use '{new_argument}' instead."
                if removal_version:
                    message += f" Will be removed in v{removal_version}."
                
                warnings.warn(
                    message,
                    DeprecationWarning,
                    stacklevel=2
                )
            
            return func(*args, **kwargs)
        
        return wrapper  # type: ignore
    
    return decorator


def warn_deprecated(
    message: str,
    version: str = "2.0.0",
    removal_version: Optional[str] = None,
) -> None:
    """
    Emit a custom deprecation warning.
    
    Args:
        message: Deprecation message
        version: Version when deprecation started
        removal_version: Version when feature will be removed
        
    Example:
        warn_deprecated(
            "This feature is deprecated. Use the new API.",
            version="2.0.0",
            removal_version="3.0.0"
        )
    """
    full_message = f"{message} (since v{version})."
    if removal_version:
        full_message += f" Will be removed in v{removal_version}."
    
    warnings.warn(
        full_message,
        DeprecationWarning,
        stacklevel=2
    )


__all__ = [
    "deprecated_module",
    "deprecated_class",
    "deprecated_function",
    "deprecated_argument",
    "warn_deprecated",
]
