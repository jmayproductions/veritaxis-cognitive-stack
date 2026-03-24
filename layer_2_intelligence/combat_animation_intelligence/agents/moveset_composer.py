"""Moveset Composer - creates balanced fighting game movesets."""

from typing import Dict, List, Any, Optional


class MovesetComposer:
    """Creates balanced fighting game movesets with frame data."""
    
    def __init__(self, knowledge_base):
        self.kb = knowledge_base
    
    def compose_moveset(
        self,
        base_style: Optional[Dict[str, Any]],
        archetype: str,
        special_moves: List[str]
    ) -> Dict[str, Any]:
        """Compose complete moveset."""
        if not base_style:
            return self._generate_basic_moveset(archetype, special_moves)
        
        # Extract moves from base style
        moves = []
        if 'move_set' in base_style and base_style['move_set']:
            moves = base_style['move_set'][:8]  # Take first 8 moves as normals
        
        return {
            'archetype': archetype,
            'moves': moves,
            'special_moves': special_moves,
            'combo_routes': self._generate_combo_routes(moves, archetype),
            'balance': self._calculate_balance(moves, archetype)
        }
    
    def _generate_basic_moveset(
        self,
        archetype: str,
        special_moves: List[str]
    ) -> Dict[str, Any]:
        """Generate basic moveset when no base style."""
        # Archetype-based frame data
        frames = {
            'rushdown': {'startup': 4, 'recovery': 6},
            'zoner': {'startup': 8, 'recovery': 12},
            'grappler': {'startup': 6, 'recovery': 10},
            'balanced': {'startup': 6, 'recovery': 8}
        }
        
        base_frames = frames.get(archetype, frames['balanced'])
        
        moves = [
            {'name': 'jab', 'frames': 6, 'anticipation': 1, 'impact': 1, 'recovery': 2},
            {'name': 'strong', 'frames': 10, 'anticipation': 2, 'impact': 2, 'recovery': 4},
            {'name': 'sweep', 'frames': 12, 'anticipation': 3, 'impact': 2, 'recovery': 5}
        ]
        
        return {
            'archetype': archetype,
            'moves': moves,
            'special_moves': special_moves,
            'generated': True
        }
    
    def _generate_combo_routes(
        self,
        moves: List[Dict[str, Any]],
        archetype: str
    ) -> List[List[str]]:
        """Generate valid combo sequences."""
        if not moves:
            return []
        
        # Quick moves can combo into slower moves
        combos = []
        for i, move in enumerate(moves):
            if move.get('recovery', 10) <= 4:  # Quick recovery
                for next_move in moves[i+1:]:
                    combos.append([move.get('name', ''), next_move.get('name', '')])
        
        return combos[:5]  # Return top 5 combos
    
    def _calculate_balance(
        self,
        moves: List[Dict[str, Any]],
        archetype: str
    ) -> Dict[str, float]:
        """Calculate balance metrics."""
        if not moves:
            return {'risk_reward': 0.5, 'versatility': 0.5}
        
        avg_startup = sum(m.get('anticipation', 0) for m in moves) / len(moves)
        avg_recovery = sum(m.get('recovery', 0) for m in moves) / len(moves)
        
        return {
            'risk_reward': min(1.0, avg_recovery / (avg_startup + 1)),
            'versatility': min(1.0, len(moves) / 10.0)
        }
    
    def validate_balance(
        self,
        moveset: Dict[str, Any],
        criteria: List[str]
    ) -> Dict[str, Any]:
        """Validate moveset balance."""
        report = {'passed': [], 'failed': [], 'warnings': []}
        
        moves = moveset.get('moves', [])
        if not moves:
            report['failed'].append('No moves in moveset')
            return report
        
        # Check startup fairness
        if 'startup_fairness' in criteria:
            startups = [m.get('anticipation', 0) for m in moves]
            if max(startups) - min(startups) > 10:
                report['warnings'].append('Large startup frame variance')
            else:
                report['passed'].append('startup_fairness')
        
        # Check recovery balance
        if 'recovery_balance' in criteria:
            recoveries = [m.get('recovery', 0) for m in moves]
            avg_recovery = sum(recoveries) / len(recoveries)
            if avg_recovery < 3 or avg_recovery > 15:
                report['warnings'].append(f'Average recovery {avg_recovery:.1f} frames out of range')
            else:
                report['passed'].append('recovery_balance')
        
        return report
