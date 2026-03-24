"""
Example: Using the Autonomous Coding Agent with Python Manual Knowledge Base

This demonstrates how the 162-page Python Coding Manual supercharges
the agent with expert guidance and best practices.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from knowledge_base import (
    PythonManualKnowledge,
    integrate_knowledge_with_agent
)


def llm_function(prompt: str) -> str:
    """
    LLM interface - replace with your actual LLM.
    """
    try:
        import openai
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=4096
        )
        return response.choices[0].message.content
    except:
        # Fallback mock
        return "Code implementation here..."


def example_with_knowledge_base():
    """
    Example: Agent enhanced with Python Coding Manual.
    
    The manual provides 162 pages of expert guidance on:
    - Python basics and setup
    - Functions and best practices
    - Data structures (lists, dicts, tuples)
    - File I/O and error handling
    - Advanced topics (graphics, gaming, etc.)
    """
    
    print("🧠 Initializing Agent with Python Coding Manual Knowledge Base")
    print("=" * 70)
    
    # Create agent
    agent = AutonomousAgent(
        llm_func=llm_function,
        workspace_path="./enhanced_workspace",
        verbose=True
    )
    
    # Integrate knowledge base
    print("\n📚 Loading Python Coding Manual (162 pages, 87MB)...")
    agent = integrate_knowledge_with_agent(agent)
    
    # Show knowledge base stats
    stats = agent.knowledge_base.get_manual_stats()
    print(f"✅ Knowledge Base Loaded:")
    print(f"   - Pages: {stats['total_pages']}")
    print(f"   - Topics: {stats['available_topics']}")
    print(f"   - Size: {stats['file_size_mb']:.1f} MB")
    
    print("\n📑 Available Expert Topics:")
    for topic in agent.knowledge_base.get_available_topics()[:15]:
        print(f"   - {topic}")
    print(f"   ... and {stats['available_topics'] - 15} more topics")
    
    # Now the agent has access to expert Python guidance!
    print("\n🚀 Running autonomous development with expert guidance...")
    
    goal = """
    Create a data processing script that:
    1. Reads CSV files
    2. Validates data quality
    3. Handles errors gracefully
    4. Generates a summary report
    5. Uses Python best practices from the manual
    """
    
    # The agent will automatically consult the manual for:
    # - File I/O best practices
    # - Exception handling patterns
    # - Data structure usage
    # - Professional coding standards
    
    state = agent.run(goal)
    
    return state


def example_query_knowledge():
    """
    Example: Directly query the Python Coding Manual.
    """
    print("\n" + "=" * 70)
    print("📖 Querying Python Coding Manual Directly")
    print("=" * 70)
    
    kb = PythonManualKnowledge()
    
    # Get guidance on specific topics
    print("\n1️⃣ Getting guidance on FUNCTIONS:")
    guidance = kb.get_guidance('functions')
    if guidance:
        print(f"   Found {len(guidance)} characters of expert content")
        print(f"   Preview: {guidance[:300]}...\n")
    
    print("\n2️⃣ Getting guidance on EXCEPTION HANDLING:")
    guidance = kb.get_guidance('exceptions')
    if guidance:
        print(f"   Found {len(guidance)} characters of expert content")
        print(f"   Preview: {guidance[:300]}...\n")
    
    print("\n3️⃣ Getting guidance on FILE I/O:")
    guidance = kb.get_guidance('file_io')
    if guidance:
        print(f"   Found {len(guidance)} characters of expert content")
        print(f"   Preview: {guidance[:300]}...\n")
    
    # Search for specific content
    print("\n4️⃣ Searching manual for 'list comprehension':")
    results = kb.search_manual("list comprehension", max_results=3)
    for page, snippet in results:
        print(f"   📄 Page {page}:")
        print(f"      {snippet[:200]}...\n")
    
    # Get best practices
    print("\n5️⃣ Getting best practices for ERROR HANDLING:")
    practices = kb.get_best_practices('error_handling')
    if practices:
        print(f"   Found {len(practices)} characters of best practices")
        print(f"   Preview: {practices[:300]}...\n")


def example_enhanced_prompts():
    """
    Example: How the knowledge base enhances prompts automatically.
    """
    print("\n" + "=" * 70)
    print("🔍 Demonstrating Prompt Enhancement")
    print("=" * 70)
    
    kb = PythonManualKnowledge()
    
    # Original prompt
    original_prompt = """
You are writing code for this task:

Task: Create a function that reads a JSON file and handles errors

Write clean, professional Python code.
"""
    
    # Enhanced with knowledge
    enhanced = kb.enhance_prompt(
        task="Create a function that reads a JSON file and handles errors",
        llm_prompt=original_prompt
    )
    
    print("\n📝 ORIGINAL PROMPT:")
    print(original_prompt)
    
    print("\n✨ ENHANCED PROMPT (with manual guidance):")
    print(enhanced[:1000])
    print("\n... (truncated for display)")
    
    print("\n💡 The agent now has access to:")
    print("   ✅ File I/O best practices from the manual")
    print("   ✅ Exception handling patterns")
    print("   ✅ Professional coding standards")
    print("   ✅ 162 pages of Python expertise")


def example_knowledge_topics():
    """
    Example: Explore all available knowledge topics.
    """
    print("\n" + "=" * 70)
    print("📚 Complete Knowledge Base Topic Map")
    print("=" * 70)
    
    kb = PythonManualKnowledge()
    
    # Group topics by category
    categories = {
        "Setup & Basics": [
            "hello_world", "setup_windows", "setup_linux",
            "first_code", "save_execute"
        ],
        "Core Concepts": [
            "numbers_expressions", "comments", "variables",
            "user_input", "functions", "conditions_loops",
            "modules", "errors"
        ],
        "Data Structures": [
            "lists", "tuples", "dictionaries", "strings"
        ],
        "Advanced Topics": [
            "datetime", "file_io", "exceptions", "graphics", "gaming"
        ],
        "Professional Skills": [
            "being_programmer", "history_coding", "python_capabilities",
            "python_numbers", "why_python", "python_pi",
            "virtual_machines", "coding_platform"
        ]
    }
    
    for category, topics in categories.items():
        print(f"\n📖 {category}:")
        for topic in topics:
            if topic in kb.toc:
                start, end = kb.toc[topic]
                print(f"   - {topic:25} (pages {start}-{end})")


def comparison_with_without_knowledge():
    """
    Comparison: Agent with vs without knowledge base.
    """
    print("\n" + "=" * 70)
    print("⚖️  COMPARISON: With vs Without Knowledge Base")
    print("=" * 70)
    
    print("\n❌ WITHOUT Knowledge Base:")
    print("   - Agent relies purely on LLM's training")
    print("   - May miss Python-specific best practices")
    print("   - No access to manual's expert patterns")
    print("   - Generic code generation")
    
    print("\n✅ WITH Knowledge Base (162 pages):")
    print("   - Agent consults Python Coding Manual")
    print("   - Uses proven patterns and best practices")
    print("   - Follows manual's expert guidance")
    print("   - Professional-grade code generation")
    print("   - 30+ topics covering all Python aspects")
    
    print("\n📊 Knowledge Base Content:")
    print("   - Getting Started (10 topics)")
    print("   - Core Concepts (8 topics)")
    print("   - Data Structures (4 topics)")
    print("   - Advanced Topics (5 topics)")
    print("   - Professional Skills (8 topics)")
    print("   - TOTAL: 35+ expert-curated topics")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║   🧠 AUTONOMOUS AGENT + 📚 PYTHON CODING MANUAL (162 PAGES)         ║
╚══════════════════════════════════════════════════════════════════════╝
""")
    
    # Run examples
    example_knowledge_topics()
    example_query_knowledge()
    example_enhanced_prompts()
    comparison_with_without_knowledge()
    
    print("\n" + "=" * 70)
    print("🎯 Ready to run full example?")
    print("=" * 70)
    print("\nUncomment the following to run the agent with knowledge base:")
    print("# example_with_knowledge_base()")
    
    # Uncomment to actually run:
    # example_with_knowledge_base()
