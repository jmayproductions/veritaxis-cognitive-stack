"""
Simple test to verify the autonomous coding agent works.
"""

from autonomous_coding_agent import autonomous_loop
from autonomous_coding_agent.models import SafetyConfig


def mock_llm(prompt: str) -> str:
    """Mock LLM for testing without API costs."""
    
    # Detect what kind of prompt this is and return appropriate mock response
    prompt_lower = prompt.lower()
    
    # Planning prompt
    if "break this into" in prompt_lower or "development steps" in prompt_lower:
        return """
1. Create main.py with hello world function
2. Add error handling
3. Write tests in test_main.py
4. Add documentation
"""
    
    # Code writing prompt
    if "write" in prompt_lower and "code" in prompt_lower:
        if "hello world" in prompt_lower:
            return """
FILE: main.py
```python
def hello_world():
    \"\"\"Print hello world.\"\"\"
    print("Hello, World!")
    return "Hello, World!"

if __name__ == "__main__":
    hello_world()
```
"""
        elif "test" in prompt_lower:
            return """
FILE: test_main.py
```python
from main import hello_world

def test_hello_world():
    \"\"\"Test hello world function.\"\"\"
    result = hello_world()
    assert result == "Hello, World!"
```
"""
    
    # Evaluation prompt
    if "did the task succeed" in prompt_lower:
        return "VERDICT: YES\nReason: Code executed successfully and produced expected output"
    
    # Refactoring prompt
    if "refactor" in prompt_lower:
        return """
```python
def hello_world():
    \"\"\"
    Print hello world message.
    
    Returns:
        str: The hello world message
    \"\"\"
    message = "Hello, World!"
    print(message)
    return message

if __name__ == "__main__":
    hello_world()
```
"""
    
    # Default response
    return "Task completed successfully"


def test_basic_workflow():
    """Test basic agent workflow."""
    
    print("🧪 Testing Autonomous Coding Agent")
    print("="*70)
    
    # Simple goal
    goal = "Create a hello world program with tests"
    
    # Minimal safety config for testing
    safety = SafetyConfig(
        max_iterations=10,
        max_consecutive_failures=2,
        execution_timeout=10
    )
    
    # Run agent
    try:
        result = autonomous_loop(
            goal=goal,
            llm_func=mock_llm,
            workspace_path="./test_workspace",
            safety_config=safety,
            verbose=True
        )
        
        # Check results
        print("\n" + "="*70)
        print("✅ TEST RESULTS")
        print("="*70)
        
        summary = result.get_summary()
        
        print(f"Exit Reason: {summary['exit_reason']}")
        print(f"Steps Completed: {summary['completed_steps']}/{summary['total_steps']}")
        print(f"Success Rate: {summary['success_rate']:.1%}")
        print(f"Iterations: {summary['total_iterations']}")
        print(f"Duration: {summary['duration_seconds']:.1f}s")
        
        # Verify
        if summary['completed_steps'] > 0:
            print("\n✅ Agent executed successfully!")
            return True
        else:
            print("\n❌ Agent did not complete any steps")
            return False
            
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_basic_workflow()
    exit(0 if success else 1)
