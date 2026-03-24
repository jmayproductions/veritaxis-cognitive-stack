"""
Core data structures for Vertical Intelligence Packs

Defines the foundational classes and schemas for creating
SKU-ready vertical domain intelligence packs.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Set
from datetime import datetime
from enum import Enum
import json
from pathlib import Path


class ComplianceLevel(Enum):
    """Compliance severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


class AgentCapability(Enum):
    """Standard agent capabilities"""
    ANALYSIS = "analysis"
    GENERATION = "generation"
    VALIDATION = "validation"
    ROUTING = "routing"
    MONITORING = "monitoring"
    EXTRACTION = "extraction"
    SYNTHESIS = "synthesis"
    COMPLIANCE_CHECK = "compliance_check"


@dataclass
class DomainOntology:
    """
    Domain ontology definition for a vertical
    
    Captures the knowledge structure, entities, relationships,
    and constraints specific to a domain.
    """
    domain_id: str
    domain_name: str
    version: str
    description: str
    
    # Core ontology components
    entities: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    relationships: List[Dict[str, Any]] = field(default_factory=list)
    taxonomies: Dict[str, List[str]] = field(default_factory=dict)
    constraints: List[Dict[str, Any]] = field(default_factory=list)
    
    # Domain-specific vocabularies
    terminology: Dict[str, str] = field(default_factory=dict)
    abbreviations: Dict[str, str] = field(default_factory=dict)
    synonyms: Dict[str, List[str]] = field(default_factory=dict)
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "domain_id": self.domain_id,
            "domain_name": self.domain_name,
            "version": self.version,
            "description": self.description,
            "entities": self.entities,
            "relationships": self.relationships,
            "taxonomies": self.taxonomies,
            "constraints": self.constraints,
            "terminology": self.terminology,
            "abbreviations": self.abbreviations,
            "synonyms": self.synonyms,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DomainOntology":
        """Load from dictionary"""
        return cls(**data)


@dataclass
class PromptTemplate:
    """
    Reusable prompt template with variables and metadata
    """
    template_id: str
    name: str
    description: str
    template: str
    
    # Template configuration
    variables: List[str] = field(default_factory=list)
    required_context: List[str] = field(default_factory=list)
    output_format: Optional[str] = None
    
    # Quality controls
    token_estimate: Optional[int] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    
    # Usage metadata
    use_cases: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    
    def render(self, **kwargs: Any) -> str:
        """Render template with provided variables"""
        missing = set(self.variables) - set(kwargs.keys())
        if missing:
            raise ValueError(f"Missing required variables: {missing}")
        
        rendered = self.template
        for key, value in kwargs.items():
            rendered = rendered.replace(f"{{{key}}}", str(value))
        
        return rendered
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "template_id": self.template_id,
            "name": self.name,
            "description": self.description,
            "template": self.template,
            "variables": self.variables,
            "required_context": self.required_context,
            "output_format": self.output_format,
            "token_estimate": self.token_estimate,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "use_cases": self.use_cases,
            "tags": self.tags
        }


@dataclass
class AgentRole:
    """
    Defines an agent role with capabilities and constraints
    """
    role_id: str
    role_name: str
    description: str
    
    # Agent configuration
    capabilities: List[AgentCapability] = field(default_factory=list)
    system_prompt: str = ""
    
    # Operational constraints
    max_iterations: int = 10
    requires_human_approval: bool = False
    allowed_tools: List[str] = field(default_factory=list)
    forbidden_actions: List[str] = field(default_factory=list)
    
    # Integration points
    upstream_agents: List[str] = field(default_factory=list)
    downstream_agents: List[str] = field(default_factory=list)
    
    # Performance targets
    expected_latency_ms: Optional[int] = None
    quality_threshold: float = 0.85
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "role_id": self.role_id,
            "role_name": self.role_name,
            "description": self.description,
            "capabilities": [c.value for c in self.capabilities],
            "system_prompt": self.system_prompt,
            "max_iterations": self.max_iterations,
            "requires_human_approval": self.requires_human_approval,
            "allowed_tools": self.allowed_tools,
            "forbidden_actions": self.forbidden_actions,
            "upstream_agents": self.upstream_agents,
            "downstream_agents": self.downstream_agents,
            "expected_latency_ms": self.expected_latency_ms,
            "quality_threshold": self.quality_threshold
        }


@dataclass
class RAGSchema:
    """
    RAG (Retrieval-Augmented Generation) schema definition
    """
    schema_id: str
    schema_name: str
    description: str
    
    # Document structure
    document_fields: Dict[str, str] = field(default_factory=dict)
    metadata_fields: Dict[str, str] = field(default_factory=dict)
    
    # Chunking strategy
    chunk_size: int = 512
    chunk_overlap: int = 50
    chunking_method: str = "sliding_window"
    
    # Embedding configuration
    embedding_model: str = "text-embedding-ada-002"
    embedding_dimensions: int = 1536
    
    # Retrieval configuration
    retrieval_method: str = "hybrid"  # semantic, keyword, hybrid
    top_k: int = 5
    similarity_threshold: float = 0.7
    reranking_enabled: bool = True
    
    # Index configuration
    index_type: str = "faiss"  # faiss, pinecone, weaviate, etc.
    index_params: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "schema_id": self.schema_id,
            "schema_name": self.schema_name,
            "description": self.description,
            "document_fields": self.document_fields,
            "metadata_fields": self.metadata_fields,
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "chunking_method": self.chunking_method,
            "embedding_model": self.embedding_model,
            "embedding_dimensions": self.embedding_dimensions,
            "retrieval_method": self.retrieval_method,
            "top_k": self.top_k,
            "similarity_threshold": self.similarity_threshold,
            "reranking_enabled": self.reranking_enabled,
            "index_type": self.index_type,
            "index_params": self.index_params
        }


@dataclass
class ComplianceRule:
    """
    Compliance rule definition
    """
    rule_id: str
    rule_name: str
    description: str
    
    # Rule specification
    level: ComplianceLevel = ComplianceLevel.MEDIUM
    category: str = "general"
    
    # Rule logic
    condition: str = ""  # Expression or description
    validation_method: str = ""  # Code reference or method name
    
    # Regulatory context
    regulations: List[str] = field(default_factory=list)  # GDPR, HIPAA, etc.
    jurisdiction: List[str] = field(default_factory=list)
    
    # Remediation
    violation_message: str = ""
    remediation_steps: List[str] = field(default_factory=list)
    auto_remediate: bool = False
    
    # Monitoring
    continuous_monitoring: bool = True
    alert_threshold: int = 1
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "description": self.description,
            "level": self.level.value,
            "category": self.category,
            "condition": self.condition,
            "validation_method": self.validation_method,
            "regulations": self.regulations,
            "jurisdiction": self.jurisdiction,
            "violation_message": self.violation_message,
            "remediation_steps": self.remediation_steps,
            "auto_remediate": self.auto_remediate,
            "continuous_monitoring": self.continuous_monitoring,
            "alert_threshold": self.alert_threshold
        }


@dataclass
class EvaluationBenchmark:
    """
    Evaluation benchmark for testing vertical pack quality
    """
    benchmark_id: str
    benchmark_name: str
    description: str
    
    # Test suite
    test_cases: List[Dict[str, Any]] = field(default_factory=list)
    
    # Metrics
    metrics: List[str] = field(default_factory=list)
    quality_gates: Dict[str, float] = field(default_factory=dict)
    
    # Dataset references
    dataset_ids: List[str] = field(default_factory=list)
    ground_truth_source: Optional[str] = None
    
    # Execution configuration
    execution_mode: str = "automated"  # automated, manual, hybrid
    time_budget_minutes: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "benchmark_id": self.benchmark_id,
            "benchmark_name": self.benchmark_name,
            "description": self.description,
            "test_cases": self.test_cases,
            "metrics": self.metrics,
            "quality_gates": self.quality_gates,
            "dataset_ids": self.dataset_ids,
            "ground_truth_source": self.ground_truth_source,
            "execution_mode": self.execution_mode,
            "time_budget_minutes": self.time_budget_minutes
        }


@dataclass
class VerticalPack:
    """
    Complete Vertical Intelligence Pack
    
    A production-ready, SKU-ready package containing all components
    needed for domain-specific AI applications.
    """
    pack_id: str
    pack_name: str
    version: str
    description: str
    
    # Core components
    ontology: DomainOntology
    prompt_library: Dict[str, PromptTemplate] = field(default_factory=dict)
    agent_roles: Dict[str, AgentRole] = field(default_factory=dict)
    rag_schemas: Dict[str, RAGSchema] = field(default_factory=dict)
    compliance_rules: Dict[str, ComplianceRule] = field(default_factory=dict)
    benchmarks: Dict[str, EvaluationBenchmark] = field(default_factory=dict)
    
    # SKU configuration
    sku: str = ""
    pricing_tier: str = "enterprise"  # free, starter, professional, enterprise
    license_type: str = "proprietary"
    
    # Deployment metadata
    target_industries: List[str] = field(default_factory=list)
    use_cases: List[str] = field(default_factory=list)
    integration_requirements: List[str] = field(default_factory=list)
    
    # Dependencies
    required_models: List[str] = field(default_factory=list)
    required_packages: List[str] = field(default_factory=list)
    
    # Documentation
    documentation_url: Optional[str] = None
    support_url: Optional[str] = None
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "pack_id": self.pack_id,
            "pack_name": self.pack_name,
            "version": self.version,
            "description": self.description,
            "ontology": self.ontology.to_dict(),
            "prompt_library": {k: v.to_dict() for k, v in self.prompt_library.items()},
            "agent_roles": {k: v.to_dict() for k, v in self.agent_roles.items()},
            "rag_schemas": {k: v.to_dict() for k, v in self.rag_schemas.items()},
            "compliance_rules": {k: v.to_dict() for k, v in self.compliance_rules.items()},
            "benchmarks": {k: v.to_dict() for k, v in self.benchmarks.items()},
            "sku": self.sku,
            "pricing_tier": self.pricing_tier,
            "license_type": self.license_type,
            "target_industries": self.target_industries,
            "use_cases": self.use_cases,
            "integration_requirements": self.integration_requirements,
            "required_models": self.required_models,
            "required_packages": self.required_packages,
            "documentation_url": self.documentation_url,
            "support_url": self.support_url,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    def save(self, path: Path) -> None:
        """Save pack to JSON file"""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load(cls, path: Path) -> "VerticalPack":
        """Load pack from JSON file"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Reconstruct nested objects
        data['ontology'] = DomainOntology.from_dict(data['ontology'])
        data['prompt_library'] = {
            k: PromptTemplate(**v) for k, v in data.get('prompt_library', {}).items()
        }
        data['agent_roles'] = {
            k: AgentRole(**{**v, 'capabilities': [AgentCapability(c) for c in v.get('capabilities', [])]})
            for k, v in data.get('agent_roles', {}).items()
        }
        data['rag_schemas'] = {
            k: RAGSchema(**v) for k, v in data.get('rag_schemas', {}).items()
        }
        data['compliance_rules'] = {
            k: ComplianceRule(**{**v, 'level': ComplianceLevel(v.get('level', 'medium'))})
            for k, v in data.get('compliance_rules', {}).items()
        }
        data['benchmarks'] = {
            k: EvaluationBenchmark(**v) for k, v in data.get('benchmarks', {}).items()
        }
        
        return cls(**data)
    
    def validate(self) -> List[str]:
        """Validate pack completeness and consistency"""
        errors = []
        
        # Check required components
        if not self.ontology:
            errors.append("Missing domain ontology")
        if not self.prompt_library:
            errors.append("Missing prompt library")
        if not self.agent_roles:
            errors.append("Missing agent roles")
        if not self.rag_schemas:
            errors.append("Missing RAG schemas")
        if not self.compliance_rules:
            errors.append("Missing compliance rules")
        if not self.benchmarks:
            errors.append("Missing evaluation benchmarks")
        
        # Check SKU configuration
        if not self.sku:
            errors.append("Missing SKU identifier")
        if not self.pricing_tier:
            errors.append("Missing pricing tier")
        
        # Check metadata
        if not self.target_industries:
            errors.append("Missing target industries")
        if not self.use_cases:
            errors.append("Missing use cases")
        
        return errors


class PackRegistry:
    """
    Registry for managing vertical intelligence packs
    """
    
    def __init__(self, registry_path: Optional[Path] = None):
        """Initialize pack registry"""
        self.registry_path = registry_path or Path("packs")
        self.registry_path.mkdir(parents=True, exist_ok=True)
        self.packs: Dict[str, VerticalPack] = {}
    
    def register(self, pack: VerticalPack) -> None:
        """Register a new pack"""
        validation_errors = pack.validate()
        if validation_errors:
            raise ValueError(f"Pack validation failed: {validation_errors}")
        
        self.packs[pack.pack_id] = pack
        
        # Save to disk
        pack_dir = self.registry_path / pack.pack_id
        pack_dir.mkdir(parents=True, exist_ok=True)
        pack.save(pack_dir / "pack.json")
    
    def get(self, pack_id: str) -> Optional[VerticalPack]:
        """Retrieve a pack by ID"""
        if pack_id in self.packs:
            return self.packs[pack_id]
        
        # Try loading from disk
        pack_path = self.registry_path / pack_id / "pack.json"
        if pack_path.exists():
            pack = VerticalPack.load(pack_path)
            self.packs[pack_id] = pack
            return pack
        
        return None
    
    def list_packs(self) -> List[str]:
        """List all available pack IDs"""
        disk_packs = [p.name for p in self.registry_path.iterdir() if p.is_dir()]
        return list(set(list(self.packs.keys()) + disk_packs))
    
    def search(self, **filters: Any) -> List[VerticalPack]:
        """Search packs by criteria"""
        results = []
        
        for pack_id in self.list_packs():
            pack = self.get(pack_id)
            if not pack:
                continue
            
            match = True
            for key, value in filters.items():
                if not hasattr(pack, key):
                    match = False
                    break
                
                pack_value = getattr(pack, key)
                if isinstance(pack_value, list):
                    if value not in pack_value:
                        match = False
                        break
                elif pack_value != value:
                    match = False
                    break
            
            if match:
                results.append(pack)
        
        return results
