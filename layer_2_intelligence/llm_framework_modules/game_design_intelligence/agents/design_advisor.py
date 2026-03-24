"""Game Design Advisor Agent - Fully implemented."""

from typing import Dict, Any, Optional
from ..core.knowledge_base import GameDesignKnowledgeBase


class GameDesignAdvisor:
    """
    Recommends game mechanics, core loops, and system architectures.
    Based on established frameworks (Salen & Zimmerman, Jesper Juul).
    """
    
    def __init__(self, knowledge_base: GameDesignKnowledgeBase, llm_provider: str, model: str):
        self.kb = knowledge_base
        self.llm_provider = llm_provider
        self.model = model
    
    def recommend_mechanics(
        self,
        concept: str,
        target_audience: str,
        constraints: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Recommend core game mechanics based on concept and constraints.
        
        Args:
            concept: Game concept description
            target_audience: Target player demographic
            constraints: Development constraints
            
        Returns:
            Recommended mechanics, loops, and design principles
        """
        # Parse genre from concept
        genre = self._infer_genre(concept)
        
        # Get relevant design principles from knowledge base
        principles = self.kb.query(f"{genre} game design mechanics")
        
        # Build core loop based on genre
        core_loop = self._generate_core_loop(genre)
        
        # Recommend agency vs structure balance
        player_agency = self._calculate_agency_score(genre, target_audience)
        emergence_potential = self._calculate_emergence_score(genre)
        
        # Get procedural vs handcrafted ratio
        procedural_ratio = self._recommend_procedural_ratio(genre, constraints)
        
        return {
            'genre': genre,
            'core_loop': core_loop,
            'player_agency': player_agency,
            'emergence_potential': emergence_potential,
            'procedural_ratio': procedural_ratio,
            'design_principles': principles['results'][:3] if principles['results'] else [],
            'recommended_mechanics': self._get_genre_mechanics(genre),
            'narrative_structure': self._recommend_narrative_structure(genre),
            'difficulty_curve': self._recommend_difficulty_curve(target_audience)
        }
    
    def _infer_genre(self, concept: str) -> str:
        """Infer primary genre from concept."""
        concept_lower = concept.lower()
        
        genre_keywords = {
            'platformer': ['platform', 'jump', 'mario', 'sonic'],
            'roguelike': ['roguelike', 'rogue', 'procedural', 'permadeath'],
            'metroidvania': ['metroidvania', 'exploration', 'backtrack'],
            'rpg': ['rpg', 'role-playing', 'leveling', 'character'],
            'action': ['action', 'combat', 'fight'],
            'puzzle': ['puzzle', 'logic', 'brain'],
            'shooter': ['shooter', 'gun', 'shoot'],
            'mmo': ['mmo', 'multiplayer', 'online', 'persistent']
        }
        
        for genre, keywords in genre_keywords.items():
            if any(kw in concept_lower for kw in keywords):
                return genre
        
        return 'action'  # Default
    
    def _generate_core_loop(self, genre: str) -> list[str]:
        """Generate core gameplay loop for genre."""
        loops = {
            'platformer': ['move', 'jump', 'avoid_obstacles', 'reach_goal'],
            'roguelike': ['explore', 'combat', 'loot', 'upgrade', 'die', 'restart'],
            'metroidvania': ['explore', 'encounter_barrier', 'find_upgrade', 'backtrack', 'access_new_area'],
            'rpg': ['explore', 'quest', 'combat', 'level_up', 'equip', 'progress_story'],
            'action': ['engage_enemy', 'attack', 'dodge', 'defeat', 'proceed'],
            'puzzle': ['observe', 'analyze', 'attempt_solution', 'iterate', 'solve'],
            'shooter': ['aim', 'shoot', 'take_cover', 'reload', 'advance'],
            'mmo': ['quest', 'group_up', 'raid', 'loot', 'trade', 'socialize']
        }
        
        return loops.get(genre, ['explore', 'interact', 'progress'])
    
    def _calculate_agency_score(self, genre: str, audience: str) -> float:
        """Calculate recommended player agency score (0-1)."""
        base_scores = {
            'platformer': 0.6,
            'roguelike': 0.9,
            'metroidvania': 0.8,
            'rpg': 0.7,
            'action': 0.7,
            'puzzle': 0.9,
            'shooter': 0.6,
            'mmo': 0.8
        }
        
        score = base_scores.get(genre, 0.7)
        
        # Adjust for audience
        if 'hardcore' in audience.lower():
            score += 0.1
        elif 'casual' in audience.lower():
            score -= 0.1
        
        return min(1.0, max(0.0, score))
    
    def _calculate_emergence_score(self, genre: str) -> float:
        """Calculate emergence potential score (0-1)."""
        emergence_scores = {
            'platformer': 0.4,
            'roguelike': 0.9,
            'metroidvania': 0.7,
            'rpg': 0.6,
            'action': 0.5,
            'puzzle': 0.8,
            'shooter': 0.5,
            'mmo': 0.9
        }
        
        return emergence_scores.get(genre, 0.5)
    
    def _recommend_procedural_ratio(self, genre: str, constraints: Dict[str, Any]) -> float:
        """Recommend procedural vs handcrafted content ratio."""
        base_ratios = {
            'platformer': 0.2,
            'roguelike': 0.9,
            'metroidvania': 0.3,
            'rpg': 0.4,
            'action': 0.3,
            'puzzle': 0.7,
            'shooter': 0.3,
            'mmo': 0.6
        }
        
        ratio = base_ratios.get(genre, 0.5)
        
        # Adjust for team size
        team_size = constraints.get('team_size', 5)
        if isinstance(team_size, str):
            # Convert string to approximate number
            size_map = {'small': 2, 'medium': 5, 'large': 10}
            team_size = size_map.get(team_size.lower(), 5)
        
        if team_size < 3:
            ratio += 0.2  # Small team = more procedural
        
        return min(0.95, ratio)
    
    def _get_genre_mechanics(self, genre: str) -> list[str]:
        """Get recommended mechanics for genre."""
        mechanics = {
            'platformer': ['jump', 'double_jump', 'dash', 'wall_jump', 'collectibles'],
            'roguelike': ['permadeath', 'procedural_levels', 'random_loot', 'turn_based'],
            'metroidvania': ['ability_gates', 'backtracking', 'map_system', 'upgrades'],
            'rpg': ['leveling', 'skill_trees', 'inventory', 'quests', 'dialogue_trees'],
            'action': ['combo_system', 'dodge_roll', 'parry', 'special_attacks'],
            'puzzle': ['logic_puzzles', 'pattern_recognition', 'spatial_reasoning'],
            'shooter': ['aim', 'reload', 'cover_system', 'weapon_variety'],
            'mmo': ['guilds', 'raids', 'pvp', 'economy', 'crafting']
        }
        
        return mechanics.get(genre, ['basic_movement', 'interaction'])
    
    def _recommend_narrative_structure(self, genre: str) -> str:
        """Recommend narrative structure for genre."""
        structures = {
            'platformer': 'linear',
            'roguelike': 'emergent',
            'metroidvania': 'environmental',
            'rpg': 'branching',
            'action': 'linear',
            'puzzle': 'environmental',
            'shooter': 'linear',
            'mmo': 'emergent'
        }
        
        return structures.get(genre, 'linear')
    
    def _recommend_difficulty_curve(self, audience: str) -> str:
        """Recommend difficulty curve approach."""
        if 'hardcore' in audience.lower():
            return 'steep_curve'
        elif 'casual' in audience.lower():
            return 'gentle_curve'
        else:
            return 'adaptive_curve'
