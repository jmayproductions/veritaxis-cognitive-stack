"""
Game Design Knowledge Base with RAG capabilities.
Loads and indexes the 4,980-line gamedesign.md and console specs JSON.
"""

from pathlib import Path
from typing import Dict, List, Optional, Any
import json
import re


class GameDesignKnowledgeBase:
    """
    Knowledge base for game design fundamentals and console specifications.
    Provides RAG-style retrieval from gamedesign.md and game_system_styles.json.
    """
    
    def __init__(
        self,
        gamedesign_path: Path,
        console_specs_path: Path
    ):
        """
        Initialize knowledge base.
        
        Args:
            gamedesign_path: Path to gamedesign.md (4,980 lines)
            console_specs_path: Path to game_system_styles.json (80+ consoles)
        """
        self.gamedesign_path = Path(gamedesign_path)
        self.console_specs_path = Path(console_specs_path)
        
        self.gamedesign_content = None
        self.console_specs = {}
        self.index = {}
        
        self._load_knowledge()
        self._build_index()
    
    
    def _load_knowledge(self):
        """Load all knowledge base files."""
        # Load gamedesign.md
        if self.gamedesign_path.exists():
            with open(self.gamedesign_path, 'r', encoding='utf-8') as f:
                self.gamedesign_content = f.read()
        
        # Load console specs JSON (handle both array and JSONL format)
        if self.console_specs_path.exists():
            with open(self.console_specs_path, 'r', encoding='utf-8') as f:
                content = f.read()
                try:
                    # Try as JSON array first
                    specs_list = json.loads(content)
                except json.JSONDecodeError:
                    # Try as JSONL (newline-delimited JSON objects)
                    specs_list = []
                    for line in content.strip().split('\n}'):
                        if line.strip():
                            # Add closing brace back if not at end
                            obj_str = line.strip() + ('}' if not line.strip().endswith('}') else '')
                            # Remove leading array bracket if present
                            obj_str = obj_str.lstrip('[').strip()
                            if obj_str:
                                try:
                                    specs_list.append(json.loads(obj_str))
                                except json.JSONDecodeError:
                                    continue
                
                # Index by style_id
                for spec in specs_list:
                    self.console_specs[spec['style_id']] = spec
    
    
    def _build_index(self):
        """Build searchable index of game design content."""
        if not self.gamedesign_content:
            return
        
        # Split into sections
        sections = re.split(r'\n##\s+', self.gamedesign_content)
        
        for section in sections:
            if not section.strip():
                continue
            
            # Extract title
            lines = section.split('\n')
            title = lines[0].strip() if lines else 'Untitled'
            content = '\n'.join(lines[1:]) if len(lines) > 1 else ''
            
            # Index by keywords
            keywords = self._extract_keywords(title + ' ' + content)
            
            self.index[title] = {
                'content': content,
                'keywords': keywords
            }
    
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text."""
        # Simple keyword extraction (can be enhanced with NLP)
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        
        # Game design specific keywords
        important_keywords = {
            'procedural', 'generation', 'algorithm', 'player', 'agency',
            'narrative', 'mechanics', 'feedback', 'loop', 'design',
            'system', 'emergence', 'roguelike', 'dungeon', 'loot',
            'economy', 'balance', 'spatial', 'immersion', 'feel',
            'responsiveness', 'juice', 'compression', 'fractal'
        }
        
        return [w for w in words if w in important_keywords]
    
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        Query the knowledge base with natural language.
        
        Args:
            question: Natural language question
            
        Returns:
            Answer with relevant sections and sources
        """
        question_lower = question.lower()
        question_keywords = self._extract_keywords(question_lower)
        
        # Find relevant sections
        matches = []
        for title, data in self.index.items():
            score = len(set(question_keywords) & set(data['keywords']))
            if score > 0:
                matches.append({
                    'title': title,
                    'content': data['content'][:500],  # Preview
                    'score': score
                })
        
        # Sort by relevance
        matches.sort(key=lambda x: x['score'], reverse=True)
        
        return {
            'question': question,
            'results': matches[:5],  # Top 5 results
            'total_matches': len(matches)
        }
    
    
    def search(self, keyword: str) -> List[str]:
        """
        Search for sections containing a keyword.
        
        Args:
            keyword: Search keyword
            
        Returns:
            List of matching section titles
        """
        keyword_lower = keyword.lower()
        matches = []
        
        for title, data in self.index.items():
            if keyword_lower in data['content'].lower() or keyword_lower in title.lower():
                matches.append(title)
        
        return matches
    
    
    def get_console_spec(self, console_id: str) -> Optional[Dict[str, Any]]:
        """
        Get hardware specifications for a console.
        
        Args:
            console_id: Console style ID
            
        Returns:
            Console specification dictionary
        """
        return self.console_specs.get(console_id)
    
    
    def list_consoles(self, era: Optional[str] = None) -> List[Dict[str, str]]:
        """
        List all available consoles, optionally filtered by era.
        
        Args:
            era: Filter by era (1970s, 1980s, 1990s, 2000s)
            
        Returns:
            List of console info (id, name, era)
        """
        consoles = []
        
        for console_id, spec in self.console_specs.items():
            if era and spec.get('era') != era:
                continue
            
            consoles.append({
                'id': console_id,
                'name': spec.get('style_id', console_id),
                'era': spec.get('era', 'unknown')
            })
        
        return consoles
    
    
    def get_design_principle(self, topic: str) -> Optional[str]:
        """
        Get game design principle for a specific topic.
        
        Args:
            topic: Design topic (e.g., 'procedural generation', 'player agency')
            
        Returns:
            Relevant design principle text
        """
        results = self.query(topic)
        
        if results['results']:
            return results['results'][0]['content']
        
        return None
    
    
    def get_algorithm(self, algorithm_name: str) -> Optional[Dict[str, Any]]:
        """
        Get algorithm details from knowledge base.
        
        Args:
            algorithm_name: Name of algorithm (e.g., 'dungeon generation')
            
        Returns:
            Algorithm details if found
        """
        if not self.gamedesign_content:
            return None
        
        # Search for algorithm sections
        pattern = rf'##\s+.*{re.escape(algorithm_name)}.*?\n(.*?)(?=\n##|\Z)'
        matches = re.findall(pattern, self.gamedesign_content, re.IGNORECASE | re.DOTALL)
        
        if matches:
            return {
                'name': algorithm_name,
                'description': matches[0][:1000]  # First 1000 chars
            }
        
        return None
