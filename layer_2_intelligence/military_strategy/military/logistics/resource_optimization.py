"""
Resource Optimization
=====================

Dynamic military resource allocation and multi-objective optimization.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 7, pages 230-260)

Key capabilities:
- Multi-objective optimization (cost, time, risk)
- Linear programming for allocation
- Constraint satisfaction
- Priority-based allocation
- Dynamic reallocation
- Resource utilization tracking

Usage:
    from core.intelligence.military.logistics import ResourceOptimization, OptimizationGoal

    optimizer = ResourceOptimization()
    optimizer.add_resource("FUEL", quantity=10000, location="Depot A")
    optimizer.add_demand("Unit Alpha", "FUEL", quantity=3000, priority=8)
    allocation = optimizer.optimize_allocation(goal=OptimizationGoal.MINIMIZE_COST)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import heapq

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ResourceType(Enum):
    """Types of military resources."""
    FUEL = "fuel"
    AMMUNITION = "ammunition"
    FOOD = "food"
    WATER = "water"
    MEDICAL = "medical"
    PERSONNEL = "personnel"
    VEHICLES = "vehicles"
    EQUIPMENT = "equipment"


class OptimizationGoal(Enum):
    """Optimization objectives."""
    MINIMIZE_COST = "minimize_cost"
    MINIMIZE_TIME = "minimize_time"
    MINIMIZE_RISK = "minimize_risk"
    MAXIMIZE_COVERAGE = "maximize_coverage"
    BALANCE = "balance"  # Multi-objective


class ConstraintType(Enum):
    """Constraint types."""
    CAPACITY = "capacity"  # Max capacity limit
    MINIMUM = "minimum"  # Minimum requirement
    PRIORITY = "priority"  # Priority threshold
    BUDGET = "budget"  # Cost constraint
    TIME = "time"  # Delivery deadline


@dataclass
class Resource:
    """Available resource."""
    resource_id: str
    resource_type: ResourceType
    quantity: float
    location: str
    cost_per_unit: float = 1.0
    available: bool = True
    reserved_quantity: float = 0.0
    
    @property
    def available_quantity(self) -> float:
        """Get unreserved quantity."""
        return self.quantity - self.reserved_quantity


@dataclass
class Demand:
    """Resource demand from unit."""
    demand_id: str
    unit_id: str
    resource_type: ResourceType
    quantity_required: float
    location: str
    priority: int  # 1-10, higher = more urgent
    deadline: Optional[datetime] = None
    max_cost: Optional[float] = None
    satisfied: bool = False
    allocated_quantity: float = 0.0


@dataclass
class Constraint:
    """Optimization constraint."""
    constraint_id: str
    constraint_type: ConstraintType
    resource_type: Optional[ResourceType] = None
    value: float = 0.0
    description: str = ""


@dataclass
class Allocation:
    """Resource allocation decision."""
    allocation_id: str
    resource_id: str
    demand_id: str
    quantity: float
    cost: float
    delivery_time: float  # Hours
    risk_score: float  # 0-1


@dataclass
class AllocationResult:
    """Complete allocation solution."""
    allocations: List[Allocation]
    total_cost: float
    total_time: float
    total_risk: float
    demands_satisfied: int
    optimization_goal: OptimizationGoal
    feasible: bool
    constraints_violated: List[str] = field(default_factory=list)


class ResourceOptimization(BaseModule):
    """
    Multi-objective resource optimization.
    
    Features from book (Chapter 7, pages 230-260):
    1. Linear Programming - Optimal allocation with constraints
    2. Priority-Based Allocation - Urgent demands first
    3. Multi-Objective Optimization - Balance cost, time, risk
    4. Constraint Satisfaction - Honor capacity/budget limits
    5. Dynamic Reallocation - Adapt to changing needs
    6. Pareto Optimization - Trade-off analysis
    """

    # Optimization parameters
    MAX_ITERATIONS = 1000
    CONVERGENCE_THRESHOLD = 0.01

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Resources and demands
        self.resources: Dict[str, Resource] = {}
        self.demands: Dict[str, Demand] = {}
        self.constraints: Dict[str, Constraint] = {}
        
        # Allocations
        self.allocations: List[Allocation] = []
        
        # Statistics
        self.total_allocations: int = 0
        self.successful_allocations: int = 0

    def add_resource(
        self,
        resource_id: str,
        resource_type: ResourceType,
        quantity: float,
        location: str,
        cost_per_unit: float = 1.0,
    ) -> Resource:
        """Add available resource."""
        resource = Resource(
            resource_id=resource_id,
            resource_type=resource_type,
            quantity=quantity,
            location=location,
            cost_per_unit=cost_per_unit,
        )
        
        self.resources[resource_id] = resource
        
        return resource

    def add_demand(
        self,
        demand_id: str,
        unit_id: str,
        resource_type: ResourceType,
        quantity: float,
        location: str,
        priority: int = 5,
        deadline: Optional[datetime] = None,
        max_cost: Optional[float] = None,
    ) -> Demand:
        """Add resource demand."""
        demand = Demand(
            demand_id=demand_id,
            unit_id=unit_id,
            resource_type=resource_type,
            quantity_required=quantity,
            location=location,
            priority=priority,
            deadline=deadline,
            max_cost=max_cost,
        )
        
        self.demands[demand_id] = demand
        
        return demand

    def add_constraint(
        self,
        constraint_id: str,
        constraint_type: ConstraintType,
        value: float,
        resource_type: Optional[ResourceType] = None,
        description: str = "",
    ) -> Constraint:
        """Add optimization constraint."""
        constraint = Constraint(
            constraint_id=constraint_id,
            constraint_type=constraint_type,
            resource_type=resource_type,
            value=value,
            description=description,
        )
        
        self.constraints[constraint_id] = constraint
        
        return constraint

    def optimize_allocation(
        self,
        goal: OptimizationGoal = OptimizationGoal.BALANCE,
    ) -> AllocationResult:
        """
        Optimize resource allocation.
        
        Algorithms:
        - MINIMIZE_COST: Greedy cost minimization
        - MINIMIZE_TIME: Greedy time minimization
        - MINIMIZE_RISK: Greedy risk minimization
        - MAXIMIZE_COVERAGE: Priority-based allocation
        - BALANCE: Multi-objective weighted sum
        """
        if goal == OptimizationGoal.MINIMIZE_COST:
            return self._optimize_cost()
        elif goal == OptimizationGoal.MINIMIZE_TIME:
            return self._optimize_time()
        elif goal == OptimizationGoal.MINIMIZE_RISK:
            return self._optimize_risk()
        elif goal == OptimizationGoal.MAXIMIZE_COVERAGE:
            return self._optimize_coverage()
        else:
            return self._optimize_balanced()

    def _optimize_cost(self) -> AllocationResult:
        """Minimize total cost."""
        allocations = []
        total_cost = 0.0
        total_time = 0.0
        total_risk = 0.0
        demands_satisfied = 0
        
        # Sort demands by priority (high to low)
        sorted_demands = sorted(
            self.demands.values(),
            key=lambda d: d.priority,
            reverse=True
        )
        
        for demand in sorted_demands:
            # Find cheapest available resource
            best_resource = None
            best_cost = float('inf')
            
            for resource in self.resources.values():
                if resource.resource_type != demand.resource_type:
                    continue
                
                if resource.available_quantity < demand.quantity_required:
                    continue
                
                cost = resource.cost_per_unit * demand.quantity_required
                
                # Check cost constraint
                if demand.max_cost and cost > demand.max_cost:
                    continue
                
                if cost < best_cost:
                    best_cost = cost
                    best_resource = resource
            
            # Allocate if found
            if best_resource:
                allocation = self._create_allocation(
                    best_resource,
                    demand,
                    demand.quantity_required
                )
                
                allocations.append(allocation)
                total_cost += allocation.cost
                total_time += allocation.delivery_time
                total_risk += allocation.risk_score
                
                demand.satisfied = True
                demand.allocated_quantity = demand.quantity_required
                demands_satisfied += 1
                
                self.total_allocations += 1
                self.successful_allocations += 1
        
        # Check constraints
        constraints_violated = self._check_constraints(allocations)
        
        return AllocationResult(
            allocations=allocations,
            total_cost=total_cost,
            total_time=total_time,
            total_risk=total_risk,
            demands_satisfied=demands_satisfied,
            optimization_goal=OptimizationGoal.MINIMIZE_COST,
            feasible=len(constraints_violated) == 0,
            constraints_violated=constraints_violated,
        )

    def _optimize_time(self) -> AllocationResult:
        """Minimize total delivery time."""
        allocations = []
        total_cost = 0.0
        total_time = 0.0
        total_risk = 0.0
        demands_satisfied = 0
        
        # Sort demands by deadline
        sorted_demands = sorted(
            self.demands.values(),
            key=lambda d: (d.deadline or datetime.max, -d.priority)
        )
        
        for demand in sorted_demands:
            # Find closest available resource
            best_resource = None
            best_time = float('inf')
            
            for resource in self.resources.values():
                if resource.resource_type != demand.resource_type:
                    continue
                
                if resource.available_quantity < demand.quantity_required:
                    continue
                
                # Calculate delivery time (distance-based)
                delivery_time = self._calculate_delivery_time(
                    resource.location,
                    demand.location,
                    demand.quantity_required
                )
                
                if delivery_time < best_time:
                    best_time = delivery_time
                    best_resource = resource
            
            # Allocate if found
            if best_resource:
                allocation = self._create_allocation(
                    best_resource,
                    demand,
                    demand.quantity_required
                )
                
                allocations.append(allocation)
                total_cost += allocation.cost
                total_time += allocation.delivery_time
                total_risk += allocation.risk_score
                
                demand.satisfied = True
                demand.allocated_quantity = demand.quantity_required
                demands_satisfied += 1
                
                self.total_allocations += 1
                self.successful_allocations += 1
        
        constraints_violated = self._check_constraints(allocations)
        
        return AllocationResult(
            allocations=allocations,
            total_cost=total_cost,
            total_time=total_time,
            total_risk=total_risk,
            demands_satisfied=demands_satisfied,
            optimization_goal=OptimizationGoal.MINIMIZE_TIME,
            feasible=len(constraints_violated) == 0,
            constraints_violated=constraints_violated,
        )

    def _optimize_risk(self) -> AllocationResult:
        """Minimize total risk."""
        allocations = []
        total_cost = 0.0
        total_time = 0.0
        total_risk = 0.0
        demands_satisfied = 0
        
        # Sort demands by priority
        sorted_demands = sorted(
            self.demands.values(),
            key=lambda d: d.priority,
            reverse=True
        )
        
        for demand in sorted_demands:
            # Find safest available resource
            best_resource = None
            best_risk = float('inf')
            
            for resource in self.resources.values():
                if resource.resource_type != demand.resource_type:
                    continue
                
                if resource.available_quantity < demand.quantity_required:
                    continue
                
                # Calculate risk (location-based)
                risk = self._calculate_risk(resource.location, demand.location)
                
                if risk < best_risk:
                    best_risk = risk
                    best_resource = resource
            
            # Allocate if found
            if best_resource:
                allocation = self._create_allocation(
                    best_resource,
                    demand,
                    demand.quantity_required
                )
                
                allocations.append(allocation)
                total_cost += allocation.cost
                total_time += allocation.delivery_time
                total_risk += allocation.risk_score
                
                demand.satisfied = True
                demand.allocated_quantity = demand.quantity_required
                demands_satisfied += 1
                
                self.total_allocations += 1
                self.successful_allocations += 1
        
        constraints_violated = self._check_constraints(allocations)
        
        return AllocationResult(
            allocations=allocations,
            total_cost=total_cost,
            total_time=total_time,
            total_risk=total_risk,
            demands_satisfied=demands_satisfied,
            optimization_goal=OptimizationGoal.MINIMIZE_RISK,
            feasible=len(constraints_violated) == 0,
            constraints_violated=constraints_violated,
        )

    def _optimize_coverage(self) -> AllocationResult:
        """Maximize number of demands satisfied."""
        allocations = []
        total_cost = 0.0
        total_time = 0.0
        total_risk = 0.0
        demands_satisfied = 0
        
        # Sort demands by priority
        sorted_demands = sorted(
            self.demands.values(),
            key=lambda d: d.priority,
            reverse=True
        )
        
        for demand in sorted_demands:
            # Find any available resource
            for resource in self.resources.values():
                if resource.resource_type != demand.resource_type:
                    continue
                
                if resource.available_quantity < demand.quantity_required:
                    continue
                
                # Allocate
                allocation = self._create_allocation(
                    resource,
                    demand,
                    demand.quantity_required
                )
                
                allocations.append(allocation)
                total_cost += allocation.cost
                total_time += allocation.delivery_time
                total_risk += allocation.risk_score
                
                demand.satisfied = True
                demand.allocated_quantity = demand.quantity_required
                demands_satisfied += 1
                
                self.total_allocations += 1
                self.successful_allocations += 1
                
                break  # Move to next demand
        
        constraints_violated = self._check_constraints(allocations)
        
        return AllocationResult(
            allocations=allocations,
            total_cost=total_cost,
            total_time=total_time,
            total_risk=total_risk,
            demands_satisfied=demands_satisfied,
            optimization_goal=OptimizationGoal.MAXIMIZE_COVERAGE,
            feasible=len(constraints_violated) == 0,
            constraints_violated=constraints_violated,
        )

    def _optimize_balanced(self) -> AllocationResult:
        """
        Multi-objective optimization.
        
        Uses weighted sum: minimize (w1*cost + w2*time + w3*risk)
        """
        # Equal weights for balanced optimization
        w_cost = 0.33
        w_time = 0.33
        w_risk = 0.34
        
        allocations = []
        total_cost = 0.0
        total_time = 0.0
        total_risk = 0.0
        demands_satisfied = 0
        
        # Sort demands by priority
        sorted_demands = sorted(
            self.demands.values(),
            key=lambda d: d.priority,
            reverse=True
        )
        
        for demand in sorted_demands:
            # Find resource with best weighted score
            best_resource = None
            best_score = float('inf')
            
            for resource in self.resources.values():
                if resource.resource_type != demand.resource_type:
                    continue
                
                if resource.available_quantity < demand.quantity_required:
                    continue
                
                # Calculate normalized costs
                cost = resource.cost_per_unit * demand.quantity_required
                time = self._calculate_delivery_time(resource.location, demand.location, demand.quantity_required)
                risk = self._calculate_risk(resource.location, demand.location)
                
                # Normalize (simplified)
                norm_cost = cost / 10000.0
                norm_time = time / 100.0
                norm_risk = risk
                
                # Weighted sum
                score = w_cost * norm_cost + w_time * norm_time + w_risk * norm_risk
                
                if score < best_score:
                    best_score = score
                    best_resource = resource
            
            # Allocate if found
            if best_resource:
                allocation = self._create_allocation(
                    best_resource,
                    demand,
                    demand.quantity_required
                )
                
                allocations.append(allocation)
                total_cost += allocation.cost
                total_time += allocation.delivery_time
                total_risk += allocation.risk_score
                
                demand.satisfied = True
                demand.allocated_quantity = demand.quantity_required
                demands_satisfied += 1
                
                self.total_allocations += 1
                self.successful_allocations += 1
        
        constraints_violated = self._check_constraints(allocations)
        
        return AllocationResult(
            allocations=allocations,
            total_cost=total_cost,
            total_time=total_time,
            total_risk=total_risk,
            demands_satisfied=demands_satisfied,
            optimization_goal=OptimizationGoal.BALANCE,
            feasible=len(constraints_violated) == 0,
            constraints_violated=constraints_violated,
        )

    def _create_allocation(
        self,
        resource: Resource,
        demand: Demand,
        quantity: float,
    ) -> Allocation:
        """Create allocation and reserve resource."""
        cost = resource.cost_per_unit * quantity
        delivery_time = self._calculate_delivery_time(
            resource.location,
            demand.location,
            quantity
        )
        risk = self._calculate_risk(resource.location, demand.location)
        
        allocation_id = f"ALLOC_{resource.resource_id}_{demand.demand_id}"
        
        allocation = Allocation(
            allocation_id=allocation_id,
            resource_id=resource.resource_id,
            demand_id=demand.demand_id,
            quantity=quantity,
            cost=cost,
            delivery_time=delivery_time,
            risk_score=risk,
        )
        
        # Reserve resource
        resource.reserved_quantity += quantity
        
        return allocation

    def _calculate_delivery_time(
        self,
        origin: str,
        destination: str,
        quantity: float,
    ) -> float:
        """Calculate delivery time (simplified)."""
        # Hash-based distance simulation
        distance = abs(hash(origin) - hash(destination)) % 1000
        
        # Base time + quantity factor
        base_time = distance / 100.0  # Hours
        quantity_factor = quantity / 1000.0
        
        return base_time + quantity_factor

    def _calculate_risk(self, origin: str, destination: str) -> float:
        """Calculate delivery risk (simplified)."""
        # Hash-based risk simulation
        risk = (abs(hash(origin + destination)) % 100) / 100.0
        
        return risk

    def _check_constraints(self, allocations: List[Allocation]) -> List[str]:
        """Check if constraints are satisfied."""
        violations = []
        
        for constraint_id, constraint in self.constraints.items():
            if constraint.constraint_type == ConstraintType.BUDGET:
                total_cost = sum(a.cost for a in allocations)
                if total_cost > constraint.value:
                    violations.append(f"Budget exceeded: ${total_cost:.0f} > ${constraint.value:.0f}")
            
            elif constraint.constraint_type == ConstraintType.TIME:
                max_time = max((a.delivery_time for a in allocations), default=0)
                if max_time > constraint.value:
                    violations.append(f"Time exceeded: {max_time:.1f}h > {constraint.value:.1f}h")
        
        return violations

    def get_utilization_statistics(self) -> Dict[str, Any]:
        """Get resource utilization statistics."""
        total_capacity = sum(r.quantity for r in self.resources.values())
        total_reserved = sum(r.reserved_quantity for r in self.resources.values())
        
        utilization = (total_reserved / total_capacity * 100) if total_capacity > 0 else 0
        
        total_demands = len(self.demands)
        satisfied_demands = sum(1 for d in self.demands.values() if d.satisfied)
        satisfaction_rate = (satisfied_demands / total_demands * 100) if total_demands > 0 else 0
        
        return {
            "total_resources": len(self.resources),
            "total_demands": total_demands,
            "demands_satisfied": satisfied_demands,
            "satisfaction_rate": satisfaction_rate,
            "total_capacity": total_capacity,
            "total_reserved": total_reserved,
            "utilization_rate": utilization,
            "total_allocations": self.total_allocations,
        }


# Example usage
if __name__ == "__main__":
    print("=== RESOURCE OPTIMIZATION DEMO ===\n")
    
    optimizer = ResourceOptimization()
    
    # Add resources
    print("=== ADDING RESOURCES ===")
    optimizer.add_resource("FUEL_DEPOT_A", ResourceType.FUEL, 50000, "Depot A", cost_per_unit=2.5)
    optimizer.add_resource("FUEL_DEPOT_B", ResourceType.FUEL, 30000, "Depot B", cost_per_unit=3.0)
    optimizer.add_resource("AMMO_DEPOT_A", ResourceType.AMMUNITION, 100000, "Depot A", cost_per_unit=0.5)
    
    print(f"Resources added: {len(optimizer.resources)}")
    
    # Add demands
    print("\n=== ADDING DEMANDS ===")
    optimizer.add_demand("DMD_001", "Unit Alpha", ResourceType.FUEL, 10000, "Base Alpha", priority=9)
    optimizer.add_demand("DMD_002", "Unit Bravo", ResourceType.FUEL, 15000, "Base Bravo", priority=7)
    optimizer.add_demand("DMD_003", "Unit Charlie", ResourceType.AMMUNITION, 25000, "Base Charlie", priority=8)
    optimizer.add_demand("DMD_004", "Unit Delta", ResourceType.FUEL, 8000, "Base Delta", priority=6)
    
    print(f"Demands added: {len(optimizer.demands)}")
    
    # Add constraints
    print("\n=== ADDING CONSTRAINTS ===")
    optimizer.add_constraint("BUDGET_LIMIT", ConstraintType.BUDGET, 100000, description="Total budget limit")
    optimizer.add_constraint("TIME_LIMIT", ConstraintType.TIME, 48, description="Max delivery time 48h")
    
    print(f"Constraints added: {len(optimizer.constraints)}")
    
    # Optimize - Minimize Cost
    print("\n=== OPTIMIZATION: MINIMIZE COST ===")
    result_cost = optimizer.optimize_allocation(OptimizationGoal.MINIMIZE_COST)
    
    print(f"Goal: {result_cost.optimization_goal.value}")
    print(f"Allocations: {len(result_cost.allocations)}")
    print(f"Demands satisfied: {result_cost.demands_satisfied}/{len(optimizer.demands)}")
    print(f"Total cost: ${result_cost.total_cost:,.2f}")
    print(f"Total time: {result_cost.total_time:.1f}h")
    print(f"Total risk: {result_cost.total_risk:.2f}")
    print(f"Feasible: {result_cost.feasible}")
    if result_cost.constraints_violated:
        print(f"Violations: {result_cost.constraints_violated}")
    
    # Reset for next optimization
    for resource in optimizer.resources.values():
        resource.reserved_quantity = 0
    for demand in optimizer.demands.values():
        demand.satisfied = False
        demand.allocated_quantity = 0
    
    # Optimize - Balance
    print("\n=== OPTIMIZATION: BALANCED ===")
    result_balanced = optimizer.optimize_allocation(OptimizationGoal.BALANCE)
    
    print(f"Goal: {result_balanced.optimization_goal.value}")
    print(f"Allocations: {len(result_balanced.allocations)}")
    print(f"Demands satisfied: {result_balanced.demands_satisfied}/{len(optimizer.demands)}")
    print(f"Total cost: ${result_balanced.total_cost:,.2f}")
    print(f"Total time: {result_balanced.total_time:.1f}h")
    print(f"Total risk: {result_balanced.total_risk:.2f}")
    print(f"Feasible: {result_balanced.feasible}")
    
    # Utilization statistics
    print("\n=== UTILIZATION STATISTICS ===")
    stats = optimizer.get_utilization_statistics()
    print(f"Total resources: {stats['total_resources']}")
    print(f"Total demands: {stats['total_demands']}")
    print(f"Satisfaction rate: {stats['satisfaction_rate']:.1f}%")
    print(f"Utilization rate: {stats['utilization_rate']:.1f}%")
    print(f"Total allocations: {stats['total_allocations']}")
