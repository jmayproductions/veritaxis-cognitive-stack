"""
Evaluation module - judges whether code execution succeeded.
"""

from .models import ExecutionResult


def evaluate(
    step: str,
    execution: ExecutionResult,
    llm_func,
    strict: bool = False
) -> tuple[bool, str]:
    """
    Evaluate if a development step succeeded.
    
    Args:
        step: Development task description
        execution: Result from running the code
        llm_func: LLM interface function
        strict: If True, require perfect execution
        
    Returns:
        (success, explanation)
    """
    # Fast fail conditions
    if execution.timed_out:
        return False, "Execution timed out"
    
    if strict and execution.exit_code != 0:
        return False, f"Non-zero exit code: {execution.exit_code}"
    
    # For non-strict mode, use LLM to judge
    prompt = f"""You are a test engineer evaluating code execution.

Task:
{step}

Execution Results:
Exit Code: {execution.exit_code}
Duration: {execution.duration_seconds:.2f}s
Timed Out: {execution.timed_out}

Standard Output:
{execution.stdout}

Standard Error:
{execution.stderr}

Question: Did the task succeed?

Consider:
1. Exit code (0 = success, non-zero = failure)
2. Output indicates expected behavior
3. No critical errors in stderr
4. Warnings are acceptable if functionality works

Answer with one word first (YES or NO), then explain in one sentence.

Format:
VERDICT: YES/NO
REASON: Your explanation"""

    response = llm_func(prompt)
    
    # Parse response
    verdict_line = ""
    reason_line = ""
    
    for line in response.split('\n'):
        if line.strip().startswith('VERDICT:'):
            verdict_line = line.split(':', 1)[1].strip().upper()
        elif line.strip().startswith('REASON:'):
            reason_line = line.split(':', 1)[1].strip()
    
    success = 'YES' in verdict_line
    explanation = reason_line if reason_line else "LLM evaluation"
    
    return success, explanation


def evaluate_tests(
    execution: ExecutionResult,
    min_pass_rate: float = 1.0
) -> tuple[bool, str, dict]:
    """
    Evaluate pytest test results.
    
    Args:
        execution: Result from running tests
        min_pass_rate: Minimum pass rate (0.0 - 1.0)
        
    Returns:
        (success, explanation, metrics)
    """
    metrics = {
        'total': 0,
        'passed': 0,
        'failed': 0,
        'errors': 0,
        'skipped': 0,
        'pass_rate': 0.0
    }
    
    # Parse pytest output
    output = execution.stdout + execution.stderr
    
    # Look for pytest summary line
    # Example: "5 passed, 2 failed, 1 skipped in 1.23s"
    import re
    
    summary_pattern = r'(\d+)\s+passed|(\d+)\s+failed|(\d+)\s+error|(\d+)\s+skipped'
    matches = re.findall(summary_pattern, output, re.IGNORECASE)
    
    for match in matches:
        if match[0]:  # passed
            metrics['passed'] = int(match[0])
        elif match[1]:  # failed
            metrics['failed'] = int(match[1])
        elif match[2]:  # error
            metrics['errors'] = int(match[2])
        elif match[3]:  # skipped
            metrics['skipped'] = int(match[3])
    
    metrics['total'] = (
        metrics['passed'] + 
        metrics['failed'] + 
        metrics['errors'] + 
        metrics['skipped']
    )
    
    if metrics['total'] > 0:
        metrics['pass_rate'] = metrics['passed'] / metrics['total']
    
    # Evaluate success
    if metrics['total'] == 0:
        return False, "No tests found", metrics
    
    if metrics['errors'] > 0:
        return False, f"{metrics['errors']} test errors occurred", metrics
    
    if metrics['pass_rate'] < min_pass_rate:
        return False, (
            f"Pass rate {metrics['pass_rate']:.1%} below threshold "
            f"{min_pass_rate:.1%}"
        ), metrics
    
    return True, f"Tests passed ({metrics['passed']}/{metrics['total']})", metrics


def evaluate_code_quality(
    execution: ExecutionResult,
    max_issues: int = 0
) -> tuple[bool, str]:
    """
    Evaluate linter/type checker results.
    
    Args:
        execution: Result from linter
        max_issues: Maximum acceptable issues
        
    Returns:
        (success, explanation)
    """
    if execution.exit_code == 0:
        return True, "No code quality issues"
    
    # Count issues in output
    output = execution.stdout + execution.stderr
    
    # This is a simple count - could be more sophisticated
    issue_count = len([
        line for line in output.split('\n')
        if line.strip() and not line.startswith(('=', '-', 'Using'))
    ])
    
    if issue_count <= max_issues:
        return True, f"{issue_count} minor issues (acceptable)"
    
    return False, f"{issue_count} code quality issues found"


def check_test_coverage(
    workspace_path: str,
    min_coverage: float = 0.8
) -> tuple[bool, float]:
    """
    Check test coverage percentage.
    
    Args:
        workspace_path: Path to workspace
        min_coverage: Minimum coverage threshold
        
    Returns:
        (meets_threshold, coverage_percentage)
    """
    import subprocess
    
    try:
        # Run pytest with coverage
        result = subprocess.run(
            ["pytest", "--cov=.", "--cov-report=term-missing"],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=workspace_path
        )
        
        # Parse coverage from output
        # Look for line like "TOTAL    100    20    80%"
        import re
        coverage_pattern = r'TOTAL\s+\d+\s+\d+\s+(\d+)%'
        match = re.search(coverage_pattern, result.stdout)
        
        if match:
            coverage = float(match.group(1)) / 100.0
            return coverage >= min_coverage, coverage
        
    except Exception:
        pass
    
    return False, 0.0
