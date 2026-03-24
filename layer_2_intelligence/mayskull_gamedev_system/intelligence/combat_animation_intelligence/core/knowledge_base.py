"""
Knowledge base for combat and animation data using RAG.

Indexes and provides semantic search over:
- 17,350 lines of fighting styles (martial arts)
- 8,230 lines of combat styles (military units)
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Optional


class CombatKnowledgeBase:
    """RAG-powered knowledge base for combat and animation data."""
    
    def __init__(
        self,
        fighting_styles_path: Optional[str] = None,
        combat_styles_path: Optional[str] = None
    ):
        """
        Initialize knowledge base with combat data.
        
        Args:
            fighting_styles_path: Path to fighting_styles.json
            combat_styles_path: Path to combat_styles.json
        """
        # Default paths relative to module
        module_dir = Path(__file__).parent.parent
        self.fighting_styles_path = Path(fighting_styles_path or module_dir / "knowledge" / "fighting_styles.json")
        self.combat_styles_path = Path(combat_styles_path or module_dir / "knowledge" / "combat_styles.json")
        
        self.fighting_styles = {}
        self.combat_units = {}
        self.index = {}
        
        self._load_knowledge()
        self._build_index()
    
    def _load_knowledge(self):
        """Load fighting styles and combat units from JSON files."""
        # Load fighting styles (JSONL format)
        if self.fighting_styles_path.exists():
            with open(self.fighting_styles_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # Handle JSONL (newline-delimited JSON objects)
                for line in content.strip().split('\n}'):
                    if line.strip():
                        obj_str = line.strip() + ('}' if not line.strip().endswith('}') else '')
                        obj_str = obj_str.lstrip('[').strip()
                        if obj_str:
                            try:
                                style = json.loads(obj_str)
                                self.fighting_styles[style['style_id']] = style
                            except json.JSONDecodeError:
                                continue
        
        # Load combat units (JSONL or array format)
        if self.combat_styles_path.exists():
            with open(self.combat_styles_path, 'r', encoding='utf-8') as f:
                content = f.read()
                try:
                    # Try as JSON array first
                    units_list = json.loads(content)
                    for unit in units_list:
                        key = f"{unit.get('era', 'unknown')}_{unit.get('unit_type', 'unknown')}"
                        self.combat_units[key] = unit
                except json.JSONDecodeError:
                    # Try as JSONL
                    for line in content.strip().split('\n}'):
                        if line.strip():
                            obj_str = line.strip() + ('}' if not line.strip().endswith('}') else '')
                            obj_str = obj_str.lstrip('[').strip()
                            if obj_str:
                                try:
                                    unit = json.loads(obj_str)
                                    key = f"{unit.get('era', 'unknown')}_{unit.get('unit_type', 'unknown')}"
                                    self.combat_units[key] = unit
                                except json.JSONDecodeError:
                                    continue
    
    def _build_index(self):
        """Build searchable index with keywords."""
        # Index fighting styles
        for style_id, style in self.fighting_styles.items():
            keywords = set()
            
            # Extract keywords from tags
            if 'tags' in style:
                keywords.update(word.lower() for word in style['tags'])
            
            # Extract from genre and mood
            if 'genre' in style:
                keywords.update(word.lower() for word in style['genre'])
            if 'mood' in style:
                keywords.update(word.lower() for word in style['mood'])
            
            # Extract from era
            if 'era' in style:
                keywords.add(style['era'].lower())
            
            # Extract move names
            if 'move_set' in style and style['move_set']:
                for move in style['move_set']:
                    if 'name' in move:
                        keywords.add(move['name'].lower().replace(' ', '_'))
            
            self.index[f"fighting_{style_id}"] = {
                'type': 'fighting_style',
                'id': style_id,
                'keywords': keywords,
                'data': style
            }
        
        # Index combat units
        for unit_id, unit in self.combat_units.items():
            keywords = set()
            
            # Extract from tags
            if 'tags' in unit:
                keywords.update(word.lower() for word in unit['tags'])
            
            # Extract from era and unit type
            if 'era' in unit:
                keywords.add(unit['era'].lower().replace(' ', '_'))
            if 'unit_type' in unit:
                keywords.add(unit['unit_type'].lower())
            
            # Extract from weapon and formations
            if 'weapon' in unit:
                keywords.add(unit['weapon'].lower().replace(' ', '_'))
            if 'formations' in unit:
                keywords.update(f.lower() for f in unit['formations'])
            
            self.index[f"unit_{unit_id}"] = {
                'type': 'combat_unit',
                'id': unit_id,
                'keywords': keywords,
                'data': unit
            }
    
    def _extract_keywords(self, text: str) -> set:
        """Extract keywords from text."""
        words = text.lower().replace('-', ' ').replace('_', ' ').split()
        return set(words)
    
    def query(self, question: str, limit: int = 5) -> Dict[str, Any]:
        """
        Query knowledge base with natural language.
        
        Args:
            question: Natural language question
            limit: Maximum results to return
            
        Returns:
            Results with relevance scores
        """
        question_keywords = self._extract_keywords(question)
        
        matches = []
        for key, data in self.index.items():
            score = len(question_keywords & data['keywords'])
            if score > 0:
                matches.append({
                    'type': data['type'],
                    'id': data['id'],
                    'score': score,
                    'data': data['data']
                })
        
        # Sort by relevance
        matches.sort(key=lambda x: x['score'], reverse=True)
        
        return {
            'query': question,
            'results': matches[:limit],
            'total_matches': len(matches)
        }
    
    def get_fighting_style(self, style_id: str) -> Optional[Dict[str, Any]]:
        """Get fighting style by ID."""
        return self.fighting_styles.get(style_id)
    
    def get_combat_unit(self, era: str, unit_type: str) -> Optional[Dict[str, Any]]:
        """Get combat unit by era and type."""
        key = f"{era}_{unit_type}"
        return self.combat_units.get(key)
    
    def list_fighting_styles(self, filter_by: Optional[Dict[str, Any]] = None) -> List[str]:
        """List all fighting style IDs, optionally filtered."""
        if not filter_by:
            return list(self.fighting_styles.keys())
        
        results = []
        for style_id, style in self.fighting_styles.items():
            match = True
            for key, value in filter_by.items():
                if key in style:
                    if isinstance(style[key], list):
                        if value not in style[key]:
                            match = False
                            break
                    elif style[key] != value:
                        match = False
                        break
            if match:
                results.append(style_id)
        return results
    
    def list_combat_units(self, era: Optional[str] = None) -> List[str]:
        """List all combat unit IDs, optionally filtered by era."""
        if not era:
            return list(self.combat_units.keys())
        
        return [uid for uid, unit in self.combat_units.items() 
                if unit.get('era', '').lower() == era.lower()]
    
    def search_by_tags(self, tags: List[str], result_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search by tags.
        
        Args:
            tags: List of tags to search for
            result_type: Filter by 'fighting_style' or 'combat_unit'
            
        Returns:
            List of matching results
        """
        tag_set = set(t.lower() for t in tags)
        matches = []
        
        for key, data in self.index.items():
            if result_type and data['type'] != result_type:
                continue
            
            score = len(tag_set & data['keywords'])
            if score > 0:
                matches.append({
                    'type': data['type'],
                    'id': data['id'],
                    'score': score,
                    'data': data['data']
                })
        
        matches.sort(key=lambda x: x['score'], reverse=True)
        return matches
    
    def get_move_by_name(self, style_id: str, move_name: str) -> Optional[Dict[str, Any]]:
        """Get specific move from a fighting style."""
        style = self.fighting_styles.get(style_id)
        if not style or 'move_set' not in style:
            return None
        
        for move in style['move_set']:
            if move.get('name', '').lower() == move_name.lower():
                return move
        return None
    
    def get_animation_cycle(
        self,
        era: str,
        unit_type: str,
        cycle_type: str,
        cycle_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get specific animation cycle from combat unit."""
        unit = self.get_combat_unit(era, unit_type)
        if not unit or 'animation_cycles' not in unit:
            return None
        
        cycles = unit['animation_cycles'].get(cycle_type, [])
        for cycle in cycles:
            if cycle.get('id') == cycle_id:
                return cycle
        return None
