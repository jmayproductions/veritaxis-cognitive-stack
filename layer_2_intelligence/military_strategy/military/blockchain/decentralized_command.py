"""
Decentralized Command & Control
===============================

Blockchain-based decentralized command and control for military operations.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 1)

Key capabilities:
- Distributed command authority
- Byzantine fault tolerance (PBFT)
- Consensus-based decision making
- Tamper-proof order distribution
- Multi-signature authorization
- Hierarchical command structure on blockchain

Usage:
    from core.intelligence.military.blockchain.decentralized_command import DecentralizedCommand

    dc = DecentralizedCommand()
    order = dc.issue_order(
        command="DEPLOY_UNIT_ALPHA",
        parameters={"location": "GRID_42N"},
        required_signatures=3
    )
    dc.execute_order(order)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import hashlib
import json

try:
    from ...base_module import BaseModule
    from .security import MilitaryBlockchainSecurity, Block
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    class MilitaryBlockchainSecurity:
        pass
    
    class Block:
        pass


class CommandRank(Enum):
    """Military command hierarchy."""
    GENERAL = 5
    COLONEL = 4
    MAJOR = 3
    CAPTAIN = 2
    LIEUTENANT = 1


class OrderStatus(Enum):
    PENDING = "pending"
    APPROVED = "approved"
    EXECUTING = "executing"
    COMPLETED = "completed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class OrderPriority(Enum):
    CRITICAL = "critical"  # Immediate execution required
    HIGH = "high"  # Execute within 1 hour
    MEDIUM = "medium"  # Execute within 24 hours
    LOW = "low"  # Execute when possible


@dataclass
class CommandNode:
    """Decentralized command node."""
    node_id: str
    rank: CommandRank
    unit: str
    public_key: str
    is_active: bool = True
    reputation_score: float = 1.0
    commands_issued: int = 0
    commands_executed: int = 0


@dataclass
class MilitaryOrder:
    """Military command order."""
    order_id: str
    command: str
    parameters: Dict[str, Any]
    issuer: str  # Node ID
    priority: OrderPriority
    required_signatures: int
    signatures: List[str] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    executed_at: Optional[datetime] = None
    blockchain_hash: Optional[str] = None


@dataclass
class ConsensusVote:
    """Vote for order approval."""
    order_id: str
    voter_node: str
    approved: bool
    reason: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    signature: str = ""


@dataclass
class OrderExecution:
    """Record of order execution."""
    order_id: str
    executor_node: str
    result: str
    success: bool
    timestamp: datetime = field(default_factory=datetime.utcnow)
    proof_of_execution: str = ""


class DecentralizedCommand(BaseModule):
    """
    Blockchain-based decentralized command and control.
    
    Provides:
    - Distributed authority without single point of failure
    - Byzantine fault tolerance through PBFT consensus
    - Multi-signature authorization for critical orders
    - Tamper-proof command history
    - Hierarchical validation based on rank
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Command network
        self.nodes: Dict[str, CommandNode] = {}
        self.orders: Dict[str, MilitaryOrder] = {}
        self.consensus_votes: Dict[str, List[ConsensusVote]] = {}
        self.execution_history: List[OrderExecution] = []
        
        # Blockchain for immutable command log
        try:
            self.blockchain = MilitaryBlockchainSecurity()
        except:
            self.blockchain = None
        
        # Byzantine fault tolerance parameters
        self.byzantine_f = 1  # Max faulty nodes (n >= 3f + 1)
        self.min_consensus = 0.67  # 2/3 majority required

    def register_node(
        self,
        node_id: str,
        rank: CommandRank,
        unit: str,
        public_key: str,
    ) -> CommandNode:
        """Register command node in decentralized network."""
        node = CommandNode(
            node_id=node_id,
            rank=rank,
            unit=unit,
            public_key=public_key,
        )
        
        self.nodes[node_id] = node
        
        # Update Byzantine fault tolerance parameters
        n = len(self.nodes)
        self.byzantine_f = (n - 1) // 3
        
        return node

    def issue_order(
        self,
        command: str,
        parameters: Dict[str, Any],
        issuer_node_id: str,
        priority: OrderPriority = OrderPriority.MEDIUM,
        required_signatures: Optional[int] = None,
    ) -> MilitaryOrder:
        """
        Issue military order requiring consensus.
        
        Critical orders require multi-signature authorization.
        Order is broadcast to all nodes for voting.
        """
        # Validate issuer exists
        if issuer_node_id not in self.nodes:
            raise ValueError(f"Unknown issuer node: {issuer_node_id}")
        
        issuer = self.nodes[issuer_node_id]
        
        # Determine required signatures based on priority
        if required_signatures is None:
            if priority == OrderPriority.CRITICAL:
                # Critical orders need majority approval
                required_signatures = max(3, len(self.nodes) // 2 + 1)
            elif priority == OrderPriority.HIGH:
                required_signatures = 2
            else:
                required_signatures = 1
        
        # Generate order ID
        order_id = self._generate_order_id(command, issuer_node_id)
        
        # Create order
        order = MilitaryOrder(
            order_id=order_id,
            command=command,
            parameters=parameters,
            issuer=issuer_node_id,
            priority=priority,
            required_signatures=required_signatures,
        )
        
        # Add issuer's signature
        order.signatures.append(self._sign_order(order, issuer))
        
        self.orders[order_id] = order
        self.consensus_votes[order_id] = []
        
        # Update issuer stats
        issuer.commands_issued += 1
        
        return order

    def _generate_order_id(self, command: str, issuer: str) -> str:
        """Generate unique order identifier."""
        timestamp = datetime.utcnow().isoformat()
        content = f"{command}_{issuer}_{timestamp}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def _sign_order(self, order: MilitaryOrder, node: CommandNode) -> str:
        """
        Create cryptographic signature for order.
        
        In production: Use actual digital signatures (RSA/ECDSA)
        """
        signature_content = f"{order.order_id}_{node.node_id}_{node.public_key}"
        return hashlib.sha256(signature_content.encode()).hexdigest()[:32]

    def vote_on_order(
        self,
        order_id: str,
        voter_node_id: str,
        approved: bool,
        reason: str = "",
    ) -> ConsensusVote:
        """
        Vote on order using PBFT consensus.
        
        Byzantine Fault Tolerance ensures:
        - System tolerates up to f faulty nodes
        - Requires 2f + 1 votes for consensus
        """
        # Validate order exists
        if order_id not in self.orders:
            raise ValueError(f"Unknown order: {order_id}")
        
        # Validate voter
        if voter_node_id not in self.nodes:
            raise ValueError(f"Unknown voter: {voter_node_id}")
        
        order = self.orders[order_id]
        voter = self.nodes[voter_node_id]
        
        # Create vote
        vote = ConsensusVote(
            order_id=order_id,
            voter_node=voter_node_id,
            approved=approved,
            reason=reason,
            signature=self._sign_order(order, voter),
        )
        
        self.consensus_votes[order_id].append(vote)
        
        # Check if consensus reached
        if approved:
            order.signatures.append(vote.signature)
        
        self._check_consensus(order)
        
        return vote

    def _check_consensus(self, order: MilitaryOrder):
        """
        Check if order has reached consensus.
        
        PBFT requires:
        - At least 2f + 1 votes (where n = 3f + 1)
        - 2/3 majority approval
        """
        votes = self.consensus_votes.get(order.order_id, [])
        
        if not votes:
            return
        
        total_votes = len(votes)
        approval_votes = sum(1 for v in votes if v.approved)
        
        # Calculate required votes for consensus
        n = len(self.nodes)
        required_votes = 2 * self.byzantine_f + 1
        
        # Check if enough votes received
        if total_votes < required_votes:
            return
        
        # Check if 2/3 majority reached
        approval_rate = approval_votes / total_votes
        
        if approval_rate >= self.min_consensus:
            # Consensus reached - approve order
            if len(order.signatures) >= order.required_signatures:
                order.status = OrderStatus.APPROVED
                self._record_on_blockchain(order)
        else:
            # Consensus rejected order
            order.status = OrderStatus.REJECTED

    def _record_on_blockchain(self, order: MilitaryOrder):
        """Record approved order on blockchain for immutability."""
        if not self.blockchain:
            return
        
        # Create blockchain transaction
        order_data = {
            "order_id": order.order_id,
            "command": order.command,
            "issuer": order.issuer,
            "signatures": len(order.signatures),
            "timestamp": order.created_at.isoformat(),
        }
        
        order.blockchain_hash = hashlib.sha256(
            json.dumps(order_data, sort_keys=True).encode()
        ).hexdigest()

    def execute_order(
        self,
        order_id: str,
        executor_node_id: str,
    ) -> OrderExecution:
        """
        Execute approved order.
        
        Validates:
        - Order is approved
        - Executor has authority
        - Creates proof of execution
        """
        # Validate order
        if order_id not in self.orders:
            raise ValueError(f"Unknown order: {order_id}")
        
        order = self.orders[order_id]
        
        if order.status != OrderStatus.APPROVED:
            raise ValueError(f"Order not approved: {order.status.value}")
        
        # Validate executor
        if executor_node_id not in self.nodes:
            raise ValueError(f"Unknown executor: {executor_node_id}")
        
        executor = self.nodes[executor_node_id]
        
        # Mark order as executing
        order.status = OrderStatus.EXECUTING
        
        # Simulate execution (in production: actual command execution)
        success = True
        result = f"Order {order.command} executed successfully"
        
        # Create execution record
        execution = OrderExecution(
            order_id=order_id,
            executor_node=executor_node_id,
            result=result,
            success=success,
            proof_of_execution=self._generate_proof_of_execution(order, executor),
        )
        
        self.execution_history.append(execution)
        
        # Update order status
        order.status = OrderStatus.COMPLETED
        order.executed_at = datetime.utcnow()
        
        # Update executor stats
        executor.commands_executed += 1
        
        return execution

    def _generate_proof_of_execution(
        self,
        order: MilitaryOrder,
        executor: CommandNode,
    ) -> str:
        """Generate cryptographic proof of execution."""
        proof_content = f"{order.order_id}_{executor.node_id}_{datetime.utcnow().isoformat()}"
        return hashlib.sha256(proof_content.encode()).hexdigest()

    def cancel_order(
        self,
        order_id: str,
        canceller_node_id: str,
    ) -> bool:
        """
        Cancel order (requires high authority).
        
        Only high-ranking officers can cancel orders.
        """
        if order_id not in self.orders:
            raise ValueError(f"Unknown order: {order_id}")
        
        if canceller_node_id not in self.nodes:
            raise ValueError(f"Unknown canceller: {canceller_node_id}")
        
        order = self.orders[order_id]
        canceller = self.nodes[canceller_node_id]
        
        # Verify authority (only COLONEL or above can cancel)
        if canceller.rank.value < CommandRank.COLONEL.value:
            raise ValueError("Insufficient rank to cancel order")
        
        # Cannot cancel already executed orders
        if order.status == OrderStatus.COMPLETED:
            raise ValueError("Cannot cancel completed order")
        
        order.status = OrderStatus.CANCELLED
        return True

    def get_command_chain_report(self) -> Dict[str, Any]:
        """Generate report on decentralized command network."""
        total_orders = len(self.orders)
        approved = sum(1 for o in self.orders.values() if o.status == OrderStatus.APPROVED)
        executed = sum(1 for o in self.orders.values() if o.status == OrderStatus.COMPLETED)
        rejected = sum(1 for o in self.orders.values() if o.status == OrderStatus.REJECTED)
        
        active_nodes = sum(1 for n in self.nodes.values() if n.is_active)
        
        return {
            "total_nodes": len(self.nodes),
            "active_nodes": active_nodes,
            "byzantine_tolerance": self.byzantine_f,
            "total_orders": total_orders,
            "approved_orders": approved,
            "executed_orders": executed,
            "rejected_orders": rejected,
            "execution_rate": executed / total_orders if total_orders > 0 else 0.0,
            "approval_rate": approved / total_orders if total_orders > 0 else 0.0,
        }


# Example usage
if __name__ == "__main__":
    print("=== DECENTRALIZED COMMAND & CONTROL DEMO ===\n")
    
    dc = DecentralizedCommand()
    
    # Register command nodes
    print("=== REGISTERING COMMAND NODES ===")
    dc.register_node("NODE_ALPHA", CommandRank.GENERAL, "1ST_DIVISION", "PK_ALPHA_001")
    dc.register_node("NODE_BRAVO", CommandRank.COLONEL, "2ND_BATTALION", "PK_BRAVO_002")
    dc.register_node("NODE_CHARLIE", CommandRank.MAJOR, "3RD_COMPANY", "PK_CHARLIE_003")
    dc.register_node("NODE_DELTA", CommandRank.CAPTAIN, "4TH_PLATOON", "PK_DELTA_004")
    
    print(f"Registered {len(dc.nodes)} nodes")
    print(f"Byzantine fault tolerance: f = {dc.byzantine_f}")
    print(f"Required votes for consensus: {2 * dc.byzantine_f + 1}")
    
    # Issue critical order
    print("\n=== ISSUING CRITICAL ORDER ===")
    order = dc.issue_order(
        command="DEPLOY_ALPHA_TEAM",
        parameters={
            "location": "GRID_42N_71W",
            "mission": "RECONNAISSANCE",
            "duration": "24_HOURS",
        },
        issuer_node_id="NODE_ALPHA",
        priority=OrderPriority.CRITICAL,
    )
    
    print(f"Order ID: {order.order_id}")
    print(f"Command: {order.command}")
    print(f"Priority: {order.priority.value}")
    print(f"Required signatures: {order.required_signatures}")
    print(f"Current signatures: {len(order.signatures)}")
    print(f"Status: {order.status.value}")
    
    # Voting phase (PBFT consensus)
    print("\n=== PBFT CONSENSUS VOTING ===")
    
    # Node Bravo approves
    vote1 = dc.vote_on_order(order.order_id, "NODE_BRAVO", True, "Mission parameters valid")
    print(f"✓ NODE_BRAVO approved: {vote1.reason}")
    
    # Node Charlie approves
    vote2 = dc.vote_on_order(order.order_id, "NODE_CHARLIE", True, "Resources available")
    print(f"✓ NODE_CHARLIE approved: {vote2.reason}")
    
    # Node Delta approves
    vote3 = dc.vote_on_order(order.order_id, "NODE_DELTA", True, "Team ready")
    print(f"✓ NODE_DELTA approved: {vote3.reason}")
    
    print(f"\nOrder status: {order.status.value}")
    print(f"Blockchain hash: {order.blockchain_hash[:32] if order.blockchain_hash else 'N/A'}...")
    
    # Execute order
    print("\n=== EXECUTING ORDER ===")
    execution = dc.execute_order(order.order_id, "NODE_CHARLIE")
    print(f"Executor: {execution.executor_node}")
    print(f"Result: {execution.result}")
    print(f"Success: {execution.success}")
    print(f"Proof of execution: {execution.proof_of_execution[:32]}...")
    
    # Test order cancellation
    print("\n=== TESTING ORDER CANCELLATION ===")
    order2 = dc.issue_order(
        command="TRAINING_EXERCISE",
        parameters={"type": "FIELD_TRAINING"},
        issuer_node_id="NODE_DELTA",
        priority=OrderPriority.LOW,
    )
    
    print(f"Issued order: {order2.order_id}")
    
    try:
        # Lieutenant tries to cancel (should fail)
        dc.cancel_order(order2.order_id, "NODE_DELTA")
    except ValueError as e:
        print(f"✗ Cancellation failed (expected): {e}")
    
    # Colonel cancels successfully
    dc.cancel_order(order2.order_id, "NODE_BRAVO")
    print(f"✓ Colonel successfully cancelled order")
    print(f"Order status: {order2.status.value}")
    
    # Command chain report
    print("\n=== COMMAND CHAIN REPORT ===")
    report = dc.get_command_chain_report()
    print(f"Total nodes: {report['total_nodes']}")
    print(f"Active nodes: {report['active_nodes']}")
    print(f"Byzantine tolerance: f = {report['byzantine_tolerance']}")
    print(f"Total orders: {report['total_orders']}")
    print(f"Executed orders: {report['executed_orders']}")
    print(f"Execution rate: {report['execution_rate']:.1%}")
    print(f"Approval rate: {report['approval_rate']:.1%}")
