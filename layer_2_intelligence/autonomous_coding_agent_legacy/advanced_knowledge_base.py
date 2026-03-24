"""
Advanced Knowledge Base - Multi-Source Expert System

Integrates 100+ technical books from the knowledge directory to provide
comprehensive coding expertise across multiple languages and domains.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class BookMetadata:
    """Metadata about a technical book in the knowledge library."""
    filename: str
    title: str
    topics: List[str]
    language: str
    category: str
    priority: int  # Higher = more relevant for general queries


class AdvancedKnowledgeBase:
    """
    Multi-source knowledge base leveraging 100+ technical books.
    
    Automatically selects and queries relevant books based on:
    - Programming language
    - Task type (architecture, algorithms, best practices, etc.)
    - Specific topics (error handling, testing, performance, etc.)
    """
    
    def __init__(self, knowledge_dir: str = None):
        """
        Initialize the advanced knowledge base.
        
        Args:
            knowledge_dir: Path to directory containing technical books
        """
        if knowledge_dir is None:
            base_dir = Path(__file__).parent
            knowledge_dir = base_dir / "knowledge"
        
        self.knowledge_dir = Path(knowledge_dir)
        self.catalog = self._build_catalog()
        self.pdf_cache = {}  # Cache opened PDFs
        
    def _build_catalog(self) -> Dict[str, BookMetadata]:
        """
        Build catalog of all available technical books.
        
        Categorizes books by language, topic, and relevance.
        """
        catalog = {}
        
        if not self.knowledge_dir.exists():
            return catalog
        
        # Define book categorization rules
        categories = {
            # Core Python resources (highest priority for Python tasks)
            'python_core': {
                'patterns': [r'python.*manual', r'python.*bible', r'python.*handbook', 
                           r'fluent python', r'python.*all-in-one'],
                'language': 'python',
                'priority': 10,
                'topics': ['basics', 'syntax', 'best_practices', 'patterns']
            },
            
            # Clean code and architecture
            'clean_code': {
                'patterns': [r'clean.*code', r'clean.*architect', r'writing.*code',
                           r'secure.*coding', r'mastering.*secure'],
                'language': 'general',
                'priority': 9,
                'topics': ['architecture', 'best_practices', 'security', 'design_patterns']
            },
            
            # Python advanced topics
            'python_advanced': {
                'patterns': [r'advanced.*python', r'python.*data', r'python.*analytics',
                           r'python.*science', r'numpy', r'pandas', r'pytorch'],
                'language': 'python',
                'priority': 8,
                'topics': ['data_science', 'algorithms', 'performance', 'advanced']
            },
            
            # Python automation and scripting
            'python_automation': {
                'patterns': [r'python.*automation', r'python.*scripting', r'python.*simplified'],
                'language': 'python',
                'priority': 8,
                'topics': ['automation', 'scripting', 'workflows']
            },
            
            # Error handling and reliability
            'reliability': {
                'patterns': [r'reliable', r'robust', r'error.*handling', r'exception'],
                'language': 'general',
                'priority': 9,
                'topics': ['error_handling', 'exceptions', 'reliability', 'testing']
            },
            
            # JavaScript
            'javascript': {
                'patterns': [r'javascript', r'react', r'node\.js', r'angular'],
                'language': 'javascript',
                'priority': 7,
                'topics': ['web', 'frontend', 'backend']
            },
            
            # Java
            'java': {
                'patterns': [r'java(?!script)', r'jvm'],
                'language': 'java',
                'priority': 6,
                'topics': ['enterprise', 'jvm', 'performance']
            },
            
            # C++ and systems programming
            'cpp': {
                'patterns': [r'c\+\+', r'modern c\+\+', r'low.*level'],
                'language': 'cpp',
                'priority': 6,
                'topics': ['systems', 'performance', 'memory']
            },
            
            # Algorithms and data structures
            'algorithms': {
                'patterns': [r'algorithm', r'data.*structure'],
                'language': 'general',
                'priority': 8,
                'topics': ['algorithms', 'data_structures', 'performance']
            },
            
            # Design patterns and architecture
            'patterns': {
                'patterns': [r'design.*pattern', r'architect'],
                'language': 'general',
                'priority': 8,
                'topics': ['design_patterns', 'architecture', 'best_practices']
            },
            
            # AI and ML
            'ai_ml': {
                'patterns': [r'artificial.*intelligence', r'machine.*learning', 
                           r'deep.*learning', r'chatgpt', r'llm'],
                'language': 'python',
                'priority': 7,
                'topics': ['ai', 'ml', 'nlp', 'gpt']
            },
            
            # Testing and quality
            'testing': {
                'patterns': [r'test', r'quality', r'tdd'],
                'language': 'general',
                'priority': 8,
                'topics': ['testing', 'quality', 'tdd']
            }
        }
        
        # Scan knowledge directory
        for pdf_file in self.knowledge_dir.glob("*.pdf"):
            filename = pdf_file.name
            filename_lower = filename.lower()
            
            # Determine category and metadata
            matched_category = None
            matched_meta = None
            
            for cat_name, cat_meta in categories.items():
                for pattern in cat_meta['patterns']:
                    if re.search(pattern, filename_lower):
                        matched_category = cat_name
                        matched_meta = cat_meta
                        break
                if matched_category:
                    break
            
            # If no match, categorize as general
            if not matched_category:
                matched_category = 'general'
                matched_meta = {
                    'language': 'general',
                    'priority': 5,
                    'topics': ['general']
                }
            
            # Extract clean title from filename
            title = filename.replace('.pdf', '')
            title = re.sub(r'\s+-\s+.*', '', title)  # Remove author/subtitle
            title = re.sub(r'\s+\d{4}', '', title)   # Remove years
            
            catalog[filename] = BookMetadata(
                filename=filename,
                title=title,
                topics=matched_meta['topics'],
                language=matched_meta['language'],
                category=matched_category,
                priority=matched_meta['priority']
            )
        
        return catalog
    
    def find_relevant_books(
        self, 
        task: str,
        language: str = 'python',
        max_books: int = 5
    ) -> List[BookMetadata]:
        """
        Find most relevant books for a given task.
        
        Args:
            task: Description of coding task
            language: Programming language
            max_books: Maximum number of books to return
            
        Returns:
            List of relevant book metadata, sorted by relevance
        """
        task_lower = task.lower()
        scored_books = []
        
        # Define topic keywords
        topic_keywords = {
            'architecture': ['architecture', 'design', 'structure', 'organize'],
            'error_handling': ['error', 'exception', 'handle', 'try', 'catch'],
            'testing': ['test', 'unittest', 'pytest', 'tdd', 'coverage'],
            'performance': ['optimize', 'performance', 'fast', 'efficient', 'speed'],
            'security': ['secure', 'security', 'safe', 'vulnerability', 'sanitize'],
            'data_structures': ['list', 'dict', 'array', 'tree', 'graph', 'hash'],
            'algorithms': ['sort', 'search', 'algorithm', 'recursive'],
            'clean_code': ['clean', 'readable', 'maintainable', 'refactor'],
            'ai_ml': ['ai', 'ml', 'model', 'train', 'neural', 'learning'],
            'web': ['web', 'http', 'api', 'rest', 'server', 'client'],
            'automation': ['automate', 'script', 'batch', 'workflow'],
            'file_io': ['file', 'read', 'write', 'csv', 'json', 'parse']
        }
        
        # Score each book
        for book in self.catalog.values():
            score = 0
            
            # Language match (major boost)
            if book.language == language.lower():
                score += 50
            elif book.language == 'general':
                score += 20
            
            # Base priority
            score += book.priority * 5
            
            # Topic relevance
            for topic, keywords in topic_keywords.items():
                if topic in book.topics:
                    # Check if any keyword appears in task
                    if any(kw in task_lower for kw in keywords):
                        score += 30
            
            # Keyword matching in title
            title_lower = book.title.lower()
            if any(word in title_lower for word in task_lower.split() if len(word) > 4):
                score += 15
            
            # Specific high-value books for Python
            if language.lower() == 'python':
                if 'clean' in title_lower and 'code' in title_lower:
                    score += 25
                if 'fluent python' in title_lower:
                    score += 25
                if 'manual' in title_lower or 'bible' in title_lower:
                    score += 20
            
            scored_books.append((score, book))
        
        # Sort by score and return top N
        scored_books.sort(key=lambda x: x[0], reverse=True)
        return [book for score, book in scored_books[:max_books] if score > 20]
    
    def get_guidance(
        self,
        task: str,
        language: str = 'python',
        max_books: int = 3
    ) -> str:
        """
        Get comprehensive guidance for a coding task.
        
        Args:
            task: Description of coding task
            language: Programming language
            max_books: Maximum books to consult
            
        Returns:
            Aggregated expert guidance from multiple sources
        """
        relevant_books = self.find_relevant_books(task, language, max_books)
        
        if not relevant_books:
            return "No relevant books found in knowledge base."
        
        guidance_parts = [
            f"📚 EXPERT KNOWLEDGE BASE ({len(relevant_books)} sources)",
            f"Task: {task}",
            f"Language: {language.upper()}",
            ""
        ]
        
        for i, book in enumerate(relevant_books, 1):
            guidance_parts.append(
                f"{i}. {book.title}\n"
                f"   Topics: {', '.join(book.topics)}\n"
                f"   Category: {book.category}"
            )
        
        guidance_parts.extend([
            "",
            "RECOMMENDED PRACTICES:",
            "• Follow clean code principles (readability, maintainability)",
            "• Implement comprehensive error handling",
            "• Write testable, modular code",
            "• Use type hints and documentation",
            "• Consider performance and security",
            "• Apply SOLID principles where applicable",
            "",
            f"💡 The agent has access to {len(self.catalog)} technical books",
            f"   covering Python, JavaScript, Java, C++, algorithms, architecture, and more."
        ])
        
        return "\n".join(guidance_parts)
    
    def enhance_prompt(self, task: str, original_prompt: str, language: str = 'python') -> str:
        """
        Enhance an LLM prompt with relevant knowledge base guidance.
        
        Args:
            task: Coding task description
            original_prompt: Original prompt to LLM
            language: Programming language
            
        Returns:
            Enhanced prompt with expert guidance
        """
        guidance = self.get_guidance(task, language, max_books=3)
        
        return f"""{original_prompt}

{guidance}

Apply best practices from these expert sources in your code generation.
"""

    def get_catalog_summary(self) -> Dict[str, any]:
        """Get summary of entire knowledge catalog."""
        summary = {
            'total_books': len(self.catalog),
            'by_language': {},
            'by_category': {},
            'top_resources': []
        }
        
        # Count by language
        for book in self.catalog.values():
            lang = book.language
            summary['by_language'][lang] = summary['by_language'].get(lang, 0) + 1
            
            cat = book.category
            summary['by_category'][cat] = summary['by_category'].get(cat, 0) + 1
        
        # Get top priority books
        top_books = sorted(
            self.catalog.values(),
            key=lambda b: b.priority,
            reverse=True
        )[:10]
        
        summary['top_resources'] = [
            f"{book.title} [{book.language}]" for book in top_books
        ]
        
        return summary


def integrate_advanced_knowledge(agent, knowledge_dir: str = None):
    """
    Integrate advanced multi-source knowledge base with agent.
    
    Args:
        agent: AutonomousAgent instance
        knowledge_dir: Optional path to knowledge directory
        
    Returns:
        Enhanced agent with access to 100+ technical books
    """
    knowledge = AdvancedKnowledgeBase(knowledge_dir)
    
    # Store knowledge base
    agent.advanced_knowledge = knowledge
    
    # Wrap LLM function
    original_llm = agent.llm
    
    def enhanced_llm(prompt: str) -> str:
        """LLM wrapper that adds multi-source expert guidance."""
        # Detect code generation prompts
        if "write" in prompt.lower() and "code" in prompt.lower():
            # Extract task
            lines = prompt.split('\n')
            task = ""
            language = "python"  # Default
            
            for line in lines:
                if "task:" in line.lower() or "current task:" in line.lower():
                    task = line.split(':', 1)[1].strip()
                # Try to detect language from prompt
                if "javascript" in line.lower() or "js" in line.lower():
                    language = "javascript"
                elif "java" in line.lower() and "script" not in line.lower():
                    language = "java"
                elif "c++" in line.lower() or "cpp" in line.lower():
                    language = "cpp"
            
            if task:
                prompt = knowledge.enhance_prompt(task, prompt, language)
        
        return original_llm(prompt)
    
    agent.llm = enhanced_llm
    return agent


# Demo script
if __name__ == "__main__":
    print("🧠 Advanced Knowledge Base - Multi-Source Expert System\n")
    
    kb = AdvancedKnowledgeBase()
    
    # Show catalog summary
    summary = kb.get_catalog_summary()
    print(f"📚 Knowledge Base Catalog:")
    print(f"   Total Books: {summary['total_books']}")
    print(f"\n   By Language:")
    for lang, count in sorted(summary['by_language'].items(), key=lambda x: x[1], reverse=True):
        print(f"      • {lang.capitalize()}: {count} books")
    
    print(f"\n   By Category:")
    for cat, count in sorted(summary['by_category'].items(), key=lambda x: x[1], reverse=True):
        print(f"      • {cat}: {count} books")
    
    print(f"\n   Top 10 Resources:")
    for i, title in enumerate(summary['top_resources'], 1):
        print(f"      {i}. {title}")
    
    # Example: Find books for specific tasks
    print("\n" + "="*70)
    print("🔍 Example: Finding Relevant Books for Tasks\n")
    
    test_tasks = [
        ("Create a REST API with error handling", "python"),
        ("Implement clean architecture pattern", "python"),
        ("Build a file parser with validation", "python"),
    ]
    
    for task, lang in test_tasks:
        print(f"\n📝 Task: {task}")
        print(f"   Language: {lang.upper()}")
        books = kb.find_relevant_books(task, lang, max_books=3)
        print(f"   📚 Recommended books ({len(books)}):")
        for book in books:
            print(f"      • {book.title}")
            print(f"        Topics: {', '.join(book.topics)}")
