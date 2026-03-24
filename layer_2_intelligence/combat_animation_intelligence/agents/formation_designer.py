"""Formation Designer - designs military formations and tactics."""

from typing import Dict, List, Any, Optional


class CombatFormationDesigner:
    """Designs historical unit formations and tactical AI."""
    
    def __init__(self, knowledge_base):
        self.kb = knowledge_base
    
    def design_formation(
        self,
        era: str,
        units: List[str],
        count: int,
        terrain: str = "flat"
    ) -> Dict[str, Any]:
        """Design military formation."""
        # Get unit data
        unit_formations = []
        for unit_type in units:
            unit = self.kb.get_combat_unit(era, unit_type)
            if unit and 'formations' in unit:
                unit_formations.extend(unit['formations'])
        
        # Determine best formation
        if 'shieldwall' in unit_formations:
            formation_type = 'shieldwall'
        elif 'line' in unit_formations:
            formation_type = 'line'
        else:
            formation_type = 'loose_formation'
        
        return {
            'type': formation_type,
            'era': era,
            'units': units,
            'count': count,
            'terrain': terrain,
            'tactics': self._get_tactics(formation_type),
            'weak_against': self._get_counters(formation_type),
            'spacing': self._calculate_spacing(formation_type)
        }
    
    def _get_tactics(self, formation_type: str) -> List[str]:
        """Get recommended tactics for formation."""
        tactics = {
            'shieldwall': ['hold_position', 'advance_slowly', 'anchor_center'],
            'line': ['disciplined_advance', 'maintain_cohesion'],
            'wedge': ['breakthrough_charge', 'split_enemy_line'],
            'skirmish': ['hit_and_run', 'harass_flanks', 'retreat_when_charged'],
            'loose_formation': ['flexibility', 'quick_maneuvers']
        }
        return tactics.get(formation_type, ['standard_tactics'])
    
    def _get_counters(self, formation_type: str) -> List[str]:
        """Get formations that counter this one."""
        counters = {
            'shieldwall': ['cavalry_charge', 'flanking_maneuver', 'archer_volley'],
            'line': ['cavalry_charge', 'wedge_formation'],
            'wedge': ['envelopment', 'archer_focus_fire'],
            'skirmish': ['cavalry_pursuit', 'disciplined_advance']
        }
        return counters.get(formation_type, ['unknown'])
    
    def _calculate_spacing(self, formation_type: str) -> float:
        """Calculate unit spacing in meters."""
        spacing = {
            'shieldwall': 0.8,
            'line': 1.0,
            'wedge': 1.2,
            'skirmish': 3.0,
            'loose_formation': 2.0
        }
        return spacing.get(formation_type, 1.5)
