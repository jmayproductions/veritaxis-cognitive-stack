"""
Debugging module - fixes code failures.
"""

from .models import ExecutionResult


def debug_code(
    step: str,
    error: str,
    code: str,
    llm_func,
    attempt: int = 1
) -> str:
    """
    Debug and fix failing code.
    
    Args:
        step: Development task
        error: Error message/output
        code: Current code that's failing
        llm_func: LLM interface
        attempt: Which debug attempt this is
        
    Returns:
        Fixed code
    """
    prompt = f"""You are a debugging expert fixing a code failure.

Task:
{step}

Error (Attempt #{attempt}):
{error}

Current Code:
```python
{code}
```

Instructions:
1. Identify the root cause of the error
2. Fix the specific issue
3. Do not change unrelated code
4. Preserve the original functionality
5. Add defensive programming if needed

Output ONLY the corrected code with no explanations:"""

    response = llm_func(prompt)
    
    # Extract code block
    from .coder import extract_first_code_block
    fixed = extract_first_code_block(response)
    
    return fixed if fixed else code


def analyze_error(error: str, llm_func) -> dict:
    """
    Analyze an error to understand root cause.
    
    Args:
        error: Error message/traceback
        llm_func: LLM interface
        
    Returns:
        Analysis dictionary
    """
    prompt = f"""You are an expert at analyzing Python errors.

Error:
{error}

Provide a structured analysis:

1. ERROR TYPE: (e.g., SyntaxError, TypeError, etc.)
2. ROOT CAUSE: (what actually caused this)
3. LOCATION: (where in the code)
4. SEVERITY: (CRITICAL/HIGH/MEDIUM/LOW)
5. FIX STRATEGY: (how to fix it)

Use this exact format:"""

    response = llm_func(prompt)
    
    # Parse response
    analysis = {
        'error_type': 'Unknown',
        'root_cause': 'Unknown',
        'location': 'Unknown',
        'severity': 'MEDIUM',
        'fix_strategy': 'Unknown'
    }
    
    for line in response.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip().lower().replace(' ', '_')
            value = value.strip()
            
            if 'error' in key and 'type' in key:
                analysis['error_type'] = value
            elif 'root' in key or 'cause' in key:
                analysis['root_cause'] = value
            elif 'location' in key:
                analysis['location'] = value
            elif 'severity' in key:
                analysis['severity'] = value.upper()
            elif 'fix' in key or 'strategy' in key:
                analysis['fix_strategy'] = value
    
    return analysis


def suggest_fixes(
    code: str,
    error: str,
    llm_func,
    num_suggestions: int = 3
) -> list[dict]:
    """
    Generate multiple fix suggestions.
    
    Args:
        code: Current code
        error: Error message
        llm_func: LLM interface
        num_suggestions: Number of different fixes to suggest
        
    Returns:
        List of fix suggestions
    """
    prompt = f"""You are a debugging expert.

Code:
```python
{code}
```

Error:
{error}

Suggest {num_suggestions} different ways to fix this error.
For each suggestion:

OPTION X:
DESCRIPTION: Brief description
PROS: What's good about this approach
CONS: What are the downsides
CODE:
```python
# fixed code here
```

Provide all {num_suggestions} options:"""

    response = llm_func(prompt)
    
    # Parse suggestions
    suggestions = []
    current_option = None
    
    lines = response.split('\n')
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        if line.startswith('OPTION'):
            if current_option:
                suggestions.append(current_option)
            current_option = {
                'description': '',
                'pros': '',
                'cons': '',
                'code': ''
            }
        elif current_option:
            if line.startswith('DESCRIPTION:'):
                current_option['description'] = line.split(':', 1)[1].strip()
            elif line.startswith('PROS:'):
                current_option['pros'] = line.split(':', 1)[1].strip()
            elif line.startswith('CONS:'):
                current_option['cons'] = line.split(':', 1)[1].strip()
            elif line.startswith('CODE:'):
                # Collect code block
                code_lines = []
                i += 1
                in_code = False
                
                while i < len(lines):
                    if lines[i].strip().startswith('```'):
                        if in_code:
                            break
                        in_code = True
                    elif in_code:
                        code_lines.append(lines[i])
                    elif lines[i].strip().startswith('OPTION'):
                        i -= 1
                        break
                    i += 1
                
                current_option['code'] = '\n'.join(code_lines).strip()
        
        i += 1
    
    if current_option:
        suggestions.append(current_option)
    
    return suggestions


def add_error_handling(code: str, llm_func) -> str:
    """
    Add comprehensive error handling to code.
    
    Args:
        code: Source code
        llm_func: LLM interface
        
    Returns:
        Code with error handling added
    """
    prompt = f"""You are an expert at defensive programming.

Add comprehensive error handling to this code:

```python
{code}
```

Requirements:
1. Add try-except blocks where appropriate
2. Validate inputs
3. Handle edge cases
4. Add helpful error messages
5. Use specific exception types
6. Don't catch exceptions you can't handle
7. Preserve original functionality

Output only the code with error handling:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    hardened = extract_first_code_block(response)
    
    return hardened if hardened else code


def simplify_for_debugging(code: str, llm_func) -> str:
    """
    Simplify complex code to isolate issues.
    
    Args:
        code: Complex failing code
        llm_func: LLM interface
        
    Returns:
        Simplified version
    """
    prompt = f"""You are debugging complex code by simplifying it.

Simplify this code to its essential logic:

```python
{code}
```

Requirements:
1. Remove unnecessary complexity
2. Keep core functionality
3. Remove optimizations temporarily
4. Make it easier to debug
5. Add print statements for key values

Output the simplified code:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    simplified = extract_first_code_block(response)
    
    return simplified if simplified else code


def add_debug_logging(code: str, llm_func) -> str:
    """
    Add debug logging to code.
    
    Args:
        code: Source code
        llm_func: LLM interface
        
    Returns:
        Code with debug logging
    """
    prompt = f"""Add debug logging to help diagnose issues:

```python
{code}
```

Requirements:
1. Import logging module
2. Add logger = logging.getLogger(__name__)
3. Log function entry/exit
4. Log important variable values
5. Log decision points
6. Use appropriate log levels (DEBUG, INFO, WARNING, ERROR)

Output the code with logging:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    logged = extract_first_code_block(response)
    
    return logged if logged else code
