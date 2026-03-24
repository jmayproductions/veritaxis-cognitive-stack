"""
Knowledge Base Integration - Augments agent with Python coding manual.

This module allows the agent to query the Python Coding Manual for
best practices, patterns, and expert guidance.
"""

import os
from pathlib import Path
from typing import List, Optional


class PythonManualKnowledge:
    """
    Integration with Python Coding Manual - Issue 7 2025.
    
    Provides the agent with access to 162 pages of Python expertise,
    best practices, and advanced techniques.
    """
    
    def __init__(self, pdf_path: str = None):
        """
        Initialize knowledge base.
        
        Args:
            pdf_path: Path to the Python Coding Manual PDF
        """
        if pdf_path is None:
            # Default to PDF in same directory
            base_dir = Path(__file__).parent
            pdf_path = base_dir / "Python Coding Manual - Issue 7 2025.pdf"
        
        self.pdf_path = Path(pdf_path)
        self.pdf_file = None  # Keep file handle open
        self.pdf_reader = None
        self.pages_cache = {}
        self.toc = self._build_table_of_contents()
    
    def __del__(self):
        """Close PDF file on cleanup."""
        if self.pdf_file is not None:
            try:
                self.pdf_file.close()
            except:
                pass
    
    def _load_pdf(self):
        """Lazy-load PDF reader."""
        if self.pdf_reader is not None:
            return
        
        try:
            import PyPDF2
            self.pdf_file = open(self.pdf_path, 'rb')
            self.pdf_reader = PyPDF2.PdfReader(self.pdf_file)
        except ImportError:
            raise ImportError(
                "PyPDF2 required for knowledge base. "
                "Install with: pip install PyPDF2"
            )
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Python Coding Manual not found at: {self.pdf_path}"
            )
    
    def _build_table_of_contents(self) -> dict:
        """
        Build table of contents mapping topics to page ranges.
        
        Based on the manual's structure.
        """
        return {
            # Getting Started
            "hello_world": (25, 26),
            "setup_windows": (30, 32),
            "setup_linux": (32, 34),
            "first_code": (36, 38),
            "save_execute": (38, 40),
            
            # Basics
            "numbers_expressions": (42, 44),
            "comments": (44, 46),
            "variables": (46, 48),
            "user_input": (48, 50),
            "functions": (50, 52),
            "conditions_loops": (52, 54),
            "modules": (54, 56),
            "errors": (56, 58),
            
            # Data Structures
            "lists": (64, 66),
            "tuples": (66, 68),
            "dictionaries": (68, 70),
            "strings": (70, 74),
            
            # Advanced
            "datetime": (74, 76),
            "file_io": (76, 80),
            "exceptions": (80, 82),
            "graphics": (82, 84),
            "gaming": (86, 88),
            
            # Professional Topics
            "being_programmer": (8, 10),
            "history_coding": (10, 12),
            "python_capabilities": (12, 14),
            "python_numbers": (14, 16),
            "why_python": (16, 18),
            "python_pi": (18, 20),
            "virtual_machines": (20, 22),
            "coding_platform": (22, 24),
        }
    
    def get_guidance(self, topic: str) -> Optional[str]:
        """
        Get expert guidance on a specific topic.
        
        Args:
            topic: Topic to look up (e.g., "functions", "file_io", "exceptions")
            
        Returns:
            Relevant content from the manual, or None if not found
        """
        if topic not in self.toc:
            return None
        
        start_page, end_page = self.toc[topic]
        
        # Check cache first
        cache_key = f"{start_page}:{end_page}"
        if cache_key in self.pages_cache:
            return self.pages_cache[cache_key]
        
        # Extract pages
        self._load_pdf()
        
        content_parts = []
        for page_num in range(start_page - 1, end_page):
            try:
                page_text = self.pdf_reader.pages[page_num].extract_text()
                content_parts.append(page_text)
            except:
                pass
        
        content = "\n\n".join(content_parts)
        self.pages_cache[cache_key] = content
        
        return content
    
    def search_manual(self, query: str, max_results: int = 3) -> List[tuple]:
        """
        Search the entire manual for relevant content.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of (page_number, content_snippet) tuples
        """
        self._load_pdf()
        
        results = []
        query_lower = query.lower()
        
        for page_num in range(len(self.pdf_reader.pages)):
            try:
                page_text = self.pdf_reader.pages[page_num].extract_text()
                
                if query_lower in page_text.lower():
                    # Extract snippet around match
                    idx = page_text.lower().find(query_lower)
                    start = max(0, idx - 200)
                    end = min(len(page_text), idx + 300)
                    snippet = page_text[start:end]
                    
                    results.append((page_num + 1, snippet))
                    
                    if len(results) >= max_results:
                        break
            except:
                pass
        
        return results
    
    def get_best_practices(self, category: str) -> str:
        """
        Get best practices for a coding category.
        
        Args:
            category: One of 'functions', 'classes', 'error_handling', 
                     'file_io', 'data_structures'
        
        Returns:
            Best practices content
        """
        mapping = {
            'functions': 'functions',
            'error_handling': 'exceptions',
            'file_io': 'file_io',
            'data_structures': 'lists',
            'classes': 'being_programmer',
        }
        
        topic = mapping.get(category)
        if topic:
            return self.get_guidance(topic) or ""
        
        return ""
    
    def enhance_prompt(self, task: str, llm_prompt: str) -> str:
        """
        Enhance an LLM prompt with relevant knowledge from the manual.
        
        Args:
            task: Task description
            llm_prompt: Original LLM prompt
            
        Returns:
            Enhanced prompt with manual guidance
        """
        # Detect topics from task
        task_lower = task.lower()
        
        relevant_topics = []
        
        if any(word in task_lower for word in ['function', 'def', 'method']):
            relevant_topics.append('functions')
        
        if any(word in task_lower for word in ['error', 'exception', 'try', 'catch']):
            relevant_topics.append('exceptions')
        
        if any(word in task_lower for word in ['file', 'read', 'write', 'open']):
            relevant_topics.append('file_io')
        
        if any(word in task_lower for word in ['list', 'dict', 'tuple', 'array']):
            relevant_topics.append('lists')
        
        if any(word in task_lower for word in ['class', 'object', 'oop']):
            relevant_topics.append('being_programmer')
        
        if any(word in task_lower for word in ['loop', 'for', 'while', 'if']):
            relevant_topics.append('conditions_loops')
        
        # Get guidance for relevant topics
        guidance_parts = []
        
        for topic in relevant_topics[:2]:  # Limit to 2 topics to avoid token bloat
            guidance = self.get_guidance(topic)
            if guidance:
                # Truncate to avoid overwhelming the prompt
                truncated = guidance[:1000] if len(guidance) > 1000 else guidance
                guidance_parts.append(f"[Expert Guidance - {topic}]\n{truncated}")
        
        # Enhance prompt
        if guidance_parts:
            enhanced = f"""{llm_prompt}

EXPERT PYTHON GUIDANCE (from Python Coding Manual):
{chr(10).join(guidance_parts)}

Apply the best practices and patterns from the manual above.
"""
            return enhanced
        
        return llm_prompt
    
    def get_available_topics(self) -> List[str]:
        """Get list of available topics in the knowledge base."""
        return sorted(self.toc.keys())
    
    def get_manual_stats(self) -> dict:
        """Get statistics about the manual."""
        self._load_pdf()
        
        return {
            "total_pages": len(self.pdf_reader.pages),
            "available_topics": len(self.toc),
            "topics": list(self.toc.keys()),
            "file_size_mb": os.path.getsize(self.pdf_path) / (1024 * 1024),
            "pdf_path": str(self.pdf_path)
        }


def integrate_knowledge_with_agent(agent, pdf_path: str = None):
    """
    Integrate Python Coding Manual knowledge into an autonomous agent.
    
    Args:
        agent: AutonomousAgent instance
        pdf_path: Optional path to PDF
        
    Returns:
        Enhanced agent with knowledge base
    """
    knowledge = PythonManualKnowledge(pdf_path)
    
    # Store knowledge base
    agent.knowledge_base = knowledge
    
    # Wrap the LLM function to enhance prompts
    original_llm = agent.llm
    
    def enhanced_llm(prompt: str) -> str:
        """LLM wrapper that adds manual guidance."""
        # Check if this is a code generation prompt
        if "write" in prompt.lower() and "code" in prompt.lower():
            # Try to extract the task from prompt
            lines = prompt.split('\n')
            task = ""
            for line in lines:
                if "task:" in line.lower() or "current task:" in line.lower():
                    task = line.split(':', 1)[1].strip()
                    break
            
            if task:
                prompt = knowledge.enhance_prompt(task, prompt)
        
        return original_llm(prompt)
    
    agent.llm = enhanced_llm
    
    return agent


# Example usage
if __name__ == "__main__":
    # Initialize knowledge base
    kb = PythonManualKnowledge()
    
    # Get stats
    stats = kb.get_manual_stats()
    print("📚 Python Coding Manual Knowledge Base")
    print(f"  Pages: {stats['total_pages']}")
    print(f"  Topics: {stats['available_topics']}")
    print(f"  Size: {stats['file_size_mb']:.1f} MB")
    
    # Get guidance on a topic
    print("\n🔍 Getting guidance on 'functions'...")
    guidance = kb.get_guidance('functions')
    if guidance:
        print(f"  Found {len(guidance)} characters of content")
        print(f"  Preview: {guidance[:200]}...")
    
    # Search manual
    print("\n🔎 Searching for 'error handling'...")
    results = kb.search_manual("error handling", max_results=2)
    for page, snippet in results:
        print(f"  Page {page}: {snippet[:100]}...")
    
    # List available topics
    print("\n📑 Available Topics:")
    for topic in kb.get_available_topics()[:10]:
        print(f"  - {topic}")
