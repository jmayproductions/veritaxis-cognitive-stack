"""
Simulation Engines
==================

Different simulation modes:
1. ScenarioSimulation: Single timeline, deterministic
2. MonteCarloSimulation: Probabilistic, runs 1000s of scenarios
3. AgentBasedSimulation: Nations as autonomous agents (future)
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
import random
from collections import defaultdict

from .world_state import WorldState, StateSnapshot
from .events import GeopoliticalEvent, EventType, EventConsequence, EventProbability


@dataclass
class SimulationResult:
    """
    Results from a simulation run.
    
    Tracks outcomes, statistics, and key events.
    """
    start_state: StateSnapshot
    end_state: StateSnapshot
    
    # Statistics
    total_events: int = 0
    total_casualties: int = 0
    global_gdp_change: float = 0.0
    
    # Events
    major_events: List[GeopoliticalEvent] = field(default_factory=list)
    
    # Outcomes
    nations_involved: List[str] = field(default_factory=list)
    alliances_activated: List[str] = field(default_factory=list)
    
    # Metadata
    simulation_type: str = "scenario"
    duration_days: int = 0
    
    def to_dict(self) -> Dict:
        return {
            "start_time": self.start_state.timestamp.isoformat(),
            "end_time": self.end_state.timestamp.isoformat(),
            "total_events": self.total_events,
            "total_casualties": self.total_casualties,
            "global_gdp_change": self.global_gdp_change,
            "nations_involved": self.nations_involved,
            "alliances_activated": self.alliances_activated,
            "simulation_type": self.simulation_type,
            "duration_days": self.duration_days,
        }


class ScenarioSimulation:
    """
    Single-timeline scenario simulation.
    
    Deterministic: given initial state + events → produces single outcome
    
    Usage:
        sim = ScenarioSimulation(world_state)
        sim.trigger_event(invasion_event)
        result = sim.run(days=365)
    """
    
    def __init__(self, world_state: WorldState):
        """
        Initialize scenario simulation.
        
        Args:
            world_state: Initial world state
        """
        self.world_state = world_state
        self.pending_events: List[GeopoliticalEvent] = []
        self.start_snapshot = world_state.take_snapshot()
    
    def trigger_event(self, event: GeopoliticalEvent):
        """Queue event to trigger at specified time"""
        self.pending_events.append(event)
    
    def run(self, days: int = 365, verbose: bool = True) -> SimulationResult:
        """
        Run simulation for specified duration.
        
        Args:
            days: Number of days to simulate
            verbose: Print progress
        
        Returns:
            SimulationResult with outcomes
        """
        if verbose:
            print(f"\n{'='*70}")
            print(f"SCENARIO SIMULATION: {days} days")
            print(f"Start: {self.world_state.current_time.strftime('%Y-%m-%d')}")
            print(f"{'='*70}")
        
        start_gdp = self.world_state.get_global_gdp()
        
        # Sort events by timestamp
        self.pending_events.sort(key=lambda e: e.timestamp)
        
        # Process events
        for event in self.pending_events:
            # Advance to event time
            while self.world_state.current_time < event.timestamp:
                self.world_state.advance_time(1)
            
            # Apply event
            consequence = self.world_state.apply_event(event)
        
        # Advance remaining time
        target_time = self.start_snapshot.timestamp + timedelta(days=days)
        while self.world_state.current_time < target_time:
            self.world_state.advance_time(1)
        
        # Create result
        end_snapshot = self.world_state.take_snapshot()
        end_gdp = self.world_state.get_global_gdp()
        
        result = SimulationResult(
            start_state=self.start_snapshot,
            end_state=end_snapshot,
            total_events=len(self.world_state.event_history),
            total_casualties=self.world_state.get_total_casualties(),
            global_gdp_change=(end_gdp - start_gdp) / start_gdp,
            major_events=self.world_state.event_history,
            nations_involved=self.world_state.get_combatants(),
            simulation_type="scenario",
            duration_days=days,
        )
        
        if verbose:
            print(f"\n{'='*70}")
            print(f"SIMULATION COMPLETE")
            print(f"{'='*70}")
            print(f"Events processed: {result.total_events}")
            print(f"Total casualties: {result.total_casualties:,}")
            print(f"Global GDP change: {result.global_gdp_change:+.2%}")
            print(f"Nations involved: {', '.join(result.nations_involved)}")
            print(f"{'='*70}\n")
        
        return result


class MonteCarloSimulation:
    """
    Monte Carlo simulation: run multiple scenarios with probability.
    
    Branches on probabilistic events to explore outcome distribution.
    
    Usage:
        sim = MonteCarloSimulation(world_state, n_runs=1000)
        results = sim.run_scenarios(initial_event, days=180)
        print(f"P(nuclear): {results.nuclear_probability}")
    """
    
    def __init__(
        self,
        world_state: WorldState,
        n_runs: int = 1000,
        seed: Optional[int] = None
    ):
        """
        Initialize Monte Carlo simulation.
        
        Args:
            world_state: Initial world state
            n_runs: Number of simulation runs
            seed: Random seed for reproducibility
        """
        self.base_world_state = world_state
        self.n_runs = n_runs
        
        if seed is not None:
            random.seed(seed)
        
        # Results storage
        self.all_results: List[SimulationResult] = []
    
    def run_scenarios(
        self,
        initial_event: GeopoliticalEvent,
        days: int = 180,
        verbose: bool = True
    ) -> 'MonteCarloResults':
        """
        Run multiple Monte Carlo scenarios.
        
        Args:
            initial_event: Triggering event
            days: Simulation duration
            verbose: Print progress
        
        Returns:
            MonteCarloResults with statistics
        """
        if verbose:
            print(f"\n{'='*70}")
            print(f"MONTE CARLO SIMULATION: {self.n_runs} runs × {days} days")
            print(f"{'='*70}")
        
        self.all_results = []
        
        for run_id in range(self.n_runs):
            # Clone world state for this run
            world_state = self.base_world_state.clone()
            
            # Run scenario
            sim = ScenarioSimulation(world_state)
            sim.trigger_event(initial_event)
            
            # Check for probabilistic cascade events
            # (Simplified: could add branching logic here)
            
            result = sim.run(days=days, verbose=False)
            self.all_results.append(result)
            
            if verbose and (run_id + 1) % 100 == 0:
                print(f"  Completed {run_id + 1}/{self.n_runs} runs...")
        
        # Aggregate results
        mc_results = MonteCarloResults(self.all_results)
        
        if verbose:
            print(f"\n{'='*70}")
            print(f"MONTE CARLO RESULTS")
            print(f"{'='*70}")
            print(f"Median casualties: {mc_results.median_casualties:,.0f}")
            print(f"Median GDP loss: {mc_results.median_gdp_loss:.2%}")
            print(f"P(>1M casualties): {mc_results.prob_high_casualties:.1%}")
            print(f"Most common outcome: {mc_results.most_common_outcome}")
            print(f"{'='*70}\n")
        
        return mc_results


@dataclass
class MonteCarloResults:
    """
    Aggregated results from Monte Carlo simulation.
    
    Provides statistical analysis of outcomes.
    """
    results: List[SimulationResult]
    
    def __post_init__(self):
        """Calculate statistics"""
        if not self.results:
            return
        
        # Extract metrics
        self.casualties_distribution = [r.total_casualties for r in self.results]
        self.gdp_change_distribution = [r.global_gdp_change for r in self.results]
        
        # Sort for percentiles
        self.casualties_distribution.sort()
        self.gdp_change_distribution.sort()
    
    @property
    def median_casualties(self) -> float:
        """Median total casualties"""
        if not self.casualties_distribution:
            return 0
        n = len(self.casualties_distribution)
        return self.casualties_distribution[n // 2]
    
    @property
    def median_gdp_loss(self) -> float:
        """Median GDP change"""
        if not self.gdp_change_distribution:
            return 0
        n = len(self.gdp_change_distribution)
        return self.gdp_change_distribution[n // 2]
    
    @property
    def prob_high_casualties(self) -> float:
        """Probability of >1M casualties"""
        if not self.casualties_distribution:
            return 0
        high_cas_count = sum(1 for c in self.casualties_distribution if c > 1_000_000)
        return high_cas_count / len(self.casualties_distribution)
    
    @property
    def most_common_outcome(self) -> str:
        """Most common scenario outcome"""
        # Categorize outcomes
        outcome_counts = defaultdict(int)
        
        for result in self.results:
            if result.total_casualties == 0:
                outcome = "peaceful_resolution"
            elif result.total_casualties < 10_000:
                outcome = "limited_conflict"
            elif result.total_casualties < 100_000:
                outcome = "regional_war"
            elif result.total_casualties < 1_000_000:
                outcome = "major_war"
            else:
                outcome = "catastrophic_war"
            
            outcome_counts[outcome] += 1
        
        if not outcome_counts:
            return "unknown"
        
        return max(outcome_counts.items(), key=lambda x: x[1])[0]
    
    def get_percentile(self, metric: str, percentile: float) -> float:
        """
        Get percentile value for a metric.
        
        Args:
            metric: "casualties" or "gdp_change"
            percentile: 0-1 (e.g., 0.95 for 95th percentile)
        
        Returns:
            Value at that percentile
        """
        if metric == "casualties":
            dist = self.casualties_distribution
        elif metric == "gdp_change":
            dist = self.gdp_change_distribution
        else:
            raise ValueError(f"Unknown metric: {metric}")
        
        if not dist:
            return 0
        
        idx = int(len(dist) * percentile)
        return dist[min(idx, len(dist) - 1)]
    
    def to_dict(self) -> Dict:
        return {
            "n_runs": len(self.results),
            "median_casualties": self.median_casualties,
            "median_gdp_loss": self.median_gdp_loss,
            "prob_high_casualties": self.prob_high_casualties,
            "most_common_outcome": self.most_common_outcome,
            "percentiles": {
                "casualties": {
                    "p10": self.get_percentile("casualties", 0.10),
                    "p50": self.get_percentile("casualties", 0.50),
                    "p90": self.get_percentile("casualties", 0.90),
                },
                "gdp_change": {
                    "p10": self.get_percentile("gdp_change", 0.10),
                    "p50": self.get_percentile("gdp_change", 0.50),
                    "p90": self.get_percentile("gdp_change", 0.90),
                }
            }
        }
