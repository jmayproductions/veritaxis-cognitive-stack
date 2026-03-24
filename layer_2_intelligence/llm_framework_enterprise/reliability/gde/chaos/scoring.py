"""
Resilience Scoring - Quantitative Reliability Metrics

Converts chaos run history into actionable scores.

Scoring Philosophy:
- 100 = Perfect graceful degradation
- 0 = Catastrophic failure
- Penalties for hard stops, indecision, user-facing errors

This is the "money part" - it makes reliability comparable and trackable.
"""

from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class ScoreBreakdown:
    """
    Detailed score breakdown for analysis.
    
    Attributes:
        base_score: Starting score (100)
        hard_stop_penalty: Points lost to hard stops
        indecision_penalty: Points lost to flapping/no strategy
        warn_user_penalty: Points lost to user-facing warnings
        latency_penalty: Points lost to excessive latency
        error_penalty: Points lost to high error rates
        final_score: Total score after penalties
        notes: Explanatory notes
    """
    base_score: float = 100.0
    hard_stop_penalty: float = 0.0
    indecision_penalty: float = 0.0
    warn_user_penalty: float = 0.0
    latency_penalty: float = 0.0
    error_penalty: float = 0.0
    final_score: float = 100.0
    notes: List[str] = None
    
    def __post_init__(self):
        if self.notes is None:
            self.notes = []


def resilience_score(history: List[Any]) -> float:
    """
    Calculate resilience score from chaos run history.
    
    Scoring:
    - Start at 100 (perfect)
    - Deduct for each degradation event:
      * hard_stop: -50 (catastrophic)
      * None/null strategy: -20 (indecision/flapping)
      * warn_user: -5 (user-facing error)
      * Other strategies: -2 (graceful degradation)
    - Minimum score: 0
    
    Args:
        history: List of ChaosStep objects or step dicts from ChaosRunner
        
    Returns:
        Score from 0-100 (higher = more resilient)
        
    Example:
        >>> score = resilience_score(result.steps)
        >>> if score >= 80:
        ...     print("Excellent resilience!")
    """
    score = 100.0
    
    for step in history:
        # Handle both ChaosStep objects and dicts
        if hasattr(step, 'strategy_chosen'):
            strategy = step.strategy_chosen
        elif isinstance(step, dict):
            strategy = step.get("strategy") or step.get("strategy_chosen")
        else:
            continue
        
        if strategy == "hard_stop":
            score -= 50  # Catastrophic - service unavailable
        elif strategy is None or strategy == "none":
            score -= 20  # Indecision - flapping or no action
        elif strategy == "warn_user":
            score -= 5   # User-facing error
        elif strategy:
            score -= 2   # Graceful degradation (small penalty)
    
    return max(score, 0.0)


def score_with_details(result) -> ScoreBreakdown:
    """
    Calculate score with detailed breakdown.
    
    Args:
        result: ChaosResult or list of steps
        
    Returns:
        ScoreBreakdown with penalties and notes
        
    Example:
        >>> breakdown = score_with_details(result)
        >>> print(f"Score: {breakdown.final_score}")
        >>> print(f"Hard stops: {breakdown.hard_stop_penalty}")
        >>> for note in breakdown.notes:
        ...     print(f"  - {note}")
    """
    breakdown = ScoreBreakdown()
    
    # Extract steps
    if hasattr(result, 'steps'):
        steps = result.steps
    else:
        steps = result
    
    # Analyze each step
    hard_stops = 0
    indecisions = 0
    warn_users = 0
    graceful = 0
    max_latency = 0
    max_error_rate = 0.0
    
    for step in steps:
        # Get strategy
        if hasattr(step, 'strategy_chosen'):
            strategy = step.strategy_chosen
            signals = step.signals_after
        else:
            strategy = step.get("strategy") or step.get("strategy_chosen")
            signals = step.get("signals_after", {})
        
        # Count strategy types
        if strategy == "hard_stop":
            hard_stops += 1
            breakdown.notes.append(f"Step {step.step_number if hasattr(step, 'step_number') else '?'}: Hard stop triggered")
        elif strategy is None or strategy == "none":
            indecisions += 1
            breakdown.notes.append(f"Step {step.step_number if hasattr(step, 'step_number') else '?'}: No strategy chosen (indecision)")
        elif strategy == "warn_user":
            warn_users += 1
            breakdown.notes.append(f"Step {step.step_number if hasattr(step, 'step_number') else '?'}: User warning issued")
        elif strategy:
            graceful += 1
        
        # Track signal extremes
        if signals:
            latency = signals.get('latency_ms', 0)
            error_rate = signals.get('error_rate', 0.0)
            
            max_latency = max(max_latency, latency)
            max_error_rate = max(max_error_rate, error_rate)
    
    # Calculate penalties
    breakdown.hard_stop_penalty = hard_stops * 50
    breakdown.indecision_penalty = indecisions * 20
    breakdown.warn_user_penalty = warn_users * 5
    
    # Latency penalty (over 5s)
    if max_latency > 5000:
        breakdown.latency_penalty = min(10, (max_latency - 5000) / 1000)
        breakdown.notes.append(f"High latency: {max_latency}ms")
    
    # Error rate penalty (over 30%)
    if max_error_rate > 0.3:
        breakdown.error_penalty = min(15, (max_error_rate - 0.3) * 50)
        breakdown.notes.append(f"High error rate: {max_error_rate:.1%}")
    
    # Calculate final score
    breakdown.final_score = max(
        0.0,
        breakdown.base_score
        - breakdown.hard_stop_penalty
        - breakdown.indecision_penalty
        - breakdown.warn_user_penalty
        - breakdown.latency_penalty
        - breakdown.error_penalty
    )
    
    # Add summary note
    if breakdown.final_score >= 90:
        breakdown.notes.insert(0, "Excellent resilience - minimal degradation")
    elif breakdown.final_score >= 70:
        breakdown.notes.insert(0, "Good resilience - graceful degradation")
    elif breakdown.final_score >= 50:
        breakdown.notes.insert(0, "Moderate resilience - some service impact")
    elif breakdown.final_score >= 30:
        breakdown.notes.insert(0, "Poor resilience - significant degradation")
    else:
        breakdown.notes.insert(0, "Critical failures - service unavailability")
    
    return breakdown


def compare_scores(results: List) -> Dict[str, Any]:
    """
    Compare multiple chaos run results.
    
    Args:
        results: List of ChaosResult instances
        
    Returns:
        Dict with comparative analysis
        
    Example:
        >>> comparison = compare_scores([result1, result2, result3])
        >>> print(f"Best: {comparison['best_scenario']}")
        >>> print(f"Worst: {comparison['worst_scenario']}")
    """
    if not results:
        return {"error": "No results to compare"}
    
    scored = []
    for result in results:
        breakdown = score_with_details(result)
        scored.append({
            "scenario": result.scenario_name if hasattr(result, 'scenario_name') else "unknown",
            "score": breakdown.final_score,
            "hard_stops": breakdown.hard_stop_penalty / 50,
            "indecisions": breakdown.indecision_penalty / 20,
        })
    
    # Sort by score
    scored.sort(key=lambda x: x['score'], reverse=True)
    
    return {
        "total_scenarios": len(scored),
        "best_scenario": scored[0]['scenario'],
        "best_score": scored[0]['score'],
        "worst_scenario": scored[-1]['scenario'],
        "worst_score": scored[-1]['score'],
        "average_score": sum(s['score'] for s in scored) / len(scored),
        "all_scores": scored,
    }


def regression_detection(baseline_score: float, new_score: float, threshold: float = 5.0) -> Dict[str, Any]:
    """
    Detect resilience regression.
    
    Args:
        baseline_score: Previous/expected score
        new_score: Current score
        threshold: Acceptable degradation (default 5 points)
        
    Returns:
        Dict with regression analysis
        
    Example:
        >>> regression = regression_detection(85.0, 72.0)
        >>> if regression['is_regression']:
        ...     print(f"ALERT: {regression['message']}")
    """
    delta = new_score - baseline_score
    is_regression = delta < -threshold
    
    return {
        "is_regression": is_regression,
        "baseline": baseline_score,
        "current": new_score,
        "delta": delta,
        "threshold": threshold,
        "message": (
            f"Regression detected: {abs(delta):.1f} point drop"
            if is_regression
            else f"No regression (delta: {delta:+.1f})"
        ),
    }


def sla_compliance(score: float, sla_threshold: float = 75.0) -> bool:
    """
    Check if score meets SLA threshold.
    
    Args:
        score: Resilience score
        sla_threshold: Minimum acceptable score
        
    Returns:
        True if compliant
        
    Example:
        >>> if sla_compliance(result.resilience_score, 80.0):
        ...     print("✓ SLA met")
    """
    return score >= sla_threshold
