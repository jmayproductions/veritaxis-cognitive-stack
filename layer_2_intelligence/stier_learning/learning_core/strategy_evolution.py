"""
Strategy Evolution Engine

Strategy mutation and evolutionary optimization.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
import random
import logging

from .schemas import (
    StrategyCandidate,
    EvolutionStrategy,
    LearningEpisode,
    LearningAlgorithm,
)


class StrategyEvolutionEngine:
    """
    Strategy evolution and optimization system.
    
    Features:
    - Strategy mutation
    - Genetic algorithms
    - Fitness evaluation
    - Population management
    - Crossover operations
    - Elitism
    - Diversity maintenance
    
    Evolution Strategies:
    - Mutation: Random parameter changes
    - Crossover: Combine strategies
    - Gradient: Parameter tuning
    - Simulated annealing: Global optimization
    
    Usage:
        evolution = StrategyEvolutionEngine()
        
        # Create initial strategy
        strategy_id = await evolution.create_strategy(
            strategy_type="routing",
            parameters={"model_threshold": 0.8},
        )
        
        # Evolve population
        result = await evolution.evolve_generation()
    """
    
    def __init__(
        self,
        population_size: int = 20,
        mutation_rate: float = 0.1,
        elitism_count: int = 2,
    ):
        """
        Initialize strategy evolution engine.
        
        Args:
            population_size: Population size
            mutation_rate: Mutation probability
            elitism_count: Number of elite strategies to preserve
        """
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.elitism_count = elitism_count
        
        # Strategy population
        self._strategies: Dict[str, StrategyCandidate] = {}
        
        # Population by type
        self._populations: Dict[str, List[str]] = defaultdict(list)
        
        # Best strategies
        self._best_strategies: Dict[str, str] = {}
        
        # Learning episodes
        self._episodes: List[LearningEpisode] = []
        
        # Statistics
        self._stats = {
            "total_strategies": 0,
            "generations": 0,
            "mutations": 0,
            "crossovers": 0,
            "improvements": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def create_strategy(
        self,
        strategy_type: str,
        parameters: Dict[str, Any],
        parent_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create strategy candidate.
        
        Args:
            strategy_type: Strategy type
            parameters: Strategy parameters
            parent_id: Optional parent strategy
            
        Returns:
            Creation result
        """
        candidate_id = f"strategy_{len(self._strategies)}"
        
        # Determine generation
        generation = 0
        if parent_id and parent_id in self._strategies:
            generation = self._strategies[parent_id].generation + 1
        
        candidate = StrategyCandidate(
            candidate_id=candidate_id,
            strategy_type=strategy_type,
            parameters=parameters,
            parent_id=parent_id,
            generation=generation,
            fitness_score=0.0,
            evaluation_count=0,
            created_at=datetime.utcnow(),
            mutations=[],
        )
        
        async with self._lock:
            self._strategies[candidate_id] = candidate
            self._populations[strategy_type].append(candidate_id)
            self._stats["total_strategies"] += 1
        
        return {
            "success": True,
            "candidate_id": candidate_id,
            "generation": generation,
        }
    
    async def evaluate_strategy(
        self,
        candidate_id: str,
        fitness_score: float,
    ) -> Dict[str, Any]:
        """
        Evaluate strategy fitness.
        
        Args:
            candidate_id: Candidate identifier
            fitness_score: Fitness score (higher = better)
            
        Returns:
            Evaluation result
        """
        if candidate_id not in self._strategies:
            return {
                "success": False,
                "reason": "Strategy not found",
            }
        
        candidate = self._strategies[candidate_id]
        
        async with self._lock:
            # Update fitness (running average)
            old_count = candidate.evaluation_count
            new_count = old_count + 1
            
            candidate.fitness_score = (
                (candidate.fitness_score * old_count + fitness_score)
                / new_count
            )
            candidate.evaluation_count = new_count
            
            # Check if best for type
            strategy_type = candidate.strategy_type
            current_best_id = self._best_strategies.get(strategy_type)
            
            if not current_best_id:
                self._best_strategies[strategy_type] = candidate_id
                self._stats["improvements"] += 1
            else:
                current_best = self._strategies[current_best_id]
                if candidate.fitness_score > current_best.fitness_score:
                    self._best_strategies[strategy_type] = candidate_id
                    self._stats["improvements"] += 1
        
        return {
            "success": True,
            "candidate_id": candidate_id,
            "fitness_score": candidate.fitness_score,
        }
    
    async def evolve_generation(
        self,
        strategy_type: str,
        evolution_strategy: EvolutionStrategy = EvolutionStrategy.GENETIC,
    ) -> Dict[str, Any]:
        """
        Evolve strategy generation.
        
        Args:
            strategy_type: Strategy type
            evolution_strategy: Evolution approach
            
        Returns:
            Evolution result
        """
        population_ids = self._populations.get(strategy_type, [])
        
        if len(population_ids) < 2:
            return {
                "success": False,
                "reason": "Insufficient population",
            }
        
        population = [self._strategies[sid] for sid in population_ids]
        
        # Sort by fitness
        population.sort(key=lambda s: s.fitness_score, reverse=True)
        
        # Select elite strategies
        elite = population[:self.elitism_count]
        
        # Generate new candidates
        new_candidates = []
        
        if evolution_strategy == EvolutionStrategy.GENETIC:
            # Genetic algorithm: crossover + mutation
            while len(new_candidates) < self.population_size - self.elitism_count:
                # Select parents (tournament selection)
                parent1 = self._tournament_select(population)
                parent2 = self._tournament_select(population)
                
                # Crossover
                child_params = self._crossover(
                    parent1.parameters,
                    parent2.parameters,
                )
                
                # Mutation
                if random.random() < self.mutation_rate:
                    child_params = self._mutate(child_params)
                    
                    async with self._lock:
                        self._stats["mutations"] += 1
                
                # Create child
                result = await self.create_strategy(
                    strategy_type=strategy_type,
                    parameters=child_params,
                    parent_id=parent1.candidate_id,
                )
                
                new_candidates.append(result["candidate_id"])
                
                async with self._lock:
                    self._stats["crossovers"] += 1
        
        elif evolution_strategy == EvolutionStrategy.MUTATION:
            # Pure mutation
            for candidate in population[:self.population_size - self.elitism_count]:
                mutated_params = self._mutate(candidate.parameters)
                
                result = await self.create_strategy(
                    strategy_type=strategy_type,
                    parameters=mutated_params,
                    parent_id=candidate.candidate_id,
                )
                
                new_candidates.append(result["candidate_id"])
                
                async with self._lock:
                    self._stats["mutations"] += 1
        
        # Create episode
        episode = LearningEpisode(
            episode_id=f"episode_{len(self._episodes)}",
            learning_domain="strategy_evolution",
            algorithm=LearningAlgorithm.EVOLUTIONARY,
            state_before={"population_size": len(population)},
            actions_taken=[
                {
                    "evolution_strategy": evolution_strategy.value,
                    "new_candidates": len(new_candidates),
                }
            ],
            rewards=[max(c.fitness_score for c in elite)],
            state_after={"best_fitness": max(c.fitness_score for c in elite)},
            total_reward=sum(c.fitness_score for c in elite),
            success=True,
            timestamp=datetime.utcnow(),
            duration_ms=0.0,
        )
        
        async with self._lock:
            self._episodes.append(episode)
            self._stats["generations"] += 1
        
        self._logger.info(
            f"Evolved generation for {strategy_type}: "
            f"{len(new_candidates)} new candidates"
        )
        
        return {
            "success": True,
            "episode_id": episode.episode_id,
            "new_candidates": len(new_candidates),
            "best_fitness": max(c.fitness_score for c in elite),
        }
    
    async def get_best_strategy(
        self,
        strategy_type: str,
    ) -> Optional[StrategyCandidate]:
        """
        Get best strategy for type.
        
        Args:
            strategy_type: Strategy type
            
        Returns:
            Best strategy or None
        """
        best_id = self._best_strategies.get(strategy_type)
        if best_id:
            return self._strategies[best_id]
        return None
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get evolution statistics."""
        async with self._lock:
            return dict(self._stats)
    
    def _tournament_select(
        self,
        population: List[StrategyCandidate],
        tournament_size: int = 3,
    ) -> StrategyCandidate:
        """Tournament selection."""
        tournament = random.sample(population, min(tournament_size, len(population)))
        return max(tournament, key=lambda s: s.fitness_score)
    
    def _crossover(
        self,
        params1: Dict[str, Any],
        params2: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Crossover two parameter sets."""
        child_params = {}
        
        all_keys = set(params1.keys()).union(set(params2.keys()))
        
        for key in all_keys:
            # Random choice from parents
            if random.random() < 0.5:
                child_params[key] = params1.get(key, params2.get(key))
            else:
                child_params[key] = params2.get(key, params1.get(key))
        
        return child_params
    
    def _mutate(
        self,
        parameters: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Mutate parameters."""
        mutated = dict(parameters)
        
        # Select random parameter to mutate
        if mutated:
            key = random.choice(list(mutated.keys()))
            value = mutated[key]
            
            # Mutate based on type
            if isinstance(value, float):
                # Add Gaussian noise
                mutated[key] = value * (1 + random.gauss(0, 0.1))
            elif isinstance(value, int):
                # Add random offset
                mutated[key] = value + random.randint(-2, 2)
            elif isinstance(value, bool):
                # Flip
                mutated[key] = not value
        
        return mutated
