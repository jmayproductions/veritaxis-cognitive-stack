# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Capability Graph
# ═══════════════════════════════════════════════════════════════════════════════
# Graph model of model capabilities and relationships.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Set, Tuple

from .schemas import (
    ModelProfile,
    CapabilityNode,
    CapabilityEdge,
    CognitiveClass,
)

logger = logging.getLogger(__name__)


class CapabilityGraph:
    """
    Graph representation of model capabilities and relationships.
    
    Nodes represent models, edges represent relationships:
    - Upgrade: Model B is a higher-tier version of Model A
    - Downgrade: Model B is a lower-tier version of Model A
    - Alternative: Model B is a similar-tier alternative to Model A
    - Complement: Model B complements Model A's weaknesses
    """
    
    def __init__(self):
        """Initialize capability graph."""
        self._nodes: Dict[str, CapabilityNode] = {}
        self._edges: List[CapabilityEdge] = []
    
    def build_from_profiles(self, profiles: Dict[str, ModelProfile]) -> None:
        """
        Build capability graph from model profiles.
        
        Args:
            profiles: Model profiles to build graph from
        """
        # Create nodes
        for model_id, profile in profiles.items():
            capabilities = self._extract_capabilities(profile)
            tier = profile.taxonomy.overall_tier
            
            node = CapabilityNode(
                model_id=model_id,
                capabilities=capabilities,
                tier=tier,
                edges=[],
            )
            
            self._nodes[model_id] = node
        
        # Create edges
        self._edges = []
        model_ids = list(profiles.keys())
        
        for i, model_a_id in enumerate(model_ids):
            for model_b_id in model_ids[i+1:]:
                edge = self._infer_relationship(
                    model_a_id,
                    model_b_id,
                    profiles[model_a_id],
                    profiles[model_b_id],
                )
                
                if edge:
                    self._edges.append(edge)
                    self._nodes[model_a_id].edges.append(edge)
                    # Create reverse edge
                    reverse_edge = self._reverse_edge(edge)
                    self._edges.append(reverse_edge)
                    self._nodes[model_b_id].edges.append(reverse_edge)
        
        logger.info(
            f"Built capability graph: {len(self._nodes)} nodes, "
            f"{len(self._edges)} edges"
        )
    
    def _extract_capabilities(self, profile: ModelProfile) -> Set[str]:
        """Extract capability set from profile."""
        capabilities = set()
        
        # Add specialization domains
        for domain in profile.dimensions.specialization_domains:
            capabilities.add(f"domain:{domain.value}")
        
        # Add capabilities
        if profile.capabilities.can_stream:
            capabilities.add("capability:streaming")
        if profile.capabilities.can_use_tools:
            capabilities.add("capability:tools")
        if profile.capabilities.can_process_vision:
            capabilities.add("capability:vision")
        if profile.capabilities.can_process_audio:
            capabilities.add("capability:audio")
        if profile.capabilities.can_generate_code:
            capabilities.add("capability:code_generation")
        
        # Add tier
        capabilities.add(f"tier:{profile.taxonomy.overall_tier}")
        
        # Add cognitive class
        capabilities.add(f"cognitive:{profile.taxonomy.cognitive_class.value}")
        
        return capabilities
    
    def _infer_relationship(
        self,
        model_a_id: str,
        model_b_id: str,
        profile_a: ModelProfile,
        profile_b: ModelProfile,
    ) -> Optional[CapabilityEdge]:
        """
        Infer relationship between two models.
        
        Returns:
            CapabilityEdge if relationship exists, None otherwise
        """
        # Check if same family (e.g., gpt-4 vs gpt-4-mini)
        same_family = profile_a.model_family == profile_b.model_family
        same_provider = profile_a.provider == profile_b.provider
        
        tier_a = profile_a.taxonomy.overall_tier
        tier_b = profile_b.taxonomy.overall_tier
        
        # Compute capability overlap
        caps_a = self._extract_capabilities(profile_a)
        caps_b = self._extract_capabilities(profile_b)
        overlap = len(caps_a & caps_b)
        union = len(caps_a | caps_b)
        similarity = overlap / union if union > 0 else 0.0
        
        # Only create edge if similarity >= 0.4
        if similarity < 0.4:
            return None
        
        # Determine relationship type
        if same_family and same_provider:
            if tier_b > tier_a:
                relationship = "upgrade"
                reasoning = f"{model_b_id} is a higher-tier version in the same family"
            elif tier_a > tier_b:
                relationship = "downgrade"
                reasoning = f"{model_b_id} is a lower-tier version in the same family"
            else:
                relationship = "alternative"
                reasoning = f"{model_b_id} is an alternative in the same family"
        elif similarity >= 0.7:
            if abs(tier_a - tier_b) <= 1:
                relationship = "alternative"
                reasoning = f"{model_b_id} is a similar-tier alternative"
            else:
                relationship = "complement"
                reasoning = f"{model_b_id} complements with different strengths"
        else:
            relationship = "complement"
            reasoning = f"{model_b_id} offers complementary capabilities"
        
        return CapabilityEdge(
            source_model=model_a_id,
            target_model=model_b_id,
            relationship_type=relationship,
            similarity_score=similarity,
            reasoning=reasoning,
        )
    
    def _reverse_edge(self, edge: CapabilityEdge) -> CapabilityEdge:
        """Create reverse edge."""
        # Reverse upgrade/downgrade relationships
        if edge.relationship_type == "upgrade":
            reverse_type = "downgrade"
            reverse_reasoning = edge.reasoning.replace("higher-tier", "lower-tier")
        elif edge.relationship_type == "downgrade":
            reverse_type = "upgrade"
            reverse_reasoning = edge.reasoning.replace("lower-tier", "higher-tier")
        else:
            reverse_type = edge.relationship_type
            reverse_reasoning = edge.reasoning
        
        return CapabilityEdge(
            source_model=edge.target_model,
            target_model=edge.source_model,
            relationship_type=reverse_type,
            similarity_score=edge.similarity_score,
            reasoning=reverse_reasoning,
        )
    
    def find_upgrades(self, model_id: str) -> List[str]:
        """
        Find upgrade paths from a model.
        
        Returns:
            List of model IDs that are upgrades
        """
        if model_id not in self._nodes:
            return []
        
        upgrades = []
        for edge in self._nodes[model_id].edges:
            if edge.relationship_type == "upgrade":
                upgrades.append(edge.target_model)
        
        return upgrades
    
    def find_downgrades(self, model_id: str) -> List[str]:
        """
        Find downgrade paths from a model.
        
        Returns:
            List of model IDs that are downgrades
        """
        if model_id not in self._nodes:
            return []
        
        downgrades = []
        for edge in self._nodes[model_id].edges:
            if edge.relationship_type == "downgrade":
                downgrades.append(edge.target_model)
        
        return downgrades
    
    def find_alternatives(self, model_id: str) -> List[Tuple[str, float]]:
        """
        Find alternative models.
        
        Returns:
            List of (model_id, similarity_score) tuples
        """
        if model_id not in self._nodes:
            return []
        
        alternatives = []
        for edge in self._nodes[model_id].edges:
            if edge.relationship_type == "alternative":
                alternatives.append((edge.target_model, edge.similarity_score))
        
        # Sort by similarity
        alternatives.sort(key=lambda x: x[1], reverse=True)
        
        return alternatives
    
    def find_complements(self, model_id: str) -> List[Tuple[str, float]]:
        """
        Find complementary models.
        
        Returns:
            List of (model_id, similarity_score) tuples
        """
        if model_id not in self._nodes:
            return []
        
        complements = []
        for edge in self._nodes[model_id].edges:
            if edge.relationship_type == "complement":
                complements.append((edge.target_model, edge.similarity_score))
        
        # Sort by similarity
        complements.sort(key=lambda x: x[1], reverse=True)
        
        return complements


__all__ = ["CapabilityGraph"]
