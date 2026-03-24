"""
Decision Lineage Tracking (7th Lineage Type)

Tracks complete decision lifecycle:
- Decision initiation and context
- Policy evaluation process
- Decision making and rationale
- Decision execution and actions
- Decision review and outcomes

Integration: GovernanceRouter, PolicyEngine
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
import asyncio

from .lineage import LineageTracker
from .schemas import LineageType, LineageNode, DecisionType, RiskLevel


class DecisionLogger:
    """
    Decision lifecycle lineage tracking (7th lineage type).
    
    Tracks the complete journey of governance decisions from initiation
    through policy evaluation, decision making, execution, and review.
    
    Lineage stages:
    1. decision_initiated - Decision process started
    2. policies_evaluated - Policies evaluated for decision
    3. decision_made - Final decision reached
    4. decision_executed - Decision actions executed
    5. decision_reviewed - Decision reviewed/validated
    
    Integration with GovernanceRouter:
    - Tracks all governance decisions
    - Records policy evaluation results
    - Captures decision rationale and confidence
    - Links to request, model, and output lineage
    """
    
    def __init__(self, max_depth: int = 50):
        """
        Initialize decision logger.
        
        Args:
            max_depth: Maximum depth for lineage graph traversal
        """
        self._tracker = LineageTracker(
            max_depth=max_depth,
            enable_checksums=True
        )
        self._lock = asyncio.Lock()
    
    async def track_decision_initiated(
        self,
        decision_id: str,
        request_id: str,
        decision_type: str,
        context: Dict[str, Any],
        initiator: str,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track decision initiation event.
        
        Args:
            decision_id: Unique decision ID
            request_id: Associated request ID
            decision_type: Type of decision being made
            context: Decision context (request data, user info, etc.)
            initiator: Who/what initiated the decision
            parent_node_id: Optional parent node ID (e.g., from request lineage)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "request_id": request_id,
                "decision_type": decision_type,
                "initiator": initiator,
                "context": context
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.DECISION,
                entity_type="decision_initiated",
                entity_id=decision_id,
                metadata=metadata,
                source="governance_router",
                operation="initiate_decision"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_policies_evaluated(
        self,
        decision_id: str,
        policies_evaluated: List[str],
        policies_triggered: List[str],
        evaluation_results: Dict[str, Any],
        evaluation_time_ms: float,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track policy evaluation event.
        
        Args:
            decision_id: Unique decision ID
            policies_evaluated: List of policy IDs evaluated
            policies_triggered: List of policy IDs triggered
            evaluation_results: Results from policy evaluation
            evaluation_time_ms: Evaluation time in milliseconds
            parent_node_id: Parent node ID (from decision_initiated)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "policies_evaluated": policies_evaluated,
                "policies_evaluated_count": len(policies_evaluated),
                "policies_triggered": policies_triggered,
                "policies_triggered_count": len(policies_triggered),
                "evaluation_results": evaluation_results,
                "evaluation_time_ms": evaluation_time_ms
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.DECISION,
                entity_type="policies_evaluated",
                entity_id=decision_id,
                metadata=metadata,
                source="policy_engine",
                operation="evaluate_policies"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_decision_made(
        self,
        decision_id: str,
        decision: DecisionType,
        rationale: str,
        confidence: float,
        risk_level: RiskLevel,
        factors: Dict[str, Any],
        decision_maker: str,
        decision_maker_type: str,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track decision making event.
        
        Args:
            decision_id: Unique decision ID
            decision: Final decision (ALLOW, DENY, REVIEW, etc.)
            rationale: Human-readable rationale
            confidence: Confidence in decision (0.0-1.0)
            risk_level: Risk level assessment
            factors: Factors that influenced decision
            decision_maker: Who/what made the decision
            decision_maker_type: Type of decision maker (human, ai, policy)
            parent_node_id: Parent node ID (from policies_evaluated)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "decision": decision.value,
                "rationale": rationale,
                "confidence": confidence,
                "risk_level": risk_level.value,
                "factors": factors,
                "decision_maker": decision_maker,
                "decision_maker_type": decision_maker_type
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.DECISION,
                entity_type="decision_made",
                entity_id=decision_id,
                metadata=metadata,
                source="governance_router",
                operation="make_decision"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_decision_executed(
        self,
        decision_id: str,
        actions_taken: List[str],
        execution_results: Dict[str, Any],
        execution_time_ms: float,
        execution_status: str,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track decision execution event.
        
        Args:
            decision_id: Unique decision ID
            actions_taken: List of actions executed
            execution_results: Results from action execution
            execution_time_ms: Execution time in milliseconds
            execution_status: Execution status (success, partial, failed)
            parent_node_id: Parent node ID (from decision_made)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "actions_taken": actions_taken,
                "action_count": len(actions_taken),
                "execution_results": execution_results,
                "execution_time_ms": execution_time_ms,
                "execution_status": execution_status
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.DECISION,
                entity_type="decision_executed",
                entity_id=decision_id,
                metadata=metadata,
                source="decision_executor",
                operation="execute_decision"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_decision_reviewed(
        self,
        decision_id: str,
        reviewer: str,
        reviewer_type: str,
        review_outcome: str,
        review_comments: Optional[str] = None,
        overridden: bool = False,
        new_decision: Optional[DecisionType] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track decision review event.
        
        Args:
            decision_id: Unique decision ID
            reviewer: Who reviewed the decision
            reviewer_type: Type of reviewer (human, automated, audit)
            review_outcome: Outcome of review (approved, rejected, modified)
            review_comments: Optional review comments
            overridden: Whether decision was overridden
            new_decision: New decision if overridden
            parent_node_id: Parent node ID (from decision_executed)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "reviewer": reviewer,
                "reviewer_type": reviewer_type,
                "review_outcome": review_outcome,
                "review_comments": review_comments,
                "overridden": overridden
            }
            
            if new_decision:
                metadata["new_decision"] = new_decision.value
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.DECISION,
                entity_type="decision_reviewed",
                entity_id=decision_id,
                metadata=metadata,
                source="decision_reviewer",
                operation="review_decision"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def get_decision_lineage(
        self,
        decision_id: str
    ) -> Dict[str, Any]:
        """
        Get complete lineage for a decision.
        
        Args:
            decision_id: Decision ID
            
        Returns:
            Dictionary with:
            - graph: Complete lineage graph
            - timeline: Chronological list of stages
            - decision: Final decision made
            - rationale: Decision rationale
            - policies_triggered: Policies that influenced decision
            - execution_status: Whether decision was executed
            - reviewed: Whether decision was reviewed
        """
        async with self._lock:
            graph = await self._tracker.get_lineage(decision_id)
            
            # Build timeline and extract key info
            timeline = []
            decision = None
            rationale = None
            policies_triggered = []
            execution_status = None
            reviewed = False
            
            if graph and graph.nodes:
                # Sort nodes by timestamp
                sorted_nodes = sorted(
                    graph.nodes.values(),
                    key=lambda n: n.timestamp
                )
                
                for node in sorted_nodes:
                    timeline.append({
                        "stage": node.entity_type,
                        "timestamp": node.timestamp.isoformat(),
                        "metadata": node.metadata
                    })
                    
                    # Extract decision info
                    if node.entity_type == "decision_made":
                        if "decision" in node.metadata:
                            decision = node.metadata["decision"]
                        if "rationale" in node.metadata:
                            rationale = node.metadata["rationale"]
                    
                    # Extract policy info
                    if node.entity_type == "policies_evaluated":
                        if "policies_triggered" in node.metadata:
                            policies_triggered = node.metadata["policies_triggered"]
                    
                    # Extract execution info
                    if node.entity_type == "decision_executed":
                        if "execution_status" in node.metadata:
                            execution_status = node.metadata["execution_status"]
                    
                    # Check if reviewed
                    if node.entity_type == "decision_reviewed":
                        reviewed = True
            
            return {
                "graph": graph,
                "timeline": timeline,
                "decision": decision,
                "rationale": rationale,
                "policies_triggered": policies_triggered,
                "policies_triggered_count": len(policies_triggered),
                "execution_status": execution_status,
                "reviewed": reviewed
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get decision lineage statistics.
        
        Returns:
            Dictionary with lineage statistics
        """
        return self._tracker.get_statistics()
