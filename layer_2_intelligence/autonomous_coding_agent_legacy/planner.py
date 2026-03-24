"""
Task planning module - breaks goals into concrete development steps.
"""

from typing import List
import re


def plan_tasks(goal: str, llm_func) -> List[str]:
    """
    Break a high-level goal into ordered, testable development steps.
    
    Args:
        goal: High-level description of what to build
        llm_func: LLM interface function
        
    Returns:
        List of concrete development steps
    """
    prompt = f"""You are a senior software architect planning a development project.

Goal:
{goal}

Break this into an ordered list of concrete, testable development steps.

Requirements for each step:
- Must result in working, executable code
- Must be independently testable
- Must be specific and measurable
- Should build incrementally on previous steps
- Include setup, implementation, testing, and validation

Return ONLY a numbered list, one step per line.
Format: "1. Step description"

Example format:
1. Set up project structure and dependencies
2. Implement core data models
3. Create basic API interface
4. Add input validation
5. Implement error handling
6. Write unit tests
7. Add integration tests
8. Optimize performance

Now plan the steps for the given goal:"""

    response = llm_func(prompt)
    return parse_steps(response)


def parse_steps(response: str) -> List[str]:
    """
    Parse numbered steps from LLM response.
    
    Args:
        response: Raw LLM response text
        
    Returns:
        List of step descriptions
    """
    steps = []
    
    # Match patterns like "1. Step", "1) Step", "1 - Step", etc.
    patterns = [
        r'^\d+\.\s+(.+)$',  # "1. Step"
        r'^\d+\)\s+(.+)$',  # "1) Step"
        r'^\d+\s+-\s+(.+)$',  # "1 - Step"
        r'^\d+:\s+(.+)$',  # "1: Step"
    ]
    
    for line in response.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
            
        for pattern in patterns:
            match = re.match(pattern, line)
            if match:
                steps.append(match.group(1).strip())
                break
    
    # If no numbered steps found, try to split by newlines
    if not steps:
        steps = [
            line.strip() 
            for line in response.strip().split('\n') 
            if line.strip() and not line.strip().startswith('#')
        ]
    
    return steps


def replan_from_failure(
    original_goal: str,
    failed_step: str,
    error: str,
    llm_func
) -> List[str]:
    """
    Replan when a step fails badly.
    
    Args:
        original_goal: Original goal
        failed_step: Step that failed
        error: Error message
        llm_func: LLM interface
        
    Returns:
        Revised plan
    """
    prompt = f"""You are a senior software architect revising a development plan.

Original Goal:
{original_goal}

Failed Step:
{failed_step}

Error:
{error}

The current approach failed. Create a revised plan that:
1. Avoids the error that occurred
2. Breaks down the failed step into smaller, safer steps
3. Adds necessary prerequisites or setup steps
4. Maintains the original goal

Return a complete revised plan as a numbered list."""

    response = llm_func(prompt)
    return parse_steps(response)


def estimate_complexity(step: str, llm_func) -> dict:
    """
    Estimate complexity of a development step.
    
    Args:
        step: Development step description
        llm_func: LLM interface
        
    Returns:
        Dictionary with complexity metrics
    """
    prompt = f"""You are a senior engineer estimating task complexity.

Task:
{step}

Estimate the following on a scale of 1-10:
- Technical Complexity: How hard is the implementation?
- Testing Complexity: How hard is it to validate?
- Risk Level: How likely is it to fail or cause issues?

Also estimate:
- Lines of Code: Approximate number
- Time Estimate: In minutes

Return in this exact format:
Technical: X
Testing: Y
Risk: Z
LOC: N
Time: M minutes"""

    response = llm_func(prompt)
    
    # Parse response
    complexity = {
        'technical': 5,
        'testing': 5,
        'risk': 5,
        'loc': 50,
        'time_minutes': 30
    }
    
    for line in response.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()
            
            try:
                if key == 'technical':
                    complexity['technical'] = int(value)
                elif key == 'testing':
                    complexity['testing'] = int(value)
                elif key == 'risk':
                    complexity['risk'] = int(value)
                elif key == 'loc':
                    complexity['loc'] = int(value)
                elif key == 'time':
                    # Extract number from "30 minutes"
                    complexity['time_minutes'] = int(''.join(filter(str.isdigit, value)))
            except ValueError:
                pass
    
    return complexity
