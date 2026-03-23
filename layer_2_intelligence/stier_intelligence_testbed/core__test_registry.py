# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Test Registry
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Set, Type

from .test_context import BaseTest, TestSeverity


@dataclass
class TestRegistration:
    """Registration info for a test."""
    test_class: Type[BaseTest]
    category: str
    name: str
    tags: Set[str] = field(default_factory=set)
    enabled: bool = True
    priority: int = 0
    registered_at: datetime = field(default_factory=datetime.utcnow)
    
    # Dependencies
    depends_on: Set[str] = field(default_factory=set)
    
    # Metadata
    description: str = ""
    author: str = ""
    version: str = "1.0.0"


class TestRegistry:
    """
    Registry for intelligence tests.
    
    Manages test discovery, registration, and lookup.
    
    Example:
        registry = TestRegistry()
        
        @registry.register("cognition", tags={"reasoning"})
        class MyTest(BaseTest):
            async def execute(self, ctx):
                return self._pass("Works")
        
        tests = registry.get_by_category("cognition")
    """
    
    def __init__(self):
        """Initialize the registry."""
        self._tests: Dict[str, TestRegistration] = {}
        self._by_category: Dict[str, List[str]] = {}
        self._by_tag: Dict[str, List[str]] = {}
    
    def register(
        self,
        category: str,
        name: Optional[str] = None,
        tags: Optional[Set[str]] = None,
        enabled: bool = True,
        priority: int = 0,
        depends_on: Optional[Set[str]] = None,
    ) -> Callable[[Type[BaseTest]], Type[BaseTest]]:
        """
        Decorator to register a test class.
        
        Args:
            category: Test category
            name: Test name (defaults to class name)
            tags: Tags for filtering
            enabled: Whether test is enabled
            priority: Execution priority
            depends_on: Test dependencies
            
        Returns:
            Decorator function
        """
        def decorator(cls: Type[BaseTest]) -> Type[BaseTest]:
            test_name = name or cls.name or cls.__name__
            
            # Update class attributes
            cls.name = test_name
            cls.category = category
            if tags:
                cls.tags = cls.tags.union(tags)
            
            registration = TestRegistration(
                test_class=cls,
                category=category,
                name=test_name,
                tags=tags or set(),
                enabled=enabled,
                priority=priority,
                depends_on=depends_on or set(),
                description=cls.description or cls.__doc__ or "",
            )
            
            self._add_registration(registration)
            
            return cls
        
        return decorator
    
    def register_test(
        self,
        test_class: Type[BaseTest],
        category: str,
        **kwargs,
    ) -> None:
        """
        Register a test class directly.
        
        Args:
            test_class: Test class to register
            category: Test category
            **kwargs: Additional registration options
        """
        name = kwargs.get("name", test_class.name or test_class.__name__)
        
        registration = TestRegistration(
            test_class=test_class,
            category=category,
            name=name,
            tags=kwargs.get("tags", set()),
            enabled=kwargs.get("enabled", True),
            priority=kwargs.get("priority", 0),
            depends_on=kwargs.get("depends_on", set()),
        )
        
        self._add_registration(registration)
    
    def _add_registration(self, registration: TestRegistration) -> None:
        """Add a registration to the registry."""
        key = f"{registration.category}.{registration.name}"
        
        self._tests[key] = registration
        
        # Index by category
        if registration.category not in self._by_category:
            self._by_category[registration.category] = []
        self._by_category[registration.category].append(key)
        
        # Index by tags
        for tag in registration.tags:
            if tag not in self._by_tag:
                self._by_tag[tag] = []
            self._by_tag[tag].append(key)
    
    def get(self, category: str, name: str) -> Optional[TestRegistration]:
        """Get a specific test registration."""
        key = f"{category}.{name}"
        return self._tests.get(key)
    
    def get_all(self, enabled_only: bool = True) -> List[TestRegistration]:
        """Get all test registrations."""
        tests = list(self._tests.values())
        if enabled_only:
            tests = [t for t in tests if t.enabled]
        return sorted(tests, key=lambda t: (-t.priority, t.name))
    
    def get_by_category(
        self,
        category: str,
        enabled_only: bool = True,
    ) -> List[TestRegistration]:
        """Get tests by category."""
        keys = self._by_category.get(category, [])
        tests = [self._tests[k] for k in keys if k in self._tests]
        if enabled_only:
            tests = [t for t in tests if t.enabled]
        return sorted(tests, key=lambda t: (-t.priority, t.name))
    
    def get_by_tag(
        self,
        tag: str,
        enabled_only: bool = True,
    ) -> List[TestRegistration]:
        """Get tests by tag."""
        keys = self._by_tag.get(tag, [])
        tests = [self._tests[k] for k in keys if k in self._tests]
        if enabled_only:
            tests = [t for t in tests if t.enabled]
        return sorted(tests, key=lambda t: (-t.priority, t.name))
    
    def get_by_tags(
        self,
        tags: Set[str],
        match_all: bool = True,
        enabled_only: bool = True,
    ) -> List[TestRegistration]:
        """Get tests matching multiple tags."""
        if match_all:
            # Intersection of all tag sets
            key_sets = [set(self._by_tag.get(tag, [])) for tag in tags]
            if not key_sets:
                return []
            keys = set.intersection(*key_sets)
        else:
            # Union of all tag sets
            keys = set()
            for tag in tags:
                keys.update(self._by_tag.get(tag, []))
        
        tests = [self._tests[k] for k in keys if k in self._tests]
        if enabled_only:
            tests = [t for t in tests if t.enabled]
        return sorted(tests, key=lambda t: (-t.priority, t.name))
    
    def get_categories(self) -> List[str]:
        """Get all registered categories."""
        return sorted(self._by_category.keys())
    
    def get_tags(self) -> List[str]:
        """Get all registered tags."""
        return sorted(self._by_tag.keys())
    
    def enable(self, category: str, name: str) -> bool:
        """Enable a test."""
        reg = self.get(category, name)
        if reg:
            reg.enabled = True
            return True
        return False
    
    def disable(self, category: str, name: str) -> bool:
        """Disable a test."""
        reg = self.get(category, name)
        if reg:
            reg.enabled = False
            return True
        return False
    
    def count(self, enabled_only: bool = True) -> int:
        """Count registered tests."""
        if enabled_only:
            return sum(1 for t in self._tests.values() if t.enabled)
        return len(self._tests)
    
    def summary(self) -> Dict[str, Any]:
        """Get registry summary."""
        return {
            "total_tests": len(self._tests),
            "enabled_tests": sum(1 for t in self._tests.values() if t.enabled),
            "categories": {
                cat: len(tests)
                for cat, tests in self._by_category.items()
            },
            "tags": {
                tag: len(tests)
                for tag, tests in self._by_tag.items()
            },
        }
