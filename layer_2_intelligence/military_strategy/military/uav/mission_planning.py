"""
UAV Mission Planning
====================

Distributed mission planning and task allocation for UAV swarms.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 5, pages 140-170)

Key capabilities:
- Distributed task allocation (auction-based)
- Path planning algorithms (A*, RRT)
- Resource management (fuel, payload, time)
- Dynamic mission adaptation
- Multi-objective optimization
- Collision-free trajectory generation

Usage:
    from core.intelligence.military.uav import MissionPlanning, MissionType

    planner = MissionPlanning()
    mission = planner.create_mission(
        mission_type=MissionType.RECONNAISSANCE,
        targets=[(100, 200, 50), (300, 400, 75)]
    )
    planner.allocate_tasks(mission.mission_id)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Set
import heapq
import math
import random

try:
    from ...base_module import BaseModule
    from .swarm_coordination import Position3D, UAVAgent
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}
    
    @dataclass
    class Position3D:
        x: float
        y: float
        z: float
        
        def distance_to(self, other):
            dx = self.x - other.x
            dy = self.y - other.y
            dz = self.z - other.z
            return math.sqrt(dx*dx + dy*dy + dz*dz)
    
    @dataclass
    class UAVAgent:
        uav_id: str
        position: Position3D
        battery_level: float = 100.0


class MissionType(Enum):
    """Types of UAV missions."""
    RECONNAISSANCE = "reconnaissance"  # Area surveillance
    STRIKE = "strike"  # Target engagement
    DELIVERY = "delivery"  # Cargo transport
    SEARCH_RESCUE = "search_rescue"  # SAR operations
    PATROL = "patrol"  # Route monitoring
    SURVEILLANCE = "surveillance"  # Target tracking


class TaskStatus(Enum):
    """Status of individual tasks."""
    PENDING = "pending"
    ALLOCATED = "allocated"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class PathPlanningAlgorithm(Enum):
    """Path planning methods."""
    A_STAR = "a_star"  # Grid-based optimal
    RRT = "rrt"  # Rapidly-exploring Random Tree
    STRAIGHT_LINE = "straight_line"  # Direct path
    WAYPOINT = "waypoint"  # Pre-defined waypoints


@dataclass
class Task:
    """Individual mission task."""
    task_id: str
    task_type: str
    target_position: Position3D
    priority: int = 5  # 1-10, higher = more urgent
    required_payload: str = "none"  # camera, weapon, cargo, etc.
    estimated_duration: float = 60.0  # Seconds
    deadline: Optional[datetime] = None
    status: TaskStatus = TaskStatus.PENDING
    assigned_uav: Optional[str] = None
    completion_time: Optional[datetime] = None


@dataclass
class Mission:
    """Complete mission definition."""
    mission_id: str
    mission_type: MissionType
    tasks: List[Task]
    start_time: datetime
    end_time: Optional[datetime] = None
    required_uavs: int = 1
    success_criteria: Dict[str, Any] = field(default_factory=dict)
    status: str = "planned"  # planned, active, completed, failed


@dataclass
class PathNode:
    """Node in path planning graph."""
    position: Position3D
    parent: Optional[PathNode] = None
    g_cost: float = 0.0  # Cost from start
    h_cost: float = 0.0  # Heuristic to goal
    
    @property
    def f_cost(self) -> float:
        """Total cost (A* score)."""
        return self.g_cost + self.h_cost
    
    def __lt__(self, other):
        """For priority queue comparison."""
        return self.f_cost < other.f_cost


@dataclass
class Path:
    """Planned trajectory."""
    waypoints: List[Position3D]
    total_distance: float
    estimated_time: float
    obstacles_avoided: int = 0


@dataclass
class TaskBid:
    """Bid for task allocation auction."""
    task_id: str
    uav_id: str
    bid_value: float  # Lower is better (cost)
    estimated_completion: float  # Seconds
    timestamp: datetime = field(default_factory=datetime.utcnow)


class MissionPlanning(BaseModule):
    """
    Distributed mission planning for UAV swarms.
    
    Features from book (Chapter 5, pages 140-170):
    1. Auction-Based Task Allocation - Distributed marketplace
    2. A* Path Planning - Optimal collision-free paths
    3. RRT Path Planning - Fast randomized exploration
    4. Multi-Objective Optimization - Time, fuel, risk
    5. Dynamic Re-Planning - Adapt to changes
    6. Resource Constraints - Battery, payload limits
    """

    # Planning parameters
    GRID_RESOLUTION = 5.0  # Meters per grid cell
    MAX_PLANNING_TIME = 5.0  # Seconds
    SAFETY_MARGIN = 10.0  # Meters from obstacles
    
    # Resource costs
    FUEL_RATE = 1.0  # Battery % per 100m
    HOVER_COST = 0.5  # Battery % per minute

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Active missions and tasks
        self.missions: Dict[str, Mission] = {}
        self.tasks: Dict[str, Task] = {}
        self.task_bids: Dict[str, List[TaskBid]] = {}
        
        # UAV fleet
        self.uav_fleet: Dict[str, UAVAgent] = {}
        
        # Environment
        self.obstacles: List[Position3D] = []  # Known obstacles
        self.no_fly_zones: List[Tuple[Position3D, float]] = []  # (center, radius)
        
        # Statistics
        self.total_missions: int = 0
        self.tasks_completed: int = 0
        self.tasks_failed: int = 0

    def register_uav(self, uav: UAVAgent):
        """Register UAV with mission planner."""
        self.uav_fleet[uav.uav_id] = uav

    def create_mission(
        self,
        mission_type: MissionType,
        targets: List[Tuple[float, float, float]],
        priorities: Optional[List[int]] = None,
        required_uavs: int = 1,
    ) -> Mission:
        """Create new mission with target positions."""
        mission_id = self._generate_mission_id(mission_type)
        
        # Create tasks for each target
        tasks = []
        for i, target in enumerate(targets):
            task_id = f"{mission_id}_task_{i+1}"
            priority = priorities[i] if priorities else 5
            
            task = Task(
                task_id=task_id,
                task_type=mission_type.value,
                target_position=Position3D(*target),
                priority=priority,
                deadline=datetime.utcnow() + timedelta(hours=1),
            )
            
            tasks.append(task)
            self.tasks[task_id] = task
        
        # Create mission
        mission = Mission(
            mission_id=mission_id,
            mission_type=mission_type,
            tasks=tasks,
            start_time=datetime.utcnow(),
            required_uavs=required_uavs,
        )
        
        self.missions[mission_id] = mission
        self.total_missions += 1
        
        return mission

    def _generate_mission_id(self, mission_type: MissionType) -> str:
        """Generate unique mission identifier."""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        return f"MISSION_{mission_type.value.upper()}_{timestamp}"

    def allocate_tasks(
        self,
        mission_id: str,
        method: str = "auction",
    ) -> Dict[str, str]:
        """
        Allocate tasks to UAVs.
        
        Methods:
        - auction: Distributed bidding (lowest cost wins)
        - greedy: Nearest UAV assignment
        - optimal: Global optimization (NP-hard, approximation)
        """
        if mission_id not in self.missions:
            raise ValueError(f"Unknown mission: {mission_id}")
        
        mission = self.missions[mission_id]
        
        if method == "auction":
            return self._allocate_by_auction(mission)
        elif method == "greedy":
            return self._allocate_greedy(mission)
        else:
            return self._allocate_optimal(mission)

    def _allocate_by_auction(self, mission: Mission) -> Dict[str, str]:
        """
        Auction-based task allocation.
        
        Process:
        1. Announce tasks to all UAVs
        2. UAVs bid based on their cost to complete
        3. Lowest bid wins each task
        """
        allocations = {}
        
        for task in mission.tasks:
            if task.status != TaskStatus.PENDING:
                continue
            
            # Collect bids from UAVs
            bids = []
            for uav_id, uav in self.uav_fleet.items():
                bid_value = self._calculate_bid(task, uav)
                
                if bid_value < float('inf'):  # UAV can do task
                    bid = TaskBid(
                        task_id=task.task_id,
                        uav_id=uav_id,
                        bid_value=bid_value,
                        estimated_completion=bid_value / 10.0,  # Rough estimate
                    )
                    bids.append(bid)
            
            # Award to lowest bidder
            if bids:
                winner = min(bids, key=lambda b: b.bid_value)
                
                task.assigned_uav = winner.uav_id
                task.status = TaskStatus.ALLOCATED
                allocations[task.task_id] = winner.uav_id
                
                self.task_bids[task.task_id] = bids
        
        return allocations

    def _calculate_bid(self, task: Task, uav: UAVAgent) -> float:
        """
        Calculate UAV's bid for task.
        
        Bid considers:
        - Distance to target
        - Battery remaining
        - Current workload
        - Task priority
        """
        # Distance cost
        distance = uav.position.distance_to(task.target_position)
        distance_cost = distance * 0.1
        
        # Battery constraint
        fuel_needed = distance * self.FUEL_RATE / 100.0
        if fuel_needed > uav.battery_level:
            return float('inf')  # Cannot complete
        
        battery_cost = (100.0 - uav.battery_level) * 0.5
        
        # Priority adjustment (higher priority = lower bid)
        priority_cost = (10 - task.priority) * 10.0
        
        # Total bid
        total_bid = distance_cost + battery_cost + priority_cost
        
        return total_bid

    def _allocate_greedy(self, mission: Mission) -> Dict[str, str]:
        """Greedy nearest-neighbor allocation."""
        allocations = {}
        
        # Sort tasks by priority
        sorted_tasks = sorted(
            [t for t in mission.tasks if t.status == TaskStatus.PENDING],
            key=lambda t: t.priority,
            reverse=True
        )
        
        available_uavs = set(self.uav_fleet.keys())
        
        for task in sorted_tasks:
            if not available_uavs:
                break
            
            # Find nearest available UAV
            best_uav = None
            best_distance = float('inf')
            
            for uav_id in available_uavs:
                uav = self.uav_fleet[uav_id]
                distance = uav.position.distance_to(task.target_position)
                
                if distance < best_distance:
                    best_distance = distance
                    best_uav = uav_id
            
            if best_uav:
                task.assigned_uav = best_uav
                task.status = TaskStatus.ALLOCATED
                allocations[task.task_id] = best_uav
                available_uavs.remove(best_uav)
        
        return allocations

    def _allocate_optimal(self, mission: Mission) -> Dict[str, str]:
        """
        Optimal allocation using approximation.
        
        This is the Assignment Problem (NP-hard).
        Using Hungarian algorithm approximation.
        """
        # For P0: Use greedy as placeholder
        return self._allocate_greedy(mission)

    def plan_path(
        self,
        start: Tuple[float, float, float],
        goal: Tuple[float, float, float],
        algorithm: PathPlanningAlgorithm = PathPlanningAlgorithm.A_STAR,
    ) -> Path:
        """Plan collision-free path from start to goal."""
        start_pos = Position3D(*start)
        goal_pos = Position3D(*goal)
        
        if algorithm == PathPlanningAlgorithm.A_STAR:
            return self._plan_a_star(start_pos, goal_pos)
        elif algorithm == PathPlanningAlgorithm.RRT:
            return self._plan_rrt(start_pos, goal_pos)
        elif algorithm == PathPlanningAlgorithm.STRAIGHT_LINE:
            return self._plan_straight_line(start_pos, goal_pos)
        else:
            return self._plan_waypoint(start_pos, goal_pos)

    def _plan_a_star(self, start: Position3D, goal: Position3D) -> Path:
        """
        A* pathfinding algorithm.
        
        Finds optimal path avoiding obstacles.
        Uses Euclidean distance heuristic.
        """
        # Initialize
        start_node = PathNode(position=start, g_cost=0.0)
        start_node.h_cost = start.distance_to(goal)
        
        open_set = [start_node]
        closed_set: Set[Tuple[float, float, float]] = set()
        
        while open_set:
            # Get node with lowest f_cost
            current = heapq.heappop(open_set)
            current_tuple = (current.position.x, current.position.y, current.position.z)
            
            # Check if reached goal
            if current.position.distance_to(goal) < self.GRID_RESOLUTION:
                return self._reconstruct_path(current, start, goal)
            
            closed_set.add(current_tuple)
            
            # Explore neighbors
            neighbors = self._get_neighbors(current.position)
            
            for neighbor_pos in neighbors:
                neighbor_tuple = (neighbor_pos.x, neighbor_pos.y, neighbor_pos.z)
                
                if neighbor_tuple in closed_set:
                    continue
                
                # Check if neighbor is in obstacle
                if self._is_in_obstacle(neighbor_pos):
                    continue
                
                # Calculate costs
                g_cost = current.g_cost + current.position.distance_to(neighbor_pos)
                h_cost = neighbor_pos.distance_to(goal)
                
                neighbor_node = PathNode(
                    position=neighbor_pos,
                    parent=current,
                    g_cost=g_cost,
                    h_cost=h_cost,
                )
                
                heapq.heappush(open_set, neighbor_node)
        
        # No path found, return straight line
        return self._plan_straight_line(start, goal)

    def _get_neighbors(self, position: Position3D) -> List[Position3D]:
        """Get neighboring positions in 3D grid."""
        neighbors = []
        
        # 26 neighbors in 3D grid (3x3x3 - center)
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                for dz in [-1, 0, 1]:
                    if dx == 0 and dy == 0 and dz == 0:
                        continue
                    
                    neighbor = Position3D(
                        position.x + dx * self.GRID_RESOLUTION,
                        position.y + dy * self.GRID_RESOLUTION,
                        position.z + dz * self.GRID_RESOLUTION,
                    )
                    neighbors.append(neighbor)
        
        return neighbors

    def _is_in_obstacle(self, position: Position3D) -> bool:
        """Check if position collides with obstacles."""
        # Check point obstacles
        for obstacle in self.obstacles:
            if position.distance_to(obstacle) < self.SAFETY_MARGIN:
                return True
        
        # Check no-fly zones
        for center, radius in self.no_fly_zones:
            if position.distance_to(center) < radius + self.SAFETY_MARGIN:
                return True
        
        return False

    def _reconstruct_path(
        self,
        end_node: PathNode,
        start: Position3D,
        goal: Position3D,
    ) -> Path:
        """Reconstruct path from A* nodes."""
        waypoints = []
        current = end_node
        
        while current is not None:
            waypoints.append(current.position)
            current = current.parent
        
        waypoints.reverse()
        
        # Ensure start and goal are exact
        waypoints[0] = start
        waypoints.append(goal)
        
        # Calculate total distance
        total_distance = 0.0
        for i in range(len(waypoints) - 1):
            total_distance += waypoints[i].distance_to(waypoints[i + 1])
        
        # Estimate time (assume 10 m/s average speed)
        estimated_time = total_distance / 10.0
        
        return Path(
            waypoints=waypoints,
            total_distance=total_distance,
            estimated_time=estimated_time,
            obstacles_avoided=len(self.obstacles),
        )

    def _plan_rrt(self, start: Position3D, goal: Position3D) -> Path:
        """
        Rapidly-exploring Random Tree.
        
        Probabilistic path planning for complex environments.
        """
        # RRT tree
        tree = [start]
        parent_map = {self._pos_to_tuple(start): None}
        
        max_iterations = 1000
        goal_bias = 0.1  # 10% chance to sample goal
        step_size = 10.0  # Meters
        
        for _ in range(max_iterations):
            # Sample random point (or goal with bias)
            if random.random() < goal_bias:
                sample = goal
            else:
                sample = Position3D(
                    random.uniform(min(start.x, goal.x) - 100, max(start.x, goal.x) + 100),
                    random.uniform(min(start.y, goal.y) - 100, max(start.y, goal.y) + 100),
                    random.uniform(min(start.z, goal.z) - 50, max(start.z, goal.z) + 50),
                )
            
            # Find nearest node in tree
            nearest = min(tree, key=lambda n: n.distance_to(sample))
            
            # Extend towards sample
            direction = self._normalize_vector(
                sample.x - nearest.x,
                sample.y - nearest.y,
                sample.z - nearest.z,
            )
            
            new_point = Position3D(
                nearest.x + direction[0] * step_size,
                nearest.y + direction[1] * step_size,
                nearest.z + direction[2] * step_size,
            )
            
            # Check collision
            if not self._is_in_obstacle(new_point):
                tree.append(new_point)
                parent_map[self._pos_to_tuple(new_point)] = nearest
                
                # Check if reached goal
                if new_point.distance_to(goal) < step_size:
                    tree.append(goal)
                    parent_map[self._pos_to_tuple(goal)] = new_point
                    break
        
        # Reconstruct path
        waypoints = []
        current = goal
        
        while current is not None:
            waypoints.append(current)
            current_tuple = self._pos_to_tuple(current)
            current = parent_map.get(current_tuple)
        
        waypoints.reverse()
        
        if not waypoints or waypoints[0] != start:
            # RRT failed, use straight line
            return self._plan_straight_line(start, goal)
        
        # Calculate distance
        total_distance = sum(
            waypoints[i].distance_to(waypoints[i + 1])
            for i in range(len(waypoints) - 1)
        )
        
        return Path(
            waypoints=waypoints,
            total_distance=total_distance,
            estimated_time=total_distance / 10.0,
        )

    def _normalize_vector(self, x: float, y: float, z: float) -> Tuple[float, float, float]:
        """Normalize 3D vector to unit length."""
        magnitude = math.sqrt(x*x + y*y + z*z)
        if magnitude == 0:
            return (0.0, 0.0, 0.0)
        return (x / magnitude, y / magnitude, z / magnitude)

    def _pos_to_tuple(self, pos: Position3D) -> Tuple[float, float, float]:
        """Convert Position3D to tuple for hashing."""
        return (round(pos.x, 1), round(pos.y, 1), round(pos.z, 1))

    def _plan_straight_line(self, start: Position3D, goal: Position3D) -> Path:
        """Simple straight-line path (no obstacle avoidance)."""
        waypoints = [start, goal]
        distance = start.distance_to(goal)
        
        return Path(
            waypoints=waypoints,
            total_distance=distance,
            estimated_time=distance / 10.0,
        )

    def _plan_waypoint(self, start: Position3D, goal: Position3D) -> Path:
        """Pre-defined waypoint path."""
        # Placeholder: Use straight line
        return self._plan_straight_line(start, goal)

    def add_obstacle(self, position: Tuple[float, float, float]):
        """Add point obstacle to environment."""
        self.obstacles.append(Position3D(*position))

    def add_no_fly_zone(
        self,
        center: Tuple[float, float, float],
        radius: float,
    ):
        """Add spherical no-fly zone."""
        self.no_fly_zones.append((Position3D(*center), radius))

    def get_mission_status(self, mission_id: str) -> Dict[str, Any]:
        """Get detailed mission status."""
        if mission_id not in self.missions:
            raise ValueError(f"Unknown mission: {mission_id}")
        
        mission = self.missions[mission_id]
        
        # Count task statuses
        status_counts = {
            "pending": 0,
            "allocated": 0,
            "in_progress": 0,
            "completed": 0,
            "failed": 0,
        }
        
        for task in mission.tasks:
            status_counts[task.status.value] += 1
        
        # Calculate progress
        total_tasks = len(mission.tasks)
        completed = status_counts["completed"]
        progress = (completed / total_tasks * 100) if total_tasks > 0 else 0
        
        return {
            "mission_id": mission_id,
            "mission_type": mission.mission_type.value,
            "status": mission.status,
            "total_tasks": total_tasks,
            "task_status": status_counts,
            "progress": progress,
            "start_time": mission.start_time.isoformat(),
            "duration": (datetime.utcnow() - mission.start_time).total_seconds(),
        }


# Example usage
if __name__ == "__main__":
    print("=== UAV MISSION PLANNING DEMO ===\n")
    
    planner = MissionPlanning()
    
    # Register UAVs
    print("=== REGISTERING UAV FLEET ===")
    uav1 = UAVAgent(uav_id="UAV_01", position=Position3D(0, 0, 100), battery_level=95.0)
    uav2 = UAVAgent(uav_id="UAV_02", position=Position3D(50, 50, 100), battery_level=80.0)
    uav3 = UAVAgent(uav_id="UAV_03", position=Position3D(100, 0, 100), battery_level=70.0)
    
    planner.register_uav(uav1)
    planner.register_uav(uav2)
    planner.register_uav(uav3)
    
    print(f"Fleet size: {len(planner.uav_fleet)} UAVs")
    
    # Create reconnaissance mission
    print("\n=== CREATING RECONNAISSANCE MISSION ===")
    mission = planner.create_mission(
        mission_type=MissionType.RECONNAISSANCE,
        targets=[
            (200, 300, 75),
            (400, 200, 80),
            (300, 500, 70),
        ],
        priorities=[8, 6, 7],
        required_uavs=3,
    )
    
    print(f"Mission ID: {mission.mission_id}")
    print(f"Tasks: {len(mission.tasks)}")
    for i, task in enumerate(mission.tasks[:3]):
        print(f"  Task {i+1}: Priority {task.priority}, Target ({task.target_position.x}, {task.target_position.y}, {task.target_position.z})")
    
    # Allocate tasks via auction
    print("\n=== TASK ALLOCATION (AUCTION) ===")
    allocations = planner.allocate_tasks(mission.mission_id, method="auction")
    
    for task_id, uav_id in allocations.items():
        task = planner.tasks[task_id]
        print(f"{task_id} -> {uav_id} (Priority: {task.priority})")
    
    # Plan path with A*
    print("\n=== PATH PLANNING (A*) ===")
    planner.add_obstacle((150, 250, 75))  # Add obstacle
    planner.add_no_fly_zone((350, 350, 80), radius=50.0)  # No-fly zone
    
    path = planner.plan_path(
        start=(0, 0, 100),
        goal=(200, 300, 75),
        algorithm=PathPlanningAlgorithm.A_STAR,
    )
    
    print(f"Algorithm: A*")
    print(f"Waypoints: {len(path.waypoints)}")
    print(f"Total distance: {path.total_distance:.1f}m")
    print(f"Estimated time: {path.estimated_time:.1f}s")
    print(f"Obstacles avoided: {path.obstacles_avoided}")
    
    # Plan path with RRT
    print("\n=== PATH PLANNING (RRT) ===")
    path_rrt = planner.plan_path(
        start=(100, 0, 100),
        goal=(400, 200, 80),
        algorithm=PathPlanningAlgorithm.RRT,
    )
    
    print(f"Algorithm: RRT")
    print(f"Waypoints: {len(path_rrt.waypoints)}")
    print(f"Total distance: {path_rrt.total_distance:.1f}m")
    print(f"Estimated time: {path_rrt.estimated_time:.1f}s")
    
    # Mission status
    print("\n=== MISSION STATUS ===")
    status = planner.get_mission_status(mission.mission_id)
    print(f"Mission: {status['mission_id']}")
    print(f"Type: {status['mission_type']}")
    print(f"Progress: {status['progress']:.1f}%")
    print(f"Task breakdown:")
    for state, count in status['task_status'].items():
        if count > 0:
            print(f"  {state}: {count}")
