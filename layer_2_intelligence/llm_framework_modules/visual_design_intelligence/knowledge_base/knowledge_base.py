"""
Visual Design Knowledge Base

RAG system for apparel design logic and game art styles
Indexes and searches 38,750+ lines of visual design expertise
"""

import json
from pathlib import Path
from typing import List, Dict, Optional
import hashlib


class VisualDesignKnowledgeBase:
    """RAG knowledge base for visual design intelligence"""
    
    def __init__(self, knowledge_dir: Optional[Path] = None):
        self.knowledge_dir = knowledge_dir or Path(__file__).parent
        self.apparel_knowledge = []
        self.game_art_knowledge = []
        self.indexed = False
        
    def load_knowledge_files(self):
        """Load and index knowledge from shirts.md and STYLES1.md"""
        # Load apparel design knowledge
        apparel_file = Path("S:/Stack Template/Modules/shirts.md")
        if apparel_file.exists():
            self.apparel_knowledge = self._parse_apparel_knowledge(apparel_file)
        
        # Load game art style knowledge
        game_art_file = Path("S:/Stack Template/Modules/STYLES1.md")
        if game_art_file.exists():
            self.game_art_knowledge = self._parse_game_art_knowledge(game_art_file)
        
        self.indexed = True
        
        return {
            "apparel_entries": len(self.apparel_knowledge),
            "game_art_entries": len(self.game_art_knowledge),
            "total_entries": len(self.apparel_knowledge) + len(self.game_art_knowledge)
        }
    
    def _parse_apparel_knowledge(self, file_path: Path) -> List[Dict]:
        """Parse apparel design knowledge from shirts.md"""
        knowledge_entries = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse into logical sections
            sections = content.split('\n\n')
            
            for i, section in enumerate(sections):
                if len(section.strip()) > 50:  # Meaningful content
                    entry = {
                        "id": self._generate_id(f"apparel_{i}"),
                        "domain": "apparel_design",
                        "content": section.strip(),
                        "keywords": self._extract_keywords(section),
                        "type": self._classify_apparel_section(section)
                    }
                    knowledge_entries.append(entry)
        
        except Exception as e:
            print(f"Warning: Could not load apparel knowledge: {e}")
        
        return knowledge_entries
    
    def _parse_game_art_knowledge(self, file_path: Path) -> List[Dict]:
        """Parse game art style knowledge from STYLES1.md"""
        knowledge_entries = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Try to parse JSON schemas
            json_blocks = self._extract_json_blocks(content)
            
            for i, json_str in enumerate(json_blocks):
                try:
                    style_data = json.loads(json_str)
                    entry = {
                        "id": self._generate_id(f"game_art_{i}"),
                        "domain": "game_art",
                        "content": json_str,
                        "style_name": style_data.get("system_name", f"style_{i}"),
                        "rules": style_data.get("rules", []),
                        "keywords": self._extract_keywords(json_str),
                        "type": "style_schema"
                    }
                    knowledge_entries.append(entry)
                except json.JSONDecodeError:
                    continue
            
            # Also parse text sections
            sections = content.split('\n\n')
            for i, section in enumerate(sections):
                if len(section.strip()) > 50 and not section.strip().startswith('{'):
                    entry = {
                        "id": self._generate_id(f"game_art_text_{i}"),
                        "domain": "game_art",
                        "content": section.strip(),
                        "keywords": self._extract_keywords(section),
                        "type": "descriptive_text"
                    }
                    knowledge_entries.append(entry)
        
        except Exception as e:
            print(f"Warning: Could not load game art knowledge: {e}")
        
        return knowledge_entries
    
    def _extract_json_blocks(self, content: str) -> List[str]:
        """Extract JSON code blocks from markdown"""
        import re
        
        # Match JSON code blocks
        pattern = r'```json\s*(.*?)\s*```'
        matches = re.findall(pattern, content, re.DOTALL)
        
        return matches
    
    def _classify_apparel_section(self, text: str) -> str:
        """Classify apparel knowledge section type"""
        text_lower = text.lower()
        
        if 'colorway' in text_lower or 'color' in text_lower:
            return 'colorways'
        elif 'typography' in text_lower or 'font' in text_lower:
            return 'typography'
        elif 'motif' in text_lower or 'pattern' in text_lower:
            return 'motifs'
        elif 'texture' in text_lower or 'halftone' in text_lower:
            return 'textures'
        elif 'material' in text_lower or 'cotton' in text_lower or 'polyblend' in text_lower:
            return 'material_constraints'
        elif 'meme' in text_lower or 'space jam' in text_lower:
            return 'cultural_callbacks'
        elif 'emotional' in text_lower or 'emotion' in text_lower:
            return 'emotional_tone'
        else:
            return 'general'
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        import re
        
        # Common design keywords
        keywords_patterns = [
            r'\b(neon|metallic|muted|bright|jewel|retro)\b',
            r'\b(colorway|palette|color)\b',
            r'\b(typography|font|text|graffiti)\b',
            r'\b(motif|pattern|geometric|organic)\b',
            r'\b(texture|halftone|vhs|glitch|chrome)\b',
            r'\b(cotton|polyblend|material)\b',
            r'\b(Space Jam|Dream Team|Showtime)\b',
            r'\b(pose|character|mecha|heroic)\b',
            r'\b(flat shading|gradient|rendering)\b'
        ]
        
        keywords = []
        text_lower = text.lower()
        
        for pattern in keywords_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            keywords.extend(matches)
        
        return list(set(keywords))[:10]  # Top 10 unique keywords
    
    def _generate_id(self, base: str) -> str:
        """Generate unique ID for knowledge entry"""
        return hashlib.md5(base.encode()).hexdigest()[:12]
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        domain: Optional[str] = None
    ) -> List[Dict]:
        """
        Search knowledge base
        
        Args:
            query: Search query
            top_k: Number of results to return
            domain: Filter by domain ('apparel', 'game_art', or None for all)
        """
        if not self.indexed:
            self.load_knowledge_files()
        
        # Combine knowledge bases
        all_knowledge = []
        if domain == "apparel" or domain is None:
            all_knowledge.extend(self.apparel_knowledge)
        if domain == "game_art" or domain is None:
            all_knowledge.extend(self.game_art_knowledge)
        
        # Simple keyword-based search (in real implementation, would use embeddings)
        query_lower = query.lower()
        query_keywords = query_lower.split()
        
        scored_results = []
        for entry in all_knowledge:
            score = 0
            content_lower = entry["content"].lower()
            
            # Score based on keyword matches
            for keyword in query_keywords:
                if keyword in content_lower:
                    score += content_lower.count(keyword)
            
            # Boost if query keywords in entry keywords
            for keyword in entry.get("keywords", []):
                if keyword.lower() in query_lower:
                    score += 5
            
            if score > 0:
                scored_results.append((score, entry))
        
        # Sort by score and return top k
        scored_results.sort(reverse=True, key=lambda x: x[0])
        return [entry for score, entry in scored_results[:top_k]]
    
    def get_apparel_logic_blocks(self) -> List[str]:
        """Get all apparel design logic block types"""
        types = set()
        for entry in self.apparel_knowledge:
            if entry.get("type"):
                types.add(entry["type"])
        return sorted(list(types))
    
    def get_game_art_styles(self) -> List[str]:
        """Get all game art style names"""
        styles = set()
        for entry in self.game_art_knowledge:
            if entry.get("style_name"):
                styles.add(entry["style_name"])
        return sorted(list(styles))
    
    def get_statistics(self) -> Dict:
        """Get knowledge base statistics"""
        if not self.indexed:
            self.load_knowledge_files()
        
        return {
            "total_entries": len(self.apparel_knowledge) + len(self.game_art_knowledge),
            "apparel_entries": len(self.apparel_knowledge),
            "game_art_entries": len(self.game_art_knowledge),
            "apparel_types": self.get_apparel_logic_blocks(),
            "game_art_styles": self.get_game_art_styles(),
            "indexed": self.indexed
        }
