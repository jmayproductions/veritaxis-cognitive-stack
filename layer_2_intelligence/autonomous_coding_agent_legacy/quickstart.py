"""
QUICKSTART: Wire the autonomous agent to an LLM

Simplest possible setup - just add your API key and run!
"""

import os


def quickstart_openai():
    """Fastest way to get started with OpenAI."""
    
    # Step 1: Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found!")
        print("\n📝 Set your API key:")
        print("   Windows PowerShell:")
        print('     $env:OPENAI_API_KEY = "sk-your-key-here"')
        print("\n   Linux/Mac:")
        print('     export OPENAI_API_KEY="sk-your-key-here"')
        return
    
    print("✅ API key found!")
    
    # Step 2: Check dependencies
    try:
        from openai import OpenAI
    except ImportError:
        print("❌ OpenAI package not installed!")
        print("\n📦 Install it with:")
        print("   pip install openai")
        return
    
    print("✅ OpenAI package installed!")
    
    # Step 3: Import agent
    try:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent))
        
        from autonomous_coding_agent import AutonomousAgent
        from advanced_knowledge_base import integrate_advanced_knowledge
    except ImportError as e:
        print(f"❌ Agent import failed: {e}")
        return
    
    print("✅ Agent modules loaded!")
    
    # Step 4: Create LLM function
    client = OpenAI(api_key=api_key)
    
    def llm_func(prompt: str) -> str:
        """Simple OpenAI wrapper."""
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert Python engineer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        return response.choices[0].message.content
    
    print("✅ LLM connection established!")
    
    # Step 5: Create agent
    agent = AutonomousAgent(
        llm_func=llm_func,
        workspace_path="./agent_workspace",
        verbose=True
    )
    
    print("✅ Agent created!")
    
    # Step 6: Add knowledge base
    super_agent = integrate_advanced_knowledge(agent)
    
    print("✅ Knowledge base integrated (100+ books)!\n")
    
    # Step 7: Ready to use!
    print("="*70)
    print("🎉 AGENT READY!")
    print("="*70)
    print("""
Your agent now has:
  • OpenAI GPT-4 backend
  • 100+ technical books (Python, JS, Java, C++)
  • Autonomous coding loop
  • Safety rails and sandboxing
  • Learning and memory
  
Try it:
  result = super_agent.run("Create a JSON parser with validation")
  
Workspace: ./agent_workspace
""")
    
    return super_agent


def quickstart_claude():
    """Fastest way to get started with Claude."""
    
    # Step 1: Check for API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ ANTHROPIC_API_KEY not found!")
        print("\n📝 Set your API key:")
        print("   Windows PowerShell:")
        print('     $env:ANTHROPIC_API_KEY = "sk-ant-your-key-here"')
        print("\n   Linux/Mac:")
        print('     export ANTHROPIC_API_KEY="sk-ant-your-key-here"')
        return
    
    print("✅ API key found!")
    
    # Step 2: Check dependencies
    try:
        import anthropic
    except ImportError:
        print("❌ Anthropic package not installed!")
        print("\n📦 Install it with:")
        print("   pip install anthropic")
        return
    
    print("✅ Anthropic package installed!")
    
    # Step 3: Import agent
    try:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent))
        
        from autonomous_coding_agent import AutonomousAgent
        from advanced_knowledge_base import integrate_advanced_knowledge
    except ImportError as e:
        print(f"❌ Agent import failed: {e}")
        return
    
    print("✅ Agent modules loaded!")
    
    # Step 4: Create LLM function
    client = anthropic.Anthropic(api_key=api_key)
    
    def llm_func(prompt: str) -> str:
        """Simple Claude wrapper."""
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return message.content[0].text
    
    print("✅ LLM connection established!")
    
    # Step 5: Create agent
    agent = AutonomousAgent(
        llm_func=llm_func,
        workspace_path="./agent_workspace",
        verbose=True
    )
    
    print("✅ Agent created!")
    
    # Step 6: Add knowledge base
    super_agent = integrate_advanced_knowledge(agent)
    
    print("✅ Knowledge base integrated (100+ books)!\n")
    
    # Ready to use
    print("="*70)
    print("🎉 AGENT READY!")
    print("="*70)
    print("""
Your agent now has:
  • Anthropic Claude 3.5 Sonnet backend
  • 100+ technical books (Python, JS, Java, C++)
  • Autonomous coding loop
  • Safety rails and sandboxing
  • Learning and memory
  
Try it:
  result = super_agent.run("Build a REST API")
  
Workspace: ./agent_workspace
""")
    
    return super_agent


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════╗
║             🚀 AUTONOMOUS AGENT - QUICKSTART                     ║
╚══════════════════════════════════════════════════════════════════╝

Choose your LLM backend:

1. OpenAI GPT-4 (Recommended)
   - Set: OPENAI_API_KEY
   - Run: quickstart_openai()

2. Anthropic Claude 3.5 Sonnet
   - Set: ANTHROPIC_API_KEY
   - Run: quickstart_claude()

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
    
    # Try OpenAI first, fall back to Claude
    agent = quickstart_openai()
    
    if agent is None:
        print("\nTrying Claude instead...\n")
        agent = quickstart_claude()
    
    if agent:
        print("\n" + "="*70)
        print("Agent is ready! Run tasks with:")
        print("  agent.run('your task here')")
        print("="*70)
