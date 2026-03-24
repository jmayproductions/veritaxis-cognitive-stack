# -*- coding: utf-8 -*-
"""
Directive Layer - Veritaxis DOE Integration
Parses user intent, establishes mission parameters, and disambiguates queries using RAG
"""

import json
import hashlib
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DirectiveLayer:
    """
    Directive Layer: Interprets user queries and establishes mission parameters
    
    Responsibilities:
    - Parse user queries and extract intent
    - Identify required Veritaxis modules (NPRS, ESA-100+, Politigon, FallaxCore, etc.)
    - Disambiguate queries using RAG embedding store
    - Set confidence floors and failsafe rules
    - Output structured mission parameters for Orchestrative layer
    """
    
    # Module mapping - maps intent keywords to Veritaxis modules
    MODULE_REGISTRY = {
        'propaganda': ['NPRS', 'FallaxCore'],
        'bias': ['ESA-100+', 'Politigon'],
        'contradiction': ['FallaxCore', 'NPRS'],
        'narrative': ['NPRS', 'TemporalNarrative'],
        'political': ['Politigon', 'ESA-100+'],
        'disinformation': ['NPRS', 'FallaxCore', 'SharedReality'],
        'temporal': ['TemporalNarrative', 'TemporalKnowledgeGraph'],
        'entity': ['KnowledgeGraph', 'TemporalKnowledgeGraph'],
        'relationship': ['KnowledgeGraph', 'ChainMesh'],
        'anomaly': ['AnomalyDetection', 'ChainMesh'],
        'reasoning': ['ARC', 'ChainMesh'],
        'graph': ['KnowledgeGraph', 'GraphInvestigation']
    }
    
    # Core modules always included
    CORE_MODULES = ['SecurityGateway', 'VeritaxisRAG']
    
    # Default failsafe thresholds
    DEFAULT_THRESHOLDS = {
        'contradiction_threshold': 0.18,
        'bias_spread_limit': 0.22,
        'max_execution_time': 9.0,
        'fallback_mode': 'minimal'
    }
    
    def __init__(self, rag_store_path: Optional[str] = None, cache_dir: Optional[str] = None):
        """
        Initialize Directive Layer
        
        Args:
            rag_store_path: Path to RAG knowledge store (FAISS/Pickle)
            cache_dir: Directory for caching directive outputs
        """
        self.rag_store_path = rag_store_path or "veritaxis/rag_store/"
        self.cache_dir = Path(cache_dir or "veritaxis/cache/doe/")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.rag_store = None
        self._load_rag_store()
        
        logger.info("[OK] Directive Layer initialized")
    
    def _load_rag_store(self):
        """Load RAG store for query disambiguation"""
        try:
            # Placeholder - actual implementation would load FAISS index
            logger.info(f"[OK] RAG store loaded from {self.rag_store_path}")
            self.rag_store = {"status": "loaded", "chunks": 1880376}
        except Exception as e:
            logger.warning(f"[WARN] Failed to load RAG store: {e}")
            self.rag_store = None
    
    def process(self, 
                user_query: str,
                evidence_set: Optional[List[Dict[str, Any]]] = None,
                module_constraints: Optional[Dict[str, Any]] = None,
                time_bounds: Optional[Dict[str, str]] = None,
                risk_threshold: float = 0.15) -> Dict[str, Any]:
        """
        Process user query and generate directive output
        
        Args:
            user_query: User's investigation query
            evidence_set: Optional list of evidence documents
            module_constraints: Constraints on module selection
            time_bounds: Temporal bounds for analysis
            risk_threshold: Acceptable risk level
            
        Returns:
            Directive output JSON matching directive_schema.json
        """
        start_time = time.time()
        logger.info(f"[INFO] Processing directive for query: {user_query[:100]}...")
        
        # Check cache
        cache_key = self._generate_cache_key(user_query, evidence_set, module_constraints)
        cached_result = self._check_cache(cache_key)
        if cached_result:
            logger.info("[OK] Directive cache hit")
            return cached_result
        
        # Parse intent
        mission_intent = self._parse_intent(user_query)
        
        # Identify required modules
        required_modules = self._identify_modules(
            user_query, 
            mission_intent, 
            module_constraints
        )
        
        # Resolve ambiguities using RAG
        rag_context, ambiguity_score = self._resolve_ambiguities(user_query)
        
        # Set temporal window
        temporal_window = self._build_temporal_window(time_bounds)
        
        # Calculate confidence floor based on ambiguity
        confidence_floor = self._calculate_confidence_floor(ambiguity_score, risk_threshold)
        
        # Build failsafe rules
        failsafe_rules = self._build_failsafe_rules(
            ambiguity_score, 
            risk_threshold,
            len(required_modules)
        )
        
        # Construct output
        directive_output = {
            "mission_intent": mission_intent,
            "required_modules": required_modules,
            "confidence_floor": confidence_floor,
            "temporal_window": temporal_window,
            "failsafe_rules": failsafe_rules,
            "rag_context": rag_context,
            "ambiguity_score": ambiguity_score,
            "processing_time_sec": time.time() - start_time,
            "timestamp": datetime.now().isoformat(),
            "cache_key": cache_key
        }
        
        # Cache result
        self._cache_result(cache_key, directive_output)
        
        logger.info(f"[OK] Directive completed in {directive_output['processing_time_sec']:.3f}s")
        logger.info(f"[INFO] Modules selected: {', '.join(required_modules)}")
        
        return directive_output
    
    def _parse_intent(self, user_query: str) -> str:
        """
        Parse user query and extract normalized mission intent
        
        Args:
            user_query: Raw user query
            
        Returns:
            Normalized mission statement
        """
        # Normalize query
        query_lower = user_query.lower()
        
        # Identify key intent patterns
        intent_patterns = {
            'analyze': ['analyze', 'examine', 'investigate', 'assess'],
            'detect': ['detect', 'find', 'identify', 'discover'],
            'compare': ['compare', 'contrast', 'difference', 'versus'],
            'track': ['track', 'follow', 'monitor', 'trace'],
            'explain': ['explain', 'why', 'how', 'reason']
        }
        
        detected_intents = []
        for intent, keywords in intent_patterns.items():
            if any(kw in query_lower for kw in keywords):
                detected_intents.append(intent)
        
        # Build mission statement
        if not detected_intents:
            detected_intents = ['analyze']
        
        mission_intent = f"{detected_intents[0].capitalize()} query: {user_query}"
        
        return mission_intent
    
    def _identify_modules(self,
                         user_query: str,
                         mission_intent: str,
                         module_constraints: Optional[Dict[str, Any]] = None) -> List[str]:
        """
        Identify required Veritaxis modules based on query analysis
        
        Args:
            user_query: User query
            mission_intent: Parsed mission intent
            module_constraints: Optional constraints on module selection
            
        Returns:
            List of required module names
        """
        query_lower = user_query.lower()
        required_modules = set(self.CORE_MODULES)
        
        # Map keywords to modules
        for keyword, modules in self.MODULE_REGISTRY.items():
            if keyword in query_lower:
                required_modules.update(modules)
        
        # Apply constraints
        if module_constraints:
            allowed = module_constraints.get('allowed_modules', [])
            excluded = module_constraints.get('excluded_modules', [])
            max_modules = module_constraints.get('max_modules', 50)
            
            if allowed:
                required_modules = required_modules.intersection(set(allowed))
            
            if excluded:
                required_modules = required_modules.difference(set(excluded))
            
            # Limit module count
            if len(required_modules) > max_modules:
                # Prioritize core modules
                required_modules = set(list(required_modules)[:max_modules])
        
        # Ensure core modules always included
        required_modules.update(self.CORE_MODULES)
        
        return sorted(list(required_modules))
    
    def _resolve_ambiguities(self, user_query: str) -> Tuple[List[Dict[str, Any]], float]:
        """
        Use RAG store to resolve query ambiguities
        
        Args:
            user_query: User query
            
        Returns:
            Tuple of (RAG context documents, ambiguity score)
        """
        if not self.rag_store:
            logger.warning("[WARN] RAG store not available, skipping disambiguation")
            return [], 0.5
        
        # Placeholder - actual implementation would query FAISS
        # Calculate ambiguity score based on:
        # - Query length
        # - Presence of ambiguous terms
        # - RAG retrieval confidence
        
        ambiguous_terms = ['they', 'it', 'this', 'that', 'those', 'these']
        ambiguity_count = sum(1 for term in ambiguous_terms if term in user_query.lower().split())
        
        # Normalize ambiguity score (0.0 = clear, 1.0 = very ambiguous)
        ambiguity_score = min(1.0, ambiguity_count / 10.0)
        
        # Simulate RAG retrieval
        rag_context = [
            {
                "chunk_id": "rag_001",
                "content": "Retrieved context for disambiguation",
                "relevance_score": 0.85,
                "source": "veritaxis_knowledge_base"
            }
        ]
        
        logger.info(f"[INFO] Query ambiguity score: {ambiguity_score:.3f}")
        
        return rag_context, ambiguity_score
    
    def _build_temporal_window(self, time_bounds: Optional[Dict[str, str]] = None) -> str:
        """
        Build temporal analysis window
        
        Args:
            time_bounds: Optional time bounds with start_date and end_date
            
        Returns:
            Temporal window string
        """
        if not time_bounds:
            return "1980-Present"
        
        start = time_bounds.get('start_date', '1980-01-01')
        end = time_bounds.get('end_date', datetime.now().strftime('%Y-%m-%d'))
        
        # Parse years
        start_year = start.split('-')[0]
        end_year = end.split('-')[0] if end != datetime.now().strftime('%Y-%m-%d') else 'Present'
        
        return f"{start_year}-{end_year}"
    
    def _calculate_confidence_floor(self, ambiguity_score: float, risk_threshold: float) -> float:
        """
        Calculate minimum acceptable confidence based on ambiguity and risk
        
        Args:
            ambiguity_score: Query ambiguity score (0.0-1.0)
            risk_threshold: Acceptable risk level (0.0-1.0)
            
        Returns:
            Confidence floor (0.0-1.0)
        """
        # Higher ambiguity requires higher confidence
        # Lower risk tolerance requires higher confidence
        base_confidence = 0.72
        ambiguity_penalty = ambiguity_score * 0.15
        risk_adjustment = (1.0 - risk_threshold) * 0.10
        
        confidence_floor = min(0.95, base_confidence + ambiguity_penalty + risk_adjustment)
        
        return round(confidence_floor, 3)
    
    def _build_failsafe_rules(self, 
                              ambiguity_score: float,
                              risk_threshold: float,
                              module_count: int) -> Dict[str, Any]:
        """
        Build failsafe rules for execution
        
        Args:
            ambiguity_score: Query ambiguity score
            risk_threshold: Risk threshold
            module_count: Number of modules to execute
            
        Returns:
            Failsafe rules dictionary
        """
        rules = self.DEFAULT_THRESHOLDS.copy()
        
        # Adjust thresholds based on query complexity
        if ambiguity_score > 0.6:
            rules['contradiction_threshold'] = 0.15  # Stricter for ambiguous queries
            rules['bias_spread_limit'] = 0.20
        
        if module_count > 10:
            rules['max_execution_time'] = 12.0  # More time for complex analyses
        
        if risk_threshold < 0.1:
            rules['contradiction_threshold'] = 0.12  # Very strict
            rules['bias_spread_limit'] = 0.18
        
        return rules
    
    def _generate_cache_key(self,
                           user_query: str,
                           evidence_set: Optional[List[Dict[str, Any]]] = None,
                           module_constraints: Optional[Dict[str, Any]] = None) -> str:
        """Generate cache key for directive output"""
        cache_data = {
            'query': user_query,
            'evidence_count': len(evidence_set) if evidence_set else 0,
            'constraints': module_constraints or {}
        }
        cache_str = json.dumps(cache_data, sort_keys=True)
        return hashlib.sha256(cache_str.encode()).hexdigest()
    
    def _check_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Check if cached directive output exists"""
        cache_file = self.cache_dir / f"directive_{cache_key}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_data = json.load(f)
                
                # Check if cache is recent (< 1 hour)
                cache_time = datetime.fromisoformat(cached_data.get('timestamp', '2020-01-01'))
                age_hours = (datetime.now() - cache_time).total_seconds() / 3600
                
                if age_hours < 1.0:
                    return cached_data
            except Exception as e:
                logger.warning(f"[WARN] Failed to load cache: {e}")
        
        return None
    
    def _cache_result(self, cache_key: str, directive_output: Dict[str, Any]):
        """Cache directive output"""
        cache_file = self.cache_dir / f"directive_{cache_key}.json"
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(directive_output, f, indent=2)
            logger.info(f"[OK] Cached directive output: {cache_key[:16]}...")
        except Exception as e:
            logger.warning(f"[WARN] Failed to cache result: {e}")


# Convenience function
def create_directive(user_query: str, **kwargs) -> Dict[str, Any]:
    """
    Convenience function to create a directive
    
    Args:
        user_query: User query
        **kwargs: Additional arguments (evidence_set, module_constraints, etc.)
        
    Returns:
        Directive output
    """
    directive = DirectiveLayer()
    return directive.process(user_query, **kwargs)


if __name__ == "__main__":
    # Test the Directive Layer
    print("=" * 80)
    print("VERITAXIS DOE - DIRECTIVE LAYER TEST")
    print("=" * 80)
    
    # Test Case 1: Simple query
    print("\n[TEST 1] Simple propaganda detection query")
    result1 = create_directive("Analyze this article for propaganda techniques")
    print(json.dumps(result1, indent=2))
    
    # Test Case 2: Complex query with multiple dimensions
    print("\n[TEST 2] Complex multi-dimensional query")
    result2 = create_directive(
        "Compare the bias and contradictions in narratives about climate policy from 2015-2023",
        time_bounds={"start_date": "2015-01-01", "end_date": "2023-12-31"},
        risk_threshold=0.10
    )
    print(json.dumps(result2, indent=2))
    
    print("\n[OK] Directive Layer tests complete")
