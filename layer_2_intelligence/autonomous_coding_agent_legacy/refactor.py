"""
Code refactoring module - improves code quality without changing behavior.
"""


def refactor_code(code: str, llm_func, focus: str = "all") -> str:
    """
    Refactor code for quality improvements.
    
    Args:
        code: Source code
        llm_func: LLM interface
        focus: What to focus on ("all", "readability", "performance", etc.)
        
    Returns:
        Refactored code
    """
    focus_guidance = {
        "all": "clarity, correctness, maintainability, and performance",
        "readability": "code clarity and readability",
        "performance": "execution speed and efficiency",
        "maintainability": "long-term maintainability",
        "pythonic": "idiomatic Python style",
    }
    
    guidance = focus_guidance.get(focus, focus_guidance["all"])
    
    prompt = f"""You are a senior engineer refactoring code.

Refactor this code for: {guidance}

Current Code:
```python
{code}
```

Requirements:
1. Do NOT change external behavior or API
2. Preserve all functionality
3. Improve: {guidance}
4. Follow PEP 8 style guide
5. Use Python best practices
6. Add type hints if missing
7. Improve variable/function names if needed

Output only the refactored code:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    refactored = extract_first_code_block(response)
    
    return refactored if refactored else code


def optimize_performance(code: str, llm_func) -> str:
    """
    Optimize code for performance.
    
    Args:
        code: Source code
        llm_func: LLM interface
        
    Returns:
        Optimized code
    """
    prompt = f"""You are a performance optimization expert.

Optimize this code for speed and efficiency:

```python
{code}
```

Apply these optimizations where appropriate:
1. Use list comprehensions instead of loops
2. Cache expensive computations
3. Use built-in functions (map, filter, etc.)
4. Avoid repeated work
5. Use generators for large datasets
6. Optimize algorithm complexity
7. Use appropriate data structures

Do NOT change the external behavior.
Output only the optimized code:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    optimized = extract_first_code_block(response)
    
    return optimized if optimized else code


def make_pythonic(code: str, llm_func) -> str:
    """
    Make code more Pythonic.
    
    Args:
        code: Source code
        llm_func: LLM interface
        
    Returns:
        More Pythonic code
    """
    prompt = f"""You are a Python expert making code more Pythonic.

Make this code more idiomatic Python:

```python
{code}
```

Apply Python idioms:
1. Use context managers (with statements)
2. Use enumerate() instead of range(len())
3. Use zip() for parallel iteration
4. Use f-strings for formatting
5. Use dictionary/set comprehensions
6. Use unpacking where appropriate
7. Follow "There should be one obvious way"
8. Use descriptive names

Output only the Pythonic code:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    pythonic = extract_first_code_block(response)
    
    return pythonic if pythonic else code


def remove_code_smells(code: str, llm_func) -> str:
    """
    Remove common code smells.
    
    Args:
        code: Source code
        llm_func: LLM interface
        
    Returns:
        Code with smells removed
    """
    prompt = f"""You are an expert at identifying and fixing code smells.

Fix code smells in this code:

```python
{code}
```

Address these issues:
1. Long functions (break into smaller functions)
2. Repeated code (extract common logic)
3. Magic numbers (use named constants)
4. Deep nesting (reduce complexity)
5. Unclear names (use descriptive names)
6. Too many parameters (use data classes)
7. Global state (minimize globals)

Output the cleaned code:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    cleaned = extract_first_code_block(response)
    
    return cleaned if cleaned else code


def add_type_hints(code: str, llm_func) -> str:
    """
    Add comprehensive type hints.
    
    Args:
        code: Source code
        llm_func: LLM interface
        
    Returns:
        Code with type hints
    """
    prompt = f"""You are an expert at Python type hints.

Add comprehensive type hints to this code:

```python
{code}
```

Requirements:
1. Add hints to all function parameters
2. Add return type hints
3. Use proper types from typing module
4. Use generics where appropriate (List[str], Dict[str, int], etc.)
5. Use Optional for optional parameters
6. Use Union for multiple types
7. Add type hints to class attributes

Output the code with type hints:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    typed = extract_first_code_block(response)
    
    return typed if typed else code


def split_long_function(code: str, function_name: str, llm_func) -> str:
    """
    Split a long function into smaller functions.
    
    Args:
        code: Source code containing the function
        function_name: Name of function to split
        llm_func: LLM interface
        
    Returns:
        Code with function split into smaller functions
    """
    prompt = f"""You are an expert at refactoring long functions.

Split the '{function_name}' function into smaller, focused functions:

```python
{code}
```

Requirements:
1. Each new function should do ONE thing
2. Use descriptive function names
3. Keep the original function as a coordinator
4. Preserve all original functionality
5. Make helper functions private (_function_name) if appropriate

Output the refactored code:"""

    response = llm_func(prompt)
    
    from .coder import extract_first_code_block
    split = extract_first_code_block(response)
    
    return split if split else code
