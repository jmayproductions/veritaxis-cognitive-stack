"""
Documentation Generator Module

Core module for generating structured documentation from system artifacts.
Analyzes code, schemas, logs, and decisions to produce comprehensive docs.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any
import json


class SectionType(Enum):
    """Types of documentation sections"""
    WHAT_IT_DOES = "what_it_does"
    WHAT_IT_ASSUMES = "what_it_assumes"
    WHAT_BREAKS_IT = "what_breaks_it"
    HOW_TO_EXTEND = "how_to_extend"
    ARCHITECTURE = "architecture"
    API_REFERENCE = "api_reference"
    EXAMPLES = "examples"
    CHANGELOG = "changelog"


@dataclass
class DocumentSection:
    """A section of documentation"""
    type: SectionType
    title: str
    content: str
    subsections: List['DocumentSection'] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    auto_generated: bool = True
    last_updated: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert section to dictionary"""
        return {
            "type": self.type.value,
            "title": self.title,
            "content": self.content,
            "subsections": [s.to_dict() for s in self.subsections],
            "metadata": self.metadata,
            "auto_generated": self.auto_generated,
            "last_updated": self.last_updated.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DocumentSection':
        """Create section from dictionary"""
        return cls(
            type=SectionType(data["type"]),
            title=data["title"],
            content=data["content"],
            subsections=[cls.from_dict(s) for s in data.get("subsections", [])],
            metadata=data.get("metadata", {}),
            auto_generated=data.get("auto_generated", True),
            last_updated=datetime.fromisoformat(data["last_updated"]),
        )


@dataclass
class DocumentMetadata:
    """Metadata about generated documentation"""
    component_name: str
    version: str
    generated_at: datetime = field(default_factory=datetime.now)
    sources: List[str] = field(default_factory=list)
    tags: Set[str] = field(default_factory=set)
    authors: List[str] = field(default_factory=list)
    last_modified: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary"""
        return {
            "component_name": self.component_name,
            "version": self.version,
            "generated_at": self.generated_at.isoformat(),
            "sources": self.sources,
            "tags": list(self.tags),
            "authors": self.authors,
            "last_modified": self.last_modified.isoformat() if self.last_modified else None,
        }


@dataclass
class GenerationConfig:
    """Configuration for documentation generation"""
    include_sections: Set[SectionType] = field(default_factory=lambda: {
        SectionType.WHAT_IT_DOES,
        SectionType.WHAT_IT_ASSUMES,
        SectionType.WHAT_BREAKS_IT,
        SectionType.HOW_TO_EXTEND,
    })
    analyze_schemas: bool = True
    analyze_logs: bool = True
    analyze_decisions: bool = True
    include_code_examples: bool = True
    include_diagrams: bool = True
    max_log_entries: int = 1000
    log_lookback_days: int = 30
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "include_sections": [s.value for s in self.include_sections],
            "analyze_schemas": self.analyze_schemas,
            "analyze_logs": self.analyze_logs,
            "analyze_decisions": self.analyze_decisions,
            "include_code_examples": self.include_code_examples,
            "include_diagrams": self.include_diagrams,
            "max_log_entries": self.max_log_entries,
            "log_lookback_days": self.log_lookback_days,
        }


class DocumentationGenerator:
    """
    Core documentation generator
    
    Orchestrates documentation generation from multiple sources:
    - Schemas and type definitions
    - Log files and events
    - Decision records
    - Code analysis
    
    Generates structured documentation with standard sections.
    """
    
    def __init__(self, config: Optional[GenerationConfig] = None):
        """
        Initialize documentation generator
        
        Args:
            config: Generation configuration (uses defaults if not provided)
        """
        self.config = config or GenerationConfig()
        self.sections: List[DocumentSection] = []
        self.metadata: Optional[DocumentMetadata] = None
        
    def generate(
        self,
        component_name: str,
        version: str,
        sources: Dict[str, Any],
    ) -> List[DocumentSection]:
        """
        Generate documentation from sources
        
        Args:
            component_name: Name of component to document
            version: Component version
            sources: Dictionary of data sources:
                - 'schemas': Schema definitions
                - 'logs': Log entries
                - 'decisions': Decision records
                - 'code': Source code
                
        Returns:
            List of generated documentation sections
            
        Example:
            >>> generator = DocumentationGenerator()
            >>> sections = generator.generate(
            ...     component_name="UserService",
            ...     version="1.0.0",
            ...     sources={
            ...         'schemas': user_schemas,
            ...         'logs': service_logs,
            ...         'decisions': design_decisions,
            ...     }
            ... )
        """
        self.sections = []
        self.metadata = DocumentMetadata(
            component_name=component_name,
            version=version,
            sources=list(sources.keys()),
        )
        
        # Generate each requested section
        if SectionType.WHAT_IT_DOES in self.config.include_sections:
            self.sections.append(self._generate_what_it_does(sources))
            
        if SectionType.WHAT_IT_ASSUMES in self.config.include_sections:
            self.sections.append(self._generate_what_it_assumes(sources))
            
        if SectionType.WHAT_BREAKS_IT in self.config.include_sections:
            self.sections.append(self._generate_what_breaks_it(sources))
            
        if SectionType.HOW_TO_EXTEND in self.config.include_sections:
            self.sections.append(self._generate_how_to_extend(sources))
            
        return self.sections
    
    def _generate_what_it_does(self, sources: Dict[str, Any]) -> DocumentSection:
        """Generate 'What It Does' section"""
        content_parts = []
        
        # Analyze schemas for functionality
        if 'schemas' in sources and self.config.analyze_schemas:
            schema_info = self._extract_schema_functionality(sources['schemas'])
            if schema_info:
                content_parts.append(f"## Core Functionality\n\n{schema_info}")
        
        # Analyze logs for actual usage patterns
        if 'logs' in sources and self.config.analyze_logs:
            log_info = self._extract_log_functionality(sources['logs'])
            if log_info:
                content_parts.append(f"## Observed Behavior\n\n{log_info}")
        
        # Analyze code for documented purpose
        if 'code' in sources:
            code_info = self._extract_code_functionality(sources['code'])
            if code_info:
                content_parts.append(f"## Implementation Details\n\n{code_info}")
        
        content = "\n\n".join(content_parts) if content_parts else "No functionality information available."
        
        return DocumentSection(
            type=SectionType.WHAT_IT_DOES,
            title="What It Does",
            content=content,
        )
    
    def _generate_what_it_assumes(self, sources: Dict[str, Any]) -> DocumentSection:
        """Generate 'What It Assumes' section"""
        assumptions = []
        
        # Extract assumptions from schemas (required fields, types)
        if 'schemas' in sources and self.config.analyze_schemas:
            schema_assumptions = self._extract_schema_assumptions(sources['schemas'])
            assumptions.extend(schema_assumptions)
        
        # Extract assumptions from decisions
        if 'decisions' in sources and self.config.analyze_decisions:
            decision_assumptions = self._extract_decision_assumptions(sources['decisions'])
            assumptions.extend(decision_assumptions)
        
        # Extract assumptions from code (preconditions, validations)
        if 'code' in sources:
            code_assumptions = self._extract_code_assumptions(sources['code'])
            assumptions.extend(code_assumptions)
        
        if assumptions:
            content = "## Preconditions & Assumptions\n\n"
            content += "\n".join(f"- {a}" for a in assumptions)
        else:
            content = "No documented assumptions."
        
        return DocumentSection(
            type=SectionType.WHAT_IT_ASSUMES,
            title="What It Assumes",
            content=content,
        )
    
    def _generate_what_breaks_it(self, sources: Dict[str, Any]) -> DocumentSection:
        """Generate 'What Breaks It' section"""
        failure_modes = []
        
        # Extract error patterns from logs
        if 'logs' in sources and self.config.analyze_logs:
            log_errors = self._extract_log_errors(sources['logs'])
            failure_modes.extend(log_errors)
        
        # Extract known issues from decisions
        if 'decisions' in sources and self.config.analyze_decisions:
            decision_issues = self._extract_decision_issues(sources['decisions'])
            failure_modes.extend(decision_issues)
        
        # Extract error handling from code
        if 'code' in sources:
            code_errors = self._extract_code_errors(sources['code'])
            failure_modes.extend(code_errors)
        
        if failure_modes:
            content = "## Known Failure Modes\n\n"
            content += "\n".join(f"- **{fm['name']}**: {fm['description']}" for fm in failure_modes)
        else:
            content = "No documented failure modes."
        
        return DocumentSection(
            type=SectionType.WHAT_BREAKS_IT,
            title="What Breaks It",
            content=content,
        )
    
    def _generate_how_to_extend(self, sources: Dict[str, Any]) -> DocumentSection:
        """Generate 'How To Extend' section"""
        extension_points = []
        
        # Extract extension points from schemas
        if 'schemas' in sources and self.config.analyze_schemas:
            schema_extensions = self._extract_schema_extensions(sources['schemas'])
            extension_points.extend(schema_extensions)
        
        # Extract extension patterns from decisions
        if 'decisions' in sources and self.config.analyze_decisions:
            decision_extensions = self._extract_decision_extensions(sources['decisions'])
            extension_points.extend(decision_extensions)
        
        # Extract extension points from code
        if 'code' in sources:
            code_extensions = self._extract_code_extensions(sources['code'])
            extension_points.extend(code_extensions)
        
        if extension_points:
            content = "## Extension Points\n\n"
            content += "\n".join(f"### {ep['name']}\n\n{ep['description']}\n" for ep in extension_points)
        else:
            content = "No documented extension points."
        
        return DocumentSection(
            type=SectionType.HOW_TO_EXTEND,
            title="How To Extend It",
            content=content,
        )
    
    # Extraction helper methods
    
    def _extract_schema_functionality(self, schemas: Any) -> str:
        """Extract functionality from schemas"""
        # Placeholder - will be implemented with SchemaAnalyzer
        return "Schema-based functionality analysis pending."
    
    def _extract_log_functionality(self, logs: Any) -> str:
        """Extract functionality from logs"""
        # Placeholder - will be implemented with LogAnalyzer
        return "Log-based usage pattern analysis pending."
    
    def _extract_code_functionality(self, code: Any) -> str:
        """Extract functionality from code"""
        return "Code-based functionality analysis pending."
    
    def _extract_schema_assumptions(self, schemas: Any) -> List[str]:
        """Extract assumptions from schemas"""
        return ["Schema assumptions analysis pending"]
    
    def _extract_decision_assumptions(self, decisions: Any) -> List[str]:
        """Extract assumptions from decisions"""
        return ["Decision assumptions analysis pending"]
    
    def _extract_code_assumptions(self, code: Any) -> List[str]:
        """Extract assumptions from code"""
        return ["Code assumptions analysis pending"]
    
    def _extract_log_errors(self, logs: Any) -> List[Dict[str, str]]:
        """Extract error patterns from logs"""
        return [{"name": "Log error analysis", "description": "Pending implementation"}]
    
    def _extract_decision_issues(self, decisions: Any) -> List[Dict[str, str]]:
        """Extract issues from decisions"""
        return [{"name": "Decision issue analysis", "description": "Pending implementation"}]
    
    def _extract_code_errors(self, code: Any) -> List[Dict[str, str]]:
        """Extract error handling from code"""
        return [{"name": "Code error analysis", "description": "Pending implementation"}]
    
    def _extract_schema_extensions(self, schemas: Any) -> List[Dict[str, str]]:
        """Extract extension points from schemas"""
        return [{"name": "Schema extensions", "description": "Pending implementation"}]
    
    def _extract_decision_extensions(self, decisions: Any) -> List[Dict[str, str]]:
        """Extract extension patterns from decisions"""
        return [{"name": "Decision extensions", "description": "Pending implementation"}]
    
    def _extract_code_extensions(self, code: Any) -> List[Dict[str, str]]:
        """Extract extension points from code"""
        return [{"name": "Code extensions", "description": "Pending implementation"}]
    
    def save_to_json(self, filepath: str) -> None:
        """
        Save generated documentation to JSON file
        
        Args:
            filepath: Path to output JSON file
        """
        data = {
            "metadata": self.metadata.to_dict() if self.metadata else None,
            "sections": [s.to_dict() for s in self.sections],
            "config": self.config.to_dict(),
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_from_json(self, filepath: str) -> None:
        """
        Load documentation from JSON file
        
        Args:
            filepath: Path to input JSON file
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if data.get("metadata"):
            self.metadata = DocumentMetadata(**data["metadata"])
        
        self.sections = [DocumentSection.from_dict(s) for s in data.get("sections", [])]
