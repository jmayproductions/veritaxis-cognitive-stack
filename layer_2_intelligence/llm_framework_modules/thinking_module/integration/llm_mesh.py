"""
LLM-Enhanced Mesh Engine

Extends the ThinkingMeshEngine with LLM capabilities for:
- LLM-based output fusion
- Semantic similarity routing
- Dynamic module selection
- Cross-module reasoning
"""

from typing import List, Dict, Any, Optional, Tuple
import asyncio
import sys
import os

# Add LLM_FRAMEWORK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'LLM_FRAMEWORK'))

from ..core.base import ThinkingModule, ThinkingOutput, Contradiction
from ..mesh_engine.orchestrator import ThinkingMeshEngine
from .llm_base import LLMThinkingModule, LLMThinkingConfig

try:
    from llm import LLMGateway, GatewayConfig, Message
    from embeddings import EmbeddingManager, EmbeddingConfig
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False


class LLMMeshEngine(ThinkingMeshEngine):
    """
    Enhanced mesh engine with LLM capabilities.
    
    Features:
    - LLM-based output fusion (not just weighted average)
    - Semantic routing to best module for a query
    - Cross-module contradiction resolution
    - Meta-reasoning about module outputs
    """
    
    def __init__(
        self,
        modules: Optional[List[ThinkingModule]] = None,
        llm_config: Optional[LLMThinkingConfig] = None
    ):
        """
        Initialize the LLM mesh engine.
        
        Args:
            modules: List of thinking modules
            llm_config: Configuration for LLM operations
        """
        super().__init__(modules)
        
        if not LLM_AVAILABLE:
            raise ImportError("LLM_FRAMEWORK not available")
        
        self.llm_config = llm_config or LLMThinkingConfig()
        self._gateway: Optional[LLMGateway] = None
        self._embedding_manager: Optional[EmbeddingManager] = None
        self._module_descriptions: Dict[str, str] = {}
        self._module_embeddings: Dict[str, List[float]] = {}
        
        # Initialize module descriptions
        self._init_module_descriptions()
    
    @property
    def gateway(self) -> LLMGateway:
        """Lazy-load LLM gateway."""
        if self._gateway is None:
            config = GatewayConfig(
                default_provider=self.llm_config.provider,
                default_model=self.llm_config.model,
                enable_caching=True,
            )
            self._gateway = LLMGateway(config=config)
        return self._gateway
    
    @property
    def embedding_manager(self) -> EmbeddingManager:
        """Lazy-load embedding manager."""
        if self._embedding_manager is None:
            config = EmbeddingConfig(
                provider="sentence-transformers",
                model_name=self.llm_config.embedding_model,
                cache_enabled=True,
            )
            self._embedding_manager = EmbeddingManager(config)
        return self._embedding_manager
    
    def _init_module_descriptions(self) -> None:
        """Initialize descriptions for each module."""
        # Default descriptions based on module names
        default_descriptions = {
            "QuantumThinking": "Explores multiple possibilities simultaneously using superposition and interference",
            "CriticalThinking": "Evidence-based reasoning with bias detection and logical analysis",
            "LateralThinking": "Creative problem-solving through unconventional approaches",
            "SystemsThinking": "Holistic analysis of interconnections and feedback loops",
            "ProbabilisticThinking": "Bayesian reasoning with uncertainty quantification",
            "BinaryThinking": "Clear true/false classification and logical operations",
            "RecursiveThinking": "Self-referential reasoning with meta-cognition",
            "DialecticalThinking": "Thesis-antithesis-synthesis reasoning",
            "AbductiveThinking": "Inference to the best explanation",
            "AnalogicalThinking": "Cross-domain reasoning through pattern transfer",
            "EthicalThinking": "Moral reasoning and value alignment",
            "TemporalThinking": "Time-based analysis and trend prediction",
            "AdversarialThinking": "Detecting manipulation and adversarial patterns",
        }
        
        for module in self.modules:
            if module.name in default_descriptions:
                self._module_descriptions[module.name] = default_descriptions[module.name]
            else:
                self._module_descriptions[module.name] = f"Reasoning module: {module.name}"
    
    async def _compute_module_embeddings(self) -> None:
        """Compute embeddings for module descriptions."""
        for name, description in self._module_descriptions.items():
            if name not in self._module_embeddings:
                embedding = await self.embedding_manager.embed(description)
                self._module_embeddings[name] = embedding
    
    async def route_to_best_module(
        self,
        query: str,
        top_k: int = 1
    ) -> List[Tuple[ThinkingModule, float]]:
        """
        Route a query to the most suitable module(s) based on semantic similarity.
        
        Args:
            query: The input query
            top_k: Number of modules to return
            
        Returns:
            List of (module, score) tuples sorted by relevance
        """
        await self._compute_module_embeddings()
        
        query_embedding = await self.embedding_manager.embed(query)
        
        scores = []
        for module in self.modules:
            if module.name in self._module_embeddings:
                similarity = self.embedding_manager.similarity(
                    query_embedding,
                    self._module_embeddings[module.name]
                )
                scores.append((module, similarity))
        
        # Sort by similarity
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]
    
    async def reason_with_routing(
        self,
        input_data: Any,
        auto_select: bool = True,
        top_k: int = 3
    ) -> ThinkingOutput:
        """
        Reason using automatically selected modules.
        
        Args:
            input_data: Input to process
            auto_select: Whether to auto-select modules based on query
            top_k: Number of modules to use
            
        Returns:
            Fused output from selected modules
        """
        if auto_select and isinstance(input_data, str):
            selected = await self.route_to_best_module(input_data, top_k=top_k)
            modules_to_use = [m for m, _ in selected]
        else:
            modules_to_use = self.modules
        
        # Ingest into selected modules
        for module in modules_to_use:
            module.ingest(input_data)
        
        # Run reasoning
        outputs = {}
        for module in modules_to_use:
            if isinstance(module, LLMThinkingModule):
                outputs[module.name] = await module.reason_async()
            else:
                outputs[module.name] = module.reason()
        
        # Fuse using LLM
        return await self.fuse_with_llm(outputs)
    
    async def fuse_with_llm(
        self,
        outputs: Dict[str, ThinkingOutput]
    ) -> ThinkingOutput:
        """
        Use LLM to intelligently fuse outputs from multiple modules.
        
        Args:
            outputs: Dictionary of module outputs
            
        Returns:
            Fused ThinkingOutput
        """
        if not outputs:
            return ThinkingOutput(
                module_name="LLMMesh_empty",
                belief_updates={},
                contradictions=[],
                insights=["No module outputs to fuse"],
            )
        
        # Build fusion prompt
        output_summaries = []
        for name, output in outputs.items():
            summary = f"""
### {name}
**Belief Updates:**
{self._format_beliefs(output.belief_updates)}

**Key Insights:**
{self._format_insights(output.insights)}

**Contradictions Found:** {len(output.contradictions)}
"""
            output_summaries.append(summary)
        
        fusion_prompt = f"""You are a meta-reasoning system that synthesizes insights from multiple thinking modules.

## Module Outputs:
{''.join(output_summaries)}

## Your Task:
1. Identify areas of **consensus** (beliefs supported by multiple modules)
2. Identify areas of **disagreement** (conflicting beliefs)
3. Synthesize a **unified belief set** with confidence scores
4. Generate **meta-insights** that emerge from combining perspectives
5. Note any **cross-module contradictions**

Respond with a JSON structure:
```json
{{
    "unified_beliefs": {{"claim": confidence, ...}},
    "consensus_claims": ["claim1", "claim2", ...],
    "disagreements": [{{"claim": "...", "modules": ["mod1", "mod2"], "resolution": "..."}}],
    "meta_insights": ["insight1", "insight2", ...],
    "cross_contradictions": [{{"belief_a": "...", "belief_b": "...", "severity": 0.0-1.0}}],
    "confidence_in_fusion": 0.0-1.0
}}
```"""

        messages = [
            Message(role="system", content="You are an expert meta-reasoning system."),
            Message(role="user", content=fusion_prompt),
        ]
        
        response = await self.gateway.complete(messages=messages)
        
        return self._parse_fusion_response(response.content, outputs)
    
    def _format_beliefs(self, beliefs: Dict[str, float]) -> str:
        """Format beliefs for prompt."""
        if not beliefs:
            return "- None"
        return "\n".join([f"- {k}: {v:.2f}" for k, v in list(beliefs.items())[:5]])
    
    def _format_insights(self, insights: List[str]) -> str:
        """Format insights for prompt."""
        if not insights:
            return "- None"
        return "\n".join([f"- {i}" for i in insights[:3]])
    
    def _parse_fusion_response(
        self,
        response: str,
        original_outputs: Dict[str, ThinkingOutput]
    ) -> ThinkingOutput:
        """Parse LLM fusion response into ThinkingOutput."""
        import json
        import re
        
        # Try to extract JSON from response
        unified_beliefs = {}
        meta_insights = []
        cross_contradictions = []
        
        try:
            # Find JSON block
            json_match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(1))
                unified_beliefs = parsed.get("unified_beliefs", {})
                meta_insights = parsed.get("meta_insights", [])
                
                for cc in parsed.get("cross_contradictions", []):
                    cross_contradictions.append(Contradiction(
                        belief_a=cc.get("belief_a", ""),
                        belief_b=cc.get("belief_b", ""),
                        severity=cc.get("severity", 0.5),
                        explanation="Cross-module contradiction"
                    ))
        except (json.JSONDecodeError, AttributeError):
            # Fallback: combine beliefs from all modules
            for output in original_outputs.values():
                for claim, conf in output.belief_updates.items():
                    if claim not in unified_beliefs:
                        unified_beliefs[claim] = []
                    unified_beliefs[claim].append(conf)
            
            unified_beliefs = {
                k: sum(v) / len(v) for k, v in unified_beliefs.items()
            }
            meta_insights = [response[:500]]
        
        # Collect all contradictions
        all_contradictions = list(cross_contradictions)
        for output in original_outputs.values():
            all_contradictions.extend(output.contradictions)
        
        return ThinkingOutput(
            module_name="LLMMesh_fused",
            belief_updates=unified_beliefs,
            contradictions=all_contradictions,
            insights=meta_insights or [f"Fused from {len(original_outputs)} modules"],
            metadata={
                "source_modules": list(original_outputs.keys()),
                "fusion_method": "llm_synthesis",
            }
        )
    
    async def resolve_contradiction(
        self,
        contradiction: Contradiction,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Use LLM to resolve a contradiction between beliefs.
        
        Args:
            contradiction: The contradiction to resolve
            context: Additional context
            
        Returns:
            Resolution with explanation and recommended belief updates
        """
        resolution_prompt = f"""Analyze and resolve this contradiction:

**Belief A:** {contradiction.belief_a}
**Belief B:** {contradiction.belief_b}
**Severity:** {contradiction.severity}

{f'Context: {context}' if context else ''}

Provide:
1. Analysis of why these might appear contradictory
2. Whether they are truly contradictory or compatible
3. If contradictory, which belief should be preferred and why
4. Recommended confidence adjustments

Respond with JSON:
```json
{{
    "truly_contradictory": true/false,
    "preferred_belief": "A" or "B" or "both",
    "explanation": "...",
    "belief_a_adjustment": -0.3 to 0.3,
    "belief_b_adjustment": -0.3 to 0.3,
    "synthesis": "optional synthesized belief if compatible"
}}
```"""

        messages = [
            Message(role="system", content="You are an expert in logical reasoning and contradiction resolution."),
            Message(role="user", content=resolution_prompt),
        ]
        
        response = await self.gateway.complete(messages=messages)
        
        # Parse response
        import json
        import re
        
        try:
            json_match = re.search(r'```json\s*(.*?)\s*```', response.content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))
        except:
            pass
        
        return {
            "truly_contradictory": True,
            "explanation": response.content,
            "preferred_belief": "unknown",
        }
    
    async def reason_mesh_async(
        self,
        execution_mode: str = "parallel"
    ) -> ThinkingOutput:
        """
        Async version of mesh reasoning.
        
        Args:
            execution_mode: "parallel" or "sequential"
            
        Returns:
            Fused output from all modules
        """
        if execution_mode == "parallel":
            outputs = await self._reason_parallel_async()
        else:
            outputs = await self._reason_sequential_async()
        
        return await self.fuse_with_llm(outputs)
    
    async def _reason_parallel_async(self) -> Dict[str, ThinkingOutput]:
        """Run all modules in parallel (async)."""
        tasks = []
        for module in self.modules:
            if isinstance(module, LLMThinkingModule):
                tasks.append(module.reason_async())
            else:
                # Wrap sync modules
                tasks.append(asyncio.to_thread(module.reason))
        
        results = await asyncio.gather(*tasks)
        
        return {
            module.name: result
            for module, result in zip(self.modules, results)
        }
    
    async def _reason_sequential_async(self) -> Dict[str, ThinkingOutput]:
        """Run modules sequentially."""
        results = {}
        previous_output = None
        
        for module in self.modules:
            if previous_output:
                context = {
                    "previous_module": previous_output.module_name,
                    "previous_beliefs": previous_output.belief_updates,
                }
                module.ingest(previous_output.belief_updates, context)
            
            if isinstance(module, LLMThinkingModule):
                output = await module.reason_async()
            else:
                output = module.reason()
            
            results[module.name] = output
            previous_output = output
        
        return results
    
    def reason_mesh(self, execution_mode: str = "parallel") -> ThinkingOutput:
        """Synchronous wrapper for mesh reasoning."""
        return asyncio.run(self.reason_mesh_async(execution_mode))


def create_llm_mesh(*module_names: str, llm_config: Optional[LLMThinkingConfig] = None) -> LLMMeshEngine:
    """
    Factory function to create an LLM mesh with specified modules.
    
    Args:
        module_names: Names of thinking modules to include
        llm_config: LLM configuration
        
    Returns:
        Configured LLMMeshEngine
    """
    from ..thinking_types.quantum_thinking import QuantumThinkingModule
    from ..thinking_types.advanced_thinking import (
        CriticalThinkingModule,
        LateralThinkingModule,
        SystemsThinkingModule,
        ProbabilisticThinkingModule,
    )
    from ..thinking_types.more_thinking import (
        BinaryThinkingModule,
        RecursiveThinkingModule,
        DialecticalThinkingModule,
        AbductiveThinkingModule,
        AnalogicalThinkingModule,
    )
    
    module_map = {
        "quantum": QuantumThinkingModule,
        "critical": CriticalThinkingModule,
        "lateral": LateralThinkingModule,
        "systems": SystemsThinkingModule,
        "probabilistic": ProbabilisticThinkingModule,
        "binary": BinaryThinkingModule,
        "recursive": RecursiveThinkingModule,
        "dialectical": DialecticalThinkingModule,
        "abductive": AbductiveThinkingModule,
        "analogical": AnalogicalThinkingModule,
    }
    
    modules = []
    for name in module_names:
        name_lower = name.lower()
        if name_lower in module_map:
            modules.append(module_map[name_lower]())
    
    return LLMMeshEngine(modules=modules, llm_config=llm_config)
