"""
LangChain Compatibility Examples

This script demonstrates how to use S_TIER_LLM_CORE's LangChain compatibility layer.
All examples work as drop-in replacements for LangChain code.

Examples:
1. Basic LLM usage
2. Chain creation
3. Sequential chains
4. Tool usage
5. Memory management
6. Agent creation
"""

from S_TIER_LLM_CORE.langchain_compat import (
    S_TierLLM,
    S_TierChain,
    S_TierTool,
    S_TierBufferMemory,
    S_TierAgent,
)


# ═══════════════════════════════════════════════════════════════════════════════
# Example 1: Basic LLM Usage
# ═══════════════════════════════════════════════════════════════════════════════

def example_basic_llm():
    """Basic LLM generation."""
    print("=" * 80)
    print("Example 1: Basic LLM Usage")
    print("=" * 80)
    
    # Create LLM (OpenAI)
    llm = S_TierLLM(
        provider="openai",
        model="gpt-4",
        temperature=0.7,
    )
    
    # Simple generation
    response = llm("What is the capital of France?")
    print(f"Response: {response}\n")
    
    # Batch generation
    responses = llm.generate(["What is AI?", "What is ML?"])
    print(f"Batch responses: {responses}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Example 2: Chain Creation
# ═══════════════════════════════════════════════════════════════════════════════

def example_chains():
    """Chain creation and execution."""
    print("=" * 80)
    print("Example 2: Chains")
    print("=" * 80)
    
    llm = S_TierLLM(provider="openai")
    
    # Create a simple chain
    chain = S_TierChain(
        llm=llm,
        prompt_template="Explain {concept} in simple terms",
        output_key="explanation",
    )
    
    # Run chain
    result = chain({"concept": "quantum computing"})
    print(f"Explanation: {result['explanation']}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Example 3: Sequential Chains
# ═══════════════════════════════════════════════════════════════════════════════

def example_sequential_chains():
    """Sequential chain execution."""
    print("=" * 80)
    print("Example 3: Sequential Chains")
    print("=" * 80)
    
    llm = S_TierLLM(provider="openai")
    
    # Create sequential chain
    chain = S_TierChain.from_sequence([
        {"prompt": "Summarize this text: {text}", "output_key": "summary"},
        {"prompt": "Extract key points from: {summary}", "output_key": "points"},
        {"prompt": "Create an action plan from: {points}", "output_key": "plan"},
    ])
    
    # Run chain
    result = chain({
        "text": "Long document about project management..."
    })
    print(f"Summary: {result['summary']}")
    print(f"Key Points: {result['points']}")
    print(f"Action Plan: {result['plan']}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Example 4: Tool Usage
# ═══════════════════════════════════════════════════════════════════════════════

def example_tools():
    """Tool creation and usage."""
    print("=" * 80)
    print("Example 4: Tools")
    print("=" * 80)
    
    # Create a simple calculator tool
    def calculator(input_str: str) -> str:
        """Simple calculator."""
        try:
            result = eval(input_str)
            return f"Result: {result}"
        except Exception as e:
            return f"Error: {e}"
    
    tool = S_TierTool.from_function(
        func=calculator,
        name="calculator",
        description="Performs mathematical calculations",
    )
    
    # Use tool
    result = tool._run("2 + 2")
    print(f"Calculator result: {result}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Example 5: Memory Management
# ═══════════════════════════════════════════════════════════════════════════════

def example_memory():
    """Memory management for conversations."""
    print("=" * 80)
    print("Example 5: Memory")
    print("=" * 80)
    
    # Create memory
    memory = S_TierBufferMemory()
    
    # Save conversation
    memory.save_context(
        {"input": "My name is Alice"},
        {"output": "Nice to meet you, Alice!"}
    )
    memory.save_context(
        {"input": "What's my name?"},
        {"output": "Your name is Alice."}
    )
    
    # Load memory
    history = memory.load_memory_variables({})
    print(f"Conversation history:\n{history['history']}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Example 6: Agent Creation
# ═══════════════════════════════════════════════════════════════════════════════

def example_agents():
    """Agent creation and execution."""
    print("=" * 80)
    print("Example 6: Agents")
    print("=" * 80)
    
    llm = S_TierLLM(provider="openai")
    
    # Create tools
    search_tool = S_TierTool.from_function(
        func=lambda q: f"Search results for: {q}",
        name="search",
        description="Search for information",
    )
    
    calculator_tool = S_TierTool.from_function(
        func=lambda q: str(eval(q)),
        name="calculator",
        description="Perform calculations",
    )
    
    # Create agent
    agent = S_TierAgent(
        llm=llm,
        tools=[search_tool, calculator_tool],
        agent_type="zero-shot-react-description",
        max_iterations=5,
        verbose=True,
    )
    
    # Run agent
    result = agent.run("What is 25 * 4?")
    print(f"Agent result: {result}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Example 7: Complete Workflow
# ═══════════════════════════════════════════════════════════════════════════════

def example_complete_workflow():
    """Complete workflow with all components."""
    print("=" * 80)
    print("Example 7: Complete Workflow")
    print("=" * 80)
    
    # 1. Setup LLM
    llm = S_TierLLM(
        provider="openai",
        model="gpt-4",
        temperature=0.7,
    )
    
    # 2. Create memory
    memory = S_TierBufferMemory()
    
    # 3. Create tools
    tools = [
        S_TierTool.from_function(
            func=lambda q: f"Weather: Sunny, 72°F",
            name="weather",
            description="Get weather information",
        ),
        S_TierTool.from_function(
            func=lambda q: f"News: Latest headlines...",
            name="news",
            description="Get news",
        ),
    ]
    
    # 4. Create agent
    agent = S_TierAgent(
        llm=llm,
        tools=tools,
        memory=memory,
        agent_type="conversational-react-description",
        verbose=False,
    )
    
    # 5. Run workflow
    print("User: What's the weather?")
    response1 = agent.run("What's the weather?")
    print(f"Agent: {response1}\n")
    
    print("User: What about the news?")
    response2 = agent.run("What about the news?")
    print(f"Agent: {response2}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Run all examples."""
    print("\n" + "=" * 80)
    print("S_TIER_LLM_CORE LangChain Compatibility Examples")
    print("=" * 80 + "\n")
    
    try:
        # Run examples (commented out to avoid API calls)
        # Uncomment and set API keys to run
        
        # example_basic_llm()
        # example_chains()
        # example_sequential_chains()
        # example_tools()
        # example_memory()
        # example_agents()
        # example_complete_workflow()
        
        print("\nTo run examples:")
        print("1. Set S_TIER_PROVIDERS_OPENAI_API_KEY environment variable")
        print("2. Uncomment the example calls in main()")
        print("3. Run: python demo_langchain_compat.py")
        
    except ImportError as e:
        print(f"Error: {e}")
        print("\nPlease install LangChain:")
        print("pip install langchain")


if __name__ == "__main__":
    main()
