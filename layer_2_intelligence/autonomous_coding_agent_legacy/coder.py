"""
Code generation module - writes and modifies code to complete tasks.
"""

from typing import Optional
import os


def write_code(
    step: str,
    workspace_snapshot: dict[str, str],
    context: str,
    llm_func
) -> dict[str, str]:
    """
    Generate or modify code to complete a development step.
    
    Args:
        step: Current development task
        workspace_snapshot: Current files {filename: content}
        context: Additional context (errors, requirements, etc.)
        llm_func: LLM interface function
        
    Returns:
        Dictionary of {filename: new_content} to write
    """
    # Build workspace context
    workspace_context = "\n\n".join([
        f"=== {filename} ===\n{content}"
        for filename, content in workspace_snapshot.items()
    ]) if workspace_snapshot else "Empty workspace"
    
    prompt = f"""You are a principal Python engineer writing production-quality code.

Current Task:
{step}

Existing Workspace:
{workspace_context}

Additional Context:
{context}

Write the code needed to complete this task. Follow these rules:

1. Write clean, idiomatic Python
2. Include docstrings and type hints
3. Handle errors appropriately
4. Make code testable
5. Follow PEP 8 style guidelines
6. Write defensive code with validation

Output format:
For each file you create or modify, use this exact format:

FILE: filename.py
```python
# code here
```

FILE: another_file.py
```python
# more code
```

Only output the files that need to be created or modified.
Do not include explanations outside the file blocks.

Now write the code:"""

    response = llm_func(prompt)
    return parse_code_blocks(response)


def parse_code_blocks(response: str) -> dict[str, str]:
    """
    Parse FILE: blocks from LLM response.
    
    Args:
        response: Raw LLM response
        
    Returns:
        Dictionary of {filename: content}
    """
    files = {}
    current_file = None
    current_content = []
    in_code_block = False
    
    for line in response.split('\n'):
        # Check for FILE: marker
        if line.strip().startswith('FILE:'):
            # Save previous file if exists
            if current_file and current_content:
                files[current_file] = '\n'.join(current_content).strip()
            
            # Start new file
            current_file = line.split('FILE:', 1)[1].strip()
            current_content = []
            in_code_block = False
            continue
        
        # Check for code block markers
        if line.strip().startswith('```'):
            in_code_block = not in_code_block
            continue
        
        # Collect content if we're in a file
        if current_file:
            if in_code_block or not line.strip().startswith('```'):
                current_content.append(line)
    
    # Save last file
    if current_file and current_content:
        files[current_file] = '\n'.join(current_content).strip()
    
    # Fallback: if no FILE: markers, try to extract single code block
    if not files and '```python' in response:
        code = extract_first_code_block(response)
        if code:
            files['main.py'] = code
    
    return files


def extract_first_code_block(text: str) -> Optional[str]:
    """Extract first ```python code block from text."""
    lines = text.split('\n')
    code_lines = []
    in_block = False
    
    for line in lines:
        if line.strip().startswith('```python'):
            in_block = True
            continue
        elif line.strip().startswith('```') and in_block:
            break
        elif in_block:
            code_lines.append(line)
    
    return '\n'.join(code_lines).strip() if code_lines else None


def improve_code_quality(code: str, focus: str, llm_func) -> str:
    """
    Improve specific aspect of code quality.
    
    Args:
        code: Source code
        focus: What to improve (e.g., "performance", "readability", "error handling")
        llm_func: LLM interface
        
    Returns:
        Improved code
    """
    prompt = f"""You are a senior engineer improving code quality.

Focus: {focus}

Current Code:
```python
{code}
```

Improve this code specifically for: {focus}

Requirements:
- Do not change the external behavior or API
- Maintain all existing functionality
- Add improvements focused on: {focus}
- Keep the code clean and readable

Output only the improved code, no explanations:"""

    response = llm_func(prompt)
    improved = extract_first_code_block(response)
    return improved if improved else code


def add_tests(code: str, filename: str, llm_func) -> str:
    """
    Generate test code for existing implementation.
    
    Args:
        code: Source code to test
        filename: Name of source file
        llm_func: LLM interface
        
    Returns:
        Test code using pytest
    """
    prompt = f"""You are a test engineer writing comprehensive tests.

Source File: {filename}
```python
{code}
```

Write pytest tests that cover:
1. Happy path scenarios
2. Edge cases
3. Error conditions
4. Boundary values

Use pytest best practices:
- Descriptive test names
- Arrange-Act-Assert pattern
- Fixtures for setup
- Parametrize for multiple cases

Output only the test code:"""

    response = llm_func(prompt)
    test_code = extract_first_code_block(response)
    return test_code if test_code else ""


def generate_docstrings(code: str, llm_func) -> str:
    """
    Add comprehensive docstrings to code.
    
    Args:
        code: Source code
        llm_func: LLM interface
        
    Returns:
        Code with docstrings added
    """
    prompt = f"""You are a documentation expert.

Add comprehensive Google-style docstrings to all functions and classes:

```python
{code}
```

Include:
- One-line summary
- Detailed description if needed
- Args with types
- Returns with type
- Raises for exceptions

Output only the code with docstrings:"""

    response = llm_func(prompt)
    documented = extract_first_code_block(response)
    return documented if documented else code
