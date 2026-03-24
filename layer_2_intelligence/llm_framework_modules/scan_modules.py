"""
Module Scanner - Discovers and catalogs all llm_logic modules
"""
import os
import json
from pathlib import Path
from typing import Dict, List, Any
from dataclasses import dataclass, field, asdict


@dataclass
class ModuleInfo:
    """Information about a single module"""
    name: str
    path: str
    module_type: str  # 'standalone' or 'package'
    files: List[str] = field(default_factory=list)
    lines: int = 0
    category: str = ""
    exports: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    description: str = ""


def scan_llm_logic(root_path: str) -> Dict[str, Any]:
    """
    Comprehensive scan of llm_logic directory structure.
    
    Returns catalog of all modules with metadata.
    """
    root = Path(root_path)
    catalog = {
        'metadata': {
            'total_modules': 0,
            'total_packages': 0,
            'total_files': 0,
            'total_lines': 0,
        },
        'categories': {},
        'modules': {},
    }
    
    # Category mappings based on module names
    CATEGORY_MAP = {
        # Core LLM
        'llm_gateway': 'core',
        'llm_evaluator': 'core',
        'model_manager': 'core',
        'model_registry': 'core',
        'provider_abstraction': 'core',
        'unified_model_router': 'core',
        
        # RAG
        'rag_indexing': 'rag',
        'rag_retrieval': 'rag',
        'rag_memory': 'rag',
        'rag_evaluation': 'rag',
        'advanced_rag': 'rag',
        'pdf_rag_integration': 'rag',
        'pdf_enhanced_workflows': 'rag',
        'semantic_cache': 'rag',
        'embedding_manager': 'rag',
        
        # Agents
        'agent_orchestration': 'agents',
        'agent_collaboration': 'agents',
        'agent_supervision': 'agents',
        'autonomous_supervisor': 'agents',
        'multi_agent': 'agents',
        'agentic_workflows': 'agents',
        'tool_integration': 'agents',
        'tool_execution': 'agents',
        'tool_calling': 'agents',
        
        # Workflows
        'langgraph_workflows': 'workflows',
        'langgraph_functions': 'workflows',
        'lcel_composition': 'workflows',
        'advanced_workflow': 'workflows',
        'workflow_optimizer': 'workflows',
        'workflow_orchestration': 'workflows',
        'unified_orchestration': 'workflows',
        'state_machine': 'workflows',
        'conditional_routing': 'workflows',
        
        # Memory
        'context_manager': 'memory',
        'memory_persistence': 'memory',
        'advanced_memory': 'memory',
        'conversation_memory': 'memory',
        'knowledge_graph': 'memory',
        'knowledge_management': 'memory',
        'knowledge_representation': 'memory',
        
        # Safety & Guardrails
        'guardrails': 'safety',
        'safety_alignment': 'safety',
        'pii_detection': 'safety',
        'grounding_verification': 'safety',
        'compliance': 'safety',
        'audit_trail': 'safety',
        
        # Reasoning
        'advanced_reasoning': 'reasoning',
        'causal_reasoning': 'reasoning',
        'temporal_reasoning': 'reasoning',
        'neuro_symbolic': 'reasoning',
        'hypothesis_generation': 'reasoning',
        'reflection_refinement': 'reasoning',
        'self_consistency': 'reasoning',
        'self_improvement': 'reasoning',
        
        # Evaluation
        'advanced_eval': 'evaluation',
        'testing_evaluation': 'evaluation',
        'quality_validator': 'evaluation',
        'data_quality': 'evaluation',
        'simulation_validation': 'evaluation',
        
        # Analytics & Observability
        'advanced_analytics': 'observability',
        'observability': 'observability',
        'observability_debug': 'observability',
        'production_monitor': 'observability',
        'cost_tracker': 'observability',
        'cost_optimization': 'observability',
        
        # Infrastructure
        'failover_handler': 'infrastructure',
        'error_recovery': 'infrastructure',
        'inference_optimization': 'infrastructure',
        'batch_finetune': 'infrastructure',
        'streaming_handlers': 'infrastructure',
        'deployment': 'infrastructure',
        'edge_deployment': 'infrastructure',
        'model_compression': 'infrastructure',
        
        # Query & Understanding
        'intent_router': 'query',
        'query_decomposition': 'query',
        'query_understanding': 'query',
        'structured_query': 'query',
        'prompt_processor': 'query',
        'prompt_engineering': 'query',
        'response_generation': 'query',
        'document_understanding': 'query',
        
        # HITL
        'hitl': 'hitl',
        'hitl_checkpoints': 'hitl',
        
        # Math & Logic
        'math_agent': 'mathematics',
        'number_theory': 'mathematics',
        'numerical_analysis': 'mathematics',
        'abstract_algebra': 'mathematics',
        'algebraic_topology': 'mathematics',
        'category_theory': 'mathematics',
        'set_theory': 'mathematics',
        'set_reasoning': 'mathematics',
        'set_construction': 'mathematics',
        'graph_theory': 'mathematics',
        'combinatorics': 'mathematics',
        'probability_theory': 'mathematics',
        'statistical_inference': 'mathematics',
        'bayesian_inference': 'mathematics',
        'information_theory': 'mathematics',
        'game_theory': 'mathematics',
        'decision_theory': 'mathematics',
        'measure_theory': 'mathematics',
        'functional_analysis': 'mathematics',
        'harmonic_analysis': 'mathematics',
        'operator_theory': 'mathematics',
        'differential_geometry': 'mathematics',
        'topology': 'mathematics',
        'convex_optimization': 'mathematics',
        'stochastic_analysis': 'mathematics',
        'partial_differential_equations': 'mathematics',
        'time_series_analysis': 'mathematics',
        
        # Logic
        'propositional_logic': 'logic',
        'first_order_logic': 'logic',
        'proof_theory': 'logic',
        'type_theory': 'logic',
        'homotopy_type_theory': 'logic',
        'formal_languages': 'logic',
        'computational_complexity': 'logic',
        
        # ML Techniques
        'clustering': 'ml_techniques',
        'dimensionality_reduction': 'ml_techniques',
        'anomaly_detection': 'ml_techniques',
        'reinforcement_learning': 'ml_techniques',
        'meta_learning': 'ml_techniques',
        'learning_theory': 'ml_techniques',
        'explainability': 'ml_techniques',
        
        # Data
        'data_pipeline': 'data',
        'adaptive_retrieval': 'data',
        'export_management': 'data',
        'multimodal_integration': 'data',
        
        # Forensics
        'forensic_evidence': 'forensics',
        'forensic_testing': 'forensics',
        'forensic_validation': 'forensics',
        'osint_collection': 'forensics',
        'incident_response': 'forensics',
        
        # Domain
        'bim_integration': 'domain',
        'field_qaqc': 'domain',
    }
    
    for item in sorted(root.iterdir()):
        if item.name.startswith('__') or item.name.startswith('.'):
            continue
        if item.name == '__pycache__':
            continue
        if item.suffix == '.md':  # Skip markdown
            continue
            
        if item.is_dir():
            # Package module
            py_files = [f for f in item.rglob('*.py') if '__pycache__' not in str(f)]
            total_lines = 0
            file_list = []
            
            for f in py_files:
                file_list.append(f.name)
                try:
                    total_lines += len(f.read_text(encoding='utf-8', errors='ignore').splitlines())
                except:
                    pass
            
            category = CATEGORY_MAP.get(item.name, 'other')
            
            module_info = ModuleInfo(
                name=item.name,
                path=str(item.relative_to(root)),
                module_type='package',
                files=file_list,
                lines=total_lines,
                category=category
            )
            
            catalog['modules'][item.name] = asdict(module_info)
            catalog['metadata']['total_packages'] += 1
            catalog['metadata']['total_files'] += len(py_files)
            catalog['metadata']['total_lines'] += total_lines
            
            if category not in catalog['categories']:
                catalog['categories'][category] = []
            catalog['categories'][category].append(item.name)
            
        elif item.suffix == '.py':
            # Standalone module
            try:
                lines = len(item.read_text(encoding='utf-8', errors='ignore').splitlines())
            except:
                lines = 0
            
            category = CATEGORY_MAP.get(item.stem, 'other')
            
            module_info = ModuleInfo(
                name=item.stem,
                path=str(item.relative_to(root)),
                module_type='standalone',
                files=[item.name],
                lines=lines,
                category=category
            )
            
            catalog['modules'][item.stem] = asdict(module_info)
            catalog['metadata']['total_modules'] += 1
            catalog['metadata']['total_files'] += 1
            catalog['metadata']['total_lines'] += lines
            
            if category not in catalog['categories']:
                catalog['categories'][category] = []
            catalog['categories'][category].append(item.stem)
    
    return catalog


def generate_manifest(catalog: Dict[str, Any]) -> Dict[str, Any]:
    """Generate portable module manifest"""
    manifest = {
        'version': '1.0.0',
        'name': 'llm_logic_modules',
        'description': 'Comprehensive LLM module collection',
        'stats': catalog['metadata'],
        'categories': {},
    }
    
    for cat, modules in sorted(catalog['categories'].items()):
        manifest['categories'][cat] = {
            'count': len(modules),
            'modules': sorted(modules)
        }
    
    return manifest


if __name__ == '__main__':
    import sys
    
    # Default to parent's parent llm_logic
    llm_logic_path = Path(__file__).parent.parent.parent / 'llm_logic'
    
    if not llm_logic_path.exists():
        print(f"llm_logic not found at {llm_logic_path}")
        sys.exit(1)
    
    print(f"Scanning: {llm_logic_path}")
    catalog = scan_llm_logic(str(llm_logic_path))
    
    print(f"\n{'='*60}")
    print(f"LLM Logic Module Catalog")
    print(f"{'='*60}")
    print(f"Total Packages:  {catalog['metadata']['total_packages']}")
    print(f"Total Modules:   {catalog['metadata']['total_modules']}")
    print(f"Total Files:     {catalog['metadata']['total_files']}")
    print(f"Total Lines:     {catalog['metadata']['total_lines']:,}")
    print()
    
    print("Categories:")
    for cat, modules in sorted(catalog['categories'].items()):
        print(f"  {cat:20} ({len(modules):3} modules)")
    
    # Save manifest
    manifest = generate_manifest(catalog)
    manifest_path = Path(__file__).parent / 'module_manifest.json'
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)
    print(f"\nManifest saved to: {manifest_path}")
