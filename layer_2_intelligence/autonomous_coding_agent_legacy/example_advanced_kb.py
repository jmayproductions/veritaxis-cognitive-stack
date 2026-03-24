"""
Example: Advanced Knowledge Base with 100+ Technical Books

This demonstrates how to leverage the entire knowledge directory
containing Python, JavaScript, Java, C++, and architecture books.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from advanced_knowledge_base import (
    AdvancedKnowledgeBase,
    integrate_advanced_knowledge
)


def demo_catalog_overview():
    """Show overview of the 100+ book knowledge base."""
    print("\n" + "="*70)
    print("📚 ADVANCED KNOWLEDGE BASE - 100+ TECHNICAL BOOKS")
    print("="*70 + "\n")
    
    kb = AdvancedKnowledgeBase()
    summary = kb.get_catalog_summary()
    
    print(f"Total Resources: {summary['total_books']} technical books\n")
    
    print("By Programming Language:")
    for lang, count in sorted(summary['by_language'].items(), key=lambda x: x[1], reverse=True):
        bar = "█" * (count // 2)
        print(f"   {lang.upper():12} │ {bar} {count}")
    
    print(f"\nBy Category:")
    for cat, count in sorted(summary['by_category'].items(), key=lambda x: x[1], reverse=True):
        print(f"   • {cat}: {count}")
    
    print(f"\n🏆 Top Priority Resources:")
    for i, title in enumerate(summary['top_resources'][:5], 1):
        print(f"   {i}. {title}")


def demo_task_based_book_selection():
    """Demonstrate intelligent book selection based on task."""
    print("\n" + "="*70)
    print("🎯 INTELLIGENT BOOK SELECTION FOR CODING TASKS")
    print("="*70 + "\n")
    
    kb = AdvancedKnowledgeBase()
    
    tasks = [
        ("Build a REST API with authentication and error handling", "python"),
        ("Implement clean architecture with dependency injection", "python"),
        ("Create a real-time web application with WebSockets", "javascript"),
        ("Optimize algorithm performance for large datasets", "python"),
        ("Design secure API with input validation", "python"),
        ("Parse and validate CSV files with error recovery", "python"),
    ]
    
    for task, lang in tasks:
        print(f"\n📝 Task: {task}")
        print(f"   Language: {lang.upper()}\n")
        
        books = kb.find_relevant_books(task, lang, max_books=3)
        
        if books:
            print(f"   📚 Agent will consult {len(books)} expert sources:")
            for i, book in enumerate(books, 1):
                print(f"\n   {i}. {book.title}")
                print(f"      Category: {book.category}")
                print(f"      Topics: {', '.join(book.topics)}")
                print(f"      Priority: {'⭐' * min(book.priority, 5)}")
        else:
            print("   ⚠️  No specific books found (will use general guidance)")
        
        print("\n   " + "-"*60)


def demo_guidance_generation():
    """Show how guidance is generated from multiple books."""
    print("\n" + "="*70)
    print("💡 MULTI-SOURCE EXPERT GUIDANCE GENERATION")
    print("="*70 + "\n")
    
    kb = AdvancedKnowledgeBase()
    
    task = "Create a JSON file parser with comprehensive error handling"
    
    print(f"Task: {task}\n")
    
    guidance = kb.get_guidance(task, "python", max_books=5)
    
    print(guidance)


def demo_prompt_enhancement():
    """Show before/after prompt enhancement."""
    print("\n" + "="*70)
    print("✨ PROMPT ENHANCEMENT WITH EXPERT KNOWLEDGE")
    print("="*70 + "\n")
    
    kb = AdvancedKnowledgeBase()
    
    task = "Build a data validation pipeline with logging"
    
    original_prompt = f"""You are a Python engineer.

Task: {task}

Write clean, professional code."""
    
    enhanced_prompt = kb.enhance_prompt(task, original_prompt, "python")
    
    print("📝 ORIGINAL PROMPT (Basic):")
    print("-" * 60)
    print(original_prompt)
    
    print("\n\n✨ ENHANCED PROMPT (With 100+ Book Knowledge Base):")
    print("-" * 60)
    print(enhanced_prompt)
    
    print("\n\n💡 The enhanced prompt now includes:")
    print("   ✅ References to 3-5 most relevant technical books")
    print("   ✅ Specific topics and categories matched to task")
    print("   ✅ Best practices from expert sources")
    print("   ✅ Access to 100+ books covering all programming domains")


def demo_language_specific_selection():
    """Show how different languages get different book recommendations."""
    print("\n" + "="*70)
    print("🔤 LANGUAGE-SPECIFIC BOOK SELECTION")
    print("="*70 + "\n")
    
    kb = AdvancedKnowledgeBase()
    
    same_task = "Implement authentication with JWT tokens"
    
    languages = ["python", "javascript", "java"]
    
    for lang in languages:
        print(f"\n{lang.upper()} Implementation:")
        books = kb.find_relevant_books(same_task, lang, max_books=3)
        
        if books:
            for book in books:
                print(f"   • {book.title} [{book.language}]")
        else:
            print(f"   • General programming books (no {lang}-specific found)")


def demo_agent_integration():
    """Show how to integrate with the autonomous agent."""
    print("\n" + "="*70)
    print("🤖 INTEGRATION WITH AUTONOMOUS CODING AGENT")
    print("="*70 + "\n")
    
    print("""
The advanced knowledge base integrates seamlessly:

```python
from autonomous_coding_agent import AutonomousAgent
from advanced_knowledge_base import integrate_advanced_knowledge

# Create agent
agent = AutonomousAgent(
    llm_func=your_llm_function,
    workspace_path="./workspace"
)

# Supercharge with 100+ technical books
enhanced_agent = integrate_advanced_knowledge(agent)

# Now the agent automatically consults relevant books
enhanced_agent.run("Build a production-ready REST API")
```

📊 What Happens During Code Generation:

1. Agent receives task: "Build a production-ready REST API"

2. Advanced KB analyzes task and selects relevant books:
   • Clean Architectures in Python
   • Writing Clean Code Step by Step
   • Python Coding Manual
   • FastAPI Cookbook
   • Coding Clean, Reliable, and Safe REST APIs

3. KB generates comprehensive guidance from selected sources

4. Agent's LLM prompt is enhanced with multi-book expertise

5. Generated code incorporates best practices from 5 expert sources

6. Result: Production-quality code with professional patterns

🎯 Benefits:

✅ Automatic book selection based on task type
✅ Multi-language support (Python, JS, Java, C++)
✅ Domain expertise (clean code, architecture, security, algorithms)
✅ 100+ expert sources vs. single manual
✅ No manual book selection needed - AI picks the best sources
✅ Transparent integration - no code changes needed
    """)


def demo_knowledge_categories():
    """Show the breadth of available knowledge."""
    print("\n" + "="*70)
    print("📖 KNOWLEDGE CATEGORIES AVAILABLE")
    print("="*70 + "\n")
    
    categories = {
        "🐍 Python Core": [
            "Python Coding Manual",
            "Fluent Python",
            "Python All-in-One",
            "Python Bible"
        ],
        "🏗️ Architecture & Clean Code": [
            "Clean Architectures in Python",
            "Writing Clean Code Step by Step",
            "Mastering Secure Coding",
            "Clean Android Architecture"
        ],
        "📊 Data Science & ML": [
            "Python Data Analytics",
            "PyTorch for Data Scientists",
            "Mastering Text Analytics",
            "Python Data Science Handbook"
        ],
        "🔧 Automation & Scripting": [
            "Python Automation Bible",
            "Python Scripting in Blender",
            "Scripting: Automation with Bash, PowerShell, and Python"
        ],
        "🌐 Web Development": [
            "FastAPI Cookbook",
            "The Road to React",
            "Full-Stack JavaScript Strategies",
            "ASP.NET Core 5 and Angular"
        ],
        "⚡ Algorithms & Performance": [
            "Comprehensive Data Structures and Algorithms in Java",
            "Python Numpy 101 Exercises",
            "Low Level Programming C Assembly"
        ],
        "☕ Java & JVM": [
            "Mastering the Java Virtual Machine",
            "Java Coding Problems",
            "Practical Java Programming"
        ],
        "⚙️ C++ & Systems": [
            "Modern C++23 QuickStart Pro",
            "Code Your Own Synth Plug-Ins With C++ and JUCE",
            "C++ Compiler Construction"
        ],
        "🤖 AI & ChatGPT": [
            "Coding with ChatGPT and Other LLMs",
            "Python GPT Cookbook",
            "Mastering Python for Artificial Intelligence"
        ]
    }
    
    for category, books in categories.items():
        print(f"\n{category}")
        for book in books:
            print(f"   • {book}")


if __name__ == "__main__":
    print("\n" + "╔" + "="*68 + "╗")
    print("║   🧠 ADVANCED KNOWLEDGE BASE - 100+ TECHNICAL BOOKS           ║")
    print("╚" + "="*68 + "╝")
    
    demo_catalog_overview()
    demo_task_based_book_selection()
    demo_guidance_generation()
    demo_prompt_enhancement()
    demo_language_specific_selection()
    demo_agent_integration()
    demo_knowledge_categories()
    
    print("\n" + "="*70)
    print("🎉 Knowledge Base Ready!")
    print("="*70)
    print("""
Your autonomous coding agent now has access to:

📚 100+ technical books
🐍 22 Python-specific resources  
🌐 13 JavaScript books
☕ 5 Java references
⚙️  4 C++ guides
🏗️ 8 clean code & architecture books
🔒 Security and reliability resources
🤖 AI/ML and ChatGPT integration guides

Use: integrate_advanced_knowledge(agent) to activate!
""")
