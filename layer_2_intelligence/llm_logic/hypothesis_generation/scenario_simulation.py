"""
Scenario Simulation
===================

Monte Carlo simulation and sensitivity analysis for scenarios.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
import random
from collections import defaultdict


@dataclass
class Scenario:
    """Simulation scenario"""
    scenario_id: str
    name: str
    description: str
    
    # Parameters
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Simulation function
    simulator: Optional[Callable] = None
    
    # Constraints
    constraints: List[str] = field(default_factory=list)
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ParameterSpace:
    """
    Parameter space for simulation
    
    Defines ranges and distributions for parameters
    """
    parameters: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    def add_parameter(
        self,
        name: str,
        param_type: str,  # 'continuous', 'discrete', 'categorical'
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        values: Optional[List[Any]] = None,
        distribution: str = "uniform"
    ):
        """Add parameter to space"""
        self.parameters[name] = {
            'type': param_type,
            'min': min_value,
            'max': max_value,
            'values': values,
            'distribution': distribution
        }
    
    def sample(self) -> Dict[str, Any]:
        """Sample from parameter space"""
        sample = {}
        
        for name, config in self.parameters.items():
            if config['type'] == 'continuous':
                # Continuous parameter
                min_val = config.get('min', 0)
                max_val = config.get('max', 1)
                
                if config['distribution'] == 'uniform':
                    sample[name] = random.uniform(min_val, max_val)
                elif config['distribution'] == 'normal':
                    # Simple normal approximation
                    mean = (min_val + max_val) / 2
                    std = (max_val - min_val) / 6  # ~3 sigma
                    value = random.gauss(mean, std)
                    sample[name] = max(min_val, min(max_val, value))
            
            elif config['type'] == 'discrete':
                # Discrete parameter
                min_val = int(config.get('min', 0))
                max_val = int(config.get('max', 10))
                sample[name] = random.randint(min_val, max_val)
            
            elif config['type'] == 'categorical':
                # Categorical parameter
                values = config.get('values', [])
                if values:
                    sample[name] = random.choice(values)
        
        return sample


@dataclass
class SimulationResult:
    """Result from simulation run"""
    scenario_id: str
    num_simulations: int
    
    # Outcomes
    outcomes: List[Any] = field(default_factory=list)
    
    # Statistics
    mean: Optional[float] = None
    median: Optional[float] = None
    std_dev: Optional[float] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    
    # Distribution
    percentiles: Dict[int, float] = field(default_factory=dict)  # {5: value, 95: value}
    
    # Metadata
    runtime_seconds: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OutcomeDistribution:
    """Distribution of outcomes"""
    values: List[float]
    
    def __post_init__(self):
        self.values.sort()
    
    def get_percentile(self, percentile: int) -> float:
        """Get value at percentile"""
        if not self.values:
            return 0.0
        
        index = int(len(self.values) * percentile / 100)
        index = max(0, min(len(self.values) - 1, index))
        return self.values[index]
    
    def get_mean(self) -> float:
        """Calculate mean"""
        return sum(self.values) / len(self.values) if self.values else 0.0
    
    def get_median(self) -> float:
        """Calculate median"""
        if not self.values:
            return 0.0
        n = len(self.values)
        if n % 2 == 0:
            return (self.values[n//2 - 1] + self.values[n//2]) / 2
        else:
            return self.values[n//2]
    
    def get_std_dev(self) -> float:
        """Calculate standard deviation"""
        if not self.values:
            return 0.0
        mean = self.get_mean()
        variance = sum((x - mean) ** 2 for x in self.values) / len(self.values)
        return variance ** 0.5


class MonteCarloSimulator:
    """
    Monte Carlo simulation engine
    """
    
    def __init__(self, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)
        
        self.simulation_history: List[SimulationResult] = []
    
    def run_simulation(
        self,
        scenario: Scenario,
        parameter_space: ParameterSpace,
        num_simulations: int = 1000,
        outcome_function: Optional[Callable] = None
    ) -> SimulationResult:
        """
        Run Monte Carlo simulation
        
        Args:
            scenario: Scenario to simulate
            parameter_space: Parameter space to sample from
            num_simulations: Number of simulation runs
            outcome_function: Function to calculate outcome from parameters
        
        Returns:
            SimulationResult with distribution of outcomes
        """
        import time
        start_time = time.time()
        
        outcomes = []
        
        for _ in range(num_simulations):
            # Sample parameters
            params = parameter_space.sample()
            
            # Calculate outcome
            if outcome_function:
                outcome = outcome_function(params)
            elif scenario.simulator:
                outcome = scenario.simulator(params)
            else:
                # Default: simple sum of parameters
                outcome = sum(v for v in params.values() if isinstance(v, (int, float)))
            
            outcomes.append(outcome)
        
        # Calculate statistics
        numeric_outcomes = [o for o in outcomes if isinstance(o, (int, float))]
        
        if numeric_outcomes:
            distribution = OutcomeDistribution(numeric_outcomes)
            
            result = SimulationResult(
                scenario_id=scenario.scenario_id,
                num_simulations=num_simulations,
                outcomes=outcomes,
                mean=distribution.get_mean(),
                median=distribution.get_median(),
                std_dev=distribution.get_std_dev(),
                min_value=min(numeric_outcomes),
                max_value=max(numeric_outcomes),
                percentiles={
                    5: distribution.get_percentile(5),
                    25: distribution.get_percentile(25),
                    50: distribution.get_percentile(50),
                    75: distribution.get_percentile(75),
                    95: distribution.get_percentile(95)
                },
                runtime_seconds=time.time() - start_time
            )
        else:
            result = SimulationResult(
                scenario_id=scenario.scenario_id,
                num_simulations=num_simulations,
                outcomes=outcomes,
                runtime_seconds=time.time() - start_time
            )
        
        self.simulation_history.append(result)
        return result
    
    def compare_scenarios(
        self,
        results: List[SimulationResult]
    ) -> Dict[str, Any]:
        """Compare multiple simulation results"""
        comparison = {
            'num_scenarios': len(results),
            'scenarios': []
        }
        
        for result in results:
            comparison['scenarios'].append({
                'scenario_id': result.scenario_id,
                'mean': result.mean,
                'median': result.median,
                'std_dev': result.std_dev,
                'range': (result.min_value, result.max_value) if result.min_value is not None else None
            })
        
        # Find best scenario (highest mean)
        if results and results[0].mean is not None:
            best = max(results, key=lambda r: r.mean or 0)
            comparison['best_scenario'] = best.scenario_id
            comparison['best_mean'] = best.mean
        
        return comparison


class SensitivityAnalyzer:
    """
    Sensitivity analysis: how outcomes vary with parameters
    """
    
    def __init__(self):
        self.analysis_results: List[Dict[str, Any]] = []
    
    def analyze_parameter_sensitivity(
        self,
        parameter_name: str,
        parameter_values: List[float],
        outcome_function: Callable,
        fixed_parameters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze sensitivity to a single parameter
        
        Returns mapping of parameter values to outcomes
        """
        fixed_params = fixed_parameters or {}
        
        results = []
        
        for value in parameter_values:
            # Set parameter value
            params = fixed_params.copy()
            params[parameter_name] = value
            
            # Calculate outcome
            outcome = outcome_function(params)
            
            results.append({
                'parameter_value': value,
                'outcome': outcome
            })
        
        # Calculate sensitivity metrics
        outcomes = [r['outcome'] for r in results if isinstance(r['outcome'], (int, float))]
        
        if len(outcomes) > 1:
            outcome_range = max(outcomes) - min(outcomes)
            param_range = max(parameter_values) - min(parameter_values)
            
            sensitivity = outcome_range / param_range if param_range != 0 else 0
        else:
            sensitivity = 0
        
        analysis = {
            'parameter': parameter_name,
            'results': results,
            'sensitivity': sensitivity,
            'outcome_range': (min(outcomes), max(outcomes)) if outcomes else None
        }
        
        self.analysis_results.append(analysis)
        return analysis
    
    def one_at_a_time_analysis(
        self,
        parameter_space: ParameterSpace,
        outcome_function: Callable,
        num_samples: int = 10
    ) -> Dict[str, Any]:
        """
        One-at-a-time (OAT) sensitivity analysis
        
        Varies each parameter while holding others constant
        """
        baseline_params = parameter_space.sample()
        
        sensitivities = {}
        
        for param_name, param_config in parameter_space.parameters.items():
            if param_config['type'] == 'continuous':
                # Sample parameter range
                min_val = param_config.get('min', 0)
                max_val = param_config.get('max', 1)
                
                values = [
                    min_val + (max_val - min_val) * i / (num_samples - 1)
                    for i in range(num_samples)
                ]
                
                analysis = self.analyze_parameter_sensitivity(
                    param_name,
                    values,
                    outcome_function,
                    baseline_params
                )
                
                sensitivities[param_name] = analysis['sensitivity']
        
        # Rank by sensitivity
        ranked = sorted(
            sensitivities.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )
        
        return {
            'method': 'one_at_a_time',
            'sensitivities': sensitivities,
            'ranked_parameters': ranked,
            'most_sensitive': ranked[0][0] if ranked else None
        }


class ScenarioSimulator:
    """
    Scenario Simulation Engine
    
    Simulates scenarios using Monte Carlo and sensitivity analysis
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        self.scenarios: Dict[str, Scenario] = {}
        self.monte_carlo = MonteCarloSimulator()
        self.sensitivity_analyzer = SensitivityAnalyzer()
        
        # Results cache
        self.simulation_results: Dict[str, SimulationResult] = {}
    
    def create_scenario(
        self,
        scenario_id: str,
        name: str,
        description: str,
        parameters: Optional[Dict[str, Any]] = None,
        simulator: Optional[Callable] = None
    ) -> Scenario:
        """Create simulation scenario"""
        scenario = Scenario(
            scenario_id=scenario_id,
            name=name,
            description=description,
            parameters=parameters or {},
            simulator=simulator
        )
        
        self.scenarios[scenario_id] = scenario
        return scenario
    
    def simulate(
        self,
        scenario_id: str,
        parameter_space: ParameterSpace,
        num_simulations: int = 1000,
        outcome_function: Optional[Callable] = None
    ) -> SimulationResult:
        """Run simulation"""
        if scenario_id not in self.scenarios:
            raise ValueError(f"Scenario {scenario_id} not found")
        
        scenario = self.scenarios[scenario_id]
        
        result = self.monte_carlo.run_simulation(
            scenario,
            parameter_space,
            num_simulations,
            outcome_function
        )
        
        self.simulation_results[scenario_id] = result
        return result
    
    def analyze_sensitivity(
        self,
        parameter_space: ParameterSpace,
        outcome_function: Callable,
        method: str = "one_at_a_time"
    ) -> Dict[str, Any]:
        """Run sensitivity analysis"""
        if method == "one_at_a_time":
            return self.sensitivity_analyzer.one_at_a_time_analysis(
                parameter_space,
                outcome_function
            )
        else:
            raise ValueError(f"Unknown sensitivity analysis method: {method}")
    
    def get_result(self, scenario_id: str) -> Optional[SimulationResult]:
        """Get simulation result"""
        return self.simulation_results.get(scenario_id)
