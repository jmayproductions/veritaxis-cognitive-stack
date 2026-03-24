"""
Integration Examples - Wiring the Autonomous Agent to LLM Backends

Shows how to connect the agent to various LLM providers:
- OpenAI GPT-4
- Anthropic Claude
- Azure OpenAI
- Local LLMs (Ollama)
- GitHub Copilot API (if available)
"""

import os
from pathlib import Path
from typing import Optional


# ============================================================================
# 1. OPENAI GPT-4 INTEGRATION (Most Common)
# ============================================================================

def create_agent_with_openai(
    api_key: Optional[str] = None,
    model: str = "gpt-4",
    workspace_path: str = "./workspace"
):
    """
    Wire agent to OpenAI GPT-4/GPT-3.5.
    
    Installation: pip install openai
    
    Usage:
        agent = create_agent_with_openai()
        agent.run("Build a REST API")
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("Install OpenAI: pip install openai")
    
    from autonomous_coding_agent import AutonomousAgent
    from advanced_knowledge_base import integrate_advanced_knowledge
    
    # Initialize OpenAI client
    client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
    
    # Create LLM function
    def llm_func(prompt: str) -> str:
        """Call OpenAI API."""
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are an expert Python engineer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        return response.choices[0].message.content
    
    # Create and enhance agent
    agent = AutonomousAgent(
        llm_func=llm_func,
        workspace_path=workspace_path,
        verbose=True
    )
    
    # Add 100+ book knowledge base
    enhanced_agent = integrate_advanced_knowledge(agent)
    
    return enhanced_agent


# ============================================================================
# 2. ANTHROPIC CLAUDE INTEGRATION
# ============================================================================

def create_agent_with_claude(
    api_key: Optional[str] = None,
    model: str = "claude-3-5-sonnet-20241022",
    workspace_path: str = "./workspace"
):
    """
    Wire agent to Anthropic Claude.
    
    Installation: pip install anthropic
    
    Usage:
        agent = create_agent_with_claude()
        agent.run("Build a file parser")
    """
    try:
        import anthropic
    except ImportError:
        raise ImportError("Install Anthropic: pip install anthropic")
    
    from autonomous_coding_agent import AutonomousAgent
    from advanced_knowledge_base import integrate_advanced_knowledge
    
    # Initialize Anthropic client
    client = anthropic.Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
    
    # Create LLM function
    def llm_func(prompt: str) -> str:
        """Call Claude API."""
        message = client.messages.create(
            model=model,
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return message.content[0].text
    
    # Create and enhance agent
    agent = AutonomousAgent(
        llm_func=llm_func,
        workspace_path=workspace_path,
        verbose=True
    )
    
    enhanced_agent = integrate_advanced_knowledge(agent)
    return enhanced_agent


# ============================================================================
# 3. AZURE OPENAI INTEGRATION
# ============================================================================

def create_agent_with_azure_openai(
    endpoint: Optional[str] = None,
    api_key: Optional[str] = None,
    deployment_name: str = "gpt-4",
    workspace_path: str = "./workspace"
):
    """
    Wire agent to Azure OpenAI.
    
    Installation: pip install openai
    
    Usage:
        agent = create_agent_with_azure_openai(
            endpoint="https://your-resource.openai.azure.com",
            deployment_name="your-deployment"
        )
        agent.run("Implement authentication")
    """
    try:
        from openai import AzureOpenAI
    except ImportError:
        raise ImportError("Install OpenAI: pip install openai")
    
    from autonomous_coding_agent import AutonomousAgent
    from advanced_knowledge_base import integrate_advanced_knowledge
    
    # Initialize Azure client
    client = AzureOpenAI(
        azure_endpoint=endpoint or os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=api_key or os.getenv("AZURE_OPENAI_API_KEY"),
        api_version="2024-02-15-preview"
    )
    
    # Create LLM function
    def llm_func(prompt: str) -> str:
        """Call Azure OpenAI API."""
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": "You are an expert Python engineer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        return response.choices[0].message.content
    
    # Create and enhance agent
    agent = AutonomousAgent(
        llm_func=llm_func,
        workspace_path=workspace_path,
        verbose=True
    )
    
    enhanced_agent = integrate_advanced_knowledge(agent)
    return enhanced_agent


# ============================================================================
# 4. LOCAL LLM INTEGRATION (Ollama)
# ============================================================================

def create_agent_with_ollama(
    model: str = "llama3.1",
    host: str = "http://localhost:11434",
    workspace_path: str = "./workspace"
):
    """
    Wire agent to local Ollama LLM.
    
    Installation: 
        1. Install Ollama from https://ollama.ai
        2. Run: ollama pull llama3.1
        3. pip install requests
    
    Usage:
        agent = create_agent_with_ollama(model="llama3.1")
        agent.run("Create a data validator")
    """
    import requests
    
    from autonomous_coding_agent import AutonomousAgent
    from advanced_knowledge_base import integrate_advanced_knowledge
    
    # Create LLM function
    def llm_func(prompt: str) -> str:
        """Call Ollama local API."""
        response = requests.post(
            f"{host}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            }
        )
        return response.json()["response"]
    
    # Create and enhance agent
    agent = AutonomousAgent(
        llm_func=llm_func,
        workspace_path=workspace_path,
        verbose=True
    )
    
    enhanced_agent = integrate_advanced_knowledge(agent)
    return enhanced_agent


# ============================================================================
# 5. SIMPLE MOCK FOR TESTING
# ============================================================================

def create_mock_agent(workspace_path: str = "./workspace"):
    """
    Create agent with mock LLM for testing.
    
    Useful for testing the agent framework without API costs.
    """
    from autonomous_coding_agent import AutonomousAgent
    
    def mock_llm(prompt: str) -> str:
        """Mock LLM that returns simple code."""
        if "plan" in prompt.lower():
            return "1. Create main.py\n2. Implement function\n3. Add tests"
        elif "write" in prompt.lower():
            return """
FILE: main.py
```python
def hello_world():
    \"\"\"Simple test function.\"\"\"
    return "Hello, World!"

if __name__ == "__main__":
    print(hello_world())
```
"""
        else:
            return "Task completed successfully."
    
    agent = AutonomousAgent(
        llm_func=mock_llm,
        workspace_path=workspace_path,
        verbose=True
    )
    
    return agent


# ============================================================================
# 6. GITHUB COPILOT INTEGRATION (If API Available)
# ============================================================================

def create_agent_with_copilot_api(
    workspace_path: str = "./workspace"
):
    """
    Wire agent to GitHub Copilot API (if available).
    
    NOTE: This is conceptual - GitHub Copilot doesn't have a public
    programmatic API yet. You would need to use VS Code extension API.
    
    For now, use OpenAI or Claude instead.
    """
    raise NotImplementedError(
        "GitHub Copilot doesn't have a public programmatic API yet.\n"
        "Use OpenAI GPT-4 or Anthropic Claude instead:\n"
        "  agent = create_agent_with_openai()\n"
        "  agent = create_agent_with_claude()"
    )


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

def example_openai_usage():
    """Example: Using agent with OpenAI."""
    print("🤖 Creating agent with OpenAI GPT-4...\n")
    
    # Create agent (requires OPENAI_API_KEY environment variable)
    agent = create_agent_with_openai(
        model="gpt-4",
        workspace_path="./test_workspace"
    )
    
    print("Agent created with:")
    print("  • OpenAI GPT-4 backend")
    print("  • 100+ technical book knowledge base")
    print("  • Advanced knowledge routing")
    print("  • Safety rails enabled\n")
    
    # Run a task
    print("Running task: 'Create a JSON file parser'...\n")
    result = agent.run("Create a JSON file parser with error handling")
    
    print(f"\n✅ Task completed!")
    print(f"   Exit reason: {result.exit_reason}")
    print(f"   Iterations: {result.iteration_count}")
    print(f"   Steps completed: {len(result.history)}")


def example_claude_usage():
    """Example: Using agent with Claude."""
    print("🤖 Creating agent with Claude...\n")
    
    # Create agent (requires ANTHROPIC_API_KEY environment variable)
    agent = create_agent_with_claude(
        model="claude-3-5-sonnet-20241022",
        workspace_path="./test_workspace"
    )
    
    print("Agent created with:")
    print("  • Anthropic Claude 3.5 Sonnet backend")
    print("  • 100+ technical book knowledge base")
    print("  • Advanced knowledge routing")
    print("  • Safety rails enabled\n")
    
    # Run a task
    print("Running task: 'Build a REST API'...\n")
    result = agent.run("Build a REST API with authentication")
    
    print(f"\n✅ Task completed!")
    print(f"   Exit reason: {result.exit_reason}")


def example_local_llm_usage():
    """Example: Using agent with local Ollama."""
    print("🤖 Creating agent with local Ollama LLM...\n")
    
    agent = create_agent_with_ollama(
        model="llama3.1",
        workspace_path="./test_workspace"
    )
    
    print("Agent created with:")
    print("  • Local Ollama (llama3.1) backend")
    print("  • 100+ technical book knowledge base")
    print("  • No API costs!")
    print("  • Runs completely offline\n")
    
    # Run a task
    result = agent.run("Create a simple calculator")
    
    print(f"\n✅ Task completed!")


# ============================================================================
# QUICK START GUIDE
# ============================================================================

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════╗
║   🔌 AUTONOMOUS AGENT - LLM INTEGRATION GUIDE                    ║
╚══════════════════════════════════════════════════════════════════╝

📋 AVAILABLE INTEGRATIONS:

1. OpenAI GPT-4 (Recommended)
   • Best code quality
   • Fast and reliable
   • pip install openai
   • Requires: OPENAI_API_KEY

2. Anthropic Claude 3.5 Sonnet
   • Excellent for complex tasks
   • Very good at following instructions
   • pip install anthropic
   • Requires: ANTHROPIC_API_KEY

3. Azure OpenAI
   • Enterprise option
   • Same as OpenAI but on Azure
   • Requires: Azure endpoint + key

4. Local Ollama (FREE)
   • Runs on your machine
   • No API costs
   • Slower than cloud options
   • Download from https://ollama.ai

5. Mock LLM (Testing)
   • For testing framework only
   • No real coding capability

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 QUICK START:

Step 1: Install dependencies
  pip install openai    # or anthropic, or both

Step 2: Set API key
  # Windows PowerShell:
  $env:OPENAI_API_KEY = "sk-..."
  
  # Linux/Mac:
  export OPENAI_API_KEY="sk-..."

Step 3: Create and run agent
  from integration_examples import create_agent_with_openai
  
  agent = create_agent_with_openai()
  agent.run("Build a REST API with authentication")

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 WHAT YOU GET:

✅ Fully autonomous coding loop
✅ 100+ technical books knowledge base
✅ Intelligent book selection based on task
✅ Multi-language support (Python, JS, Java, C++)
✅ Safety rails and sandboxing
✅ Learning and memory system
✅ Automatic debugging and refactoring
✅ Production-quality code generation

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📝 EXAMPLE CODE:

# Option 1: OpenAI
from integration_examples import create_agent_with_openai
agent = create_agent_with_openai()
agent.run("Create a JSON parser with validation")

# Option 2: Claude
from integration_examples import create_agent_with_claude
agent = create_agent_with_claude()
agent.run("Build a web scraper")

# Option 3: Local (FREE)
from integration_examples import create_agent_with_ollama
agent = create_agent_with_ollama(model="llama3.1")
agent.run("Create a calculator")

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 See example_openai_usage() for full working example
    """)
    
    # Uncomment to run examples (requires API keys):
    # example_openai_usage()
    # example_claude_usage()
    # example_local_llm_usage()
