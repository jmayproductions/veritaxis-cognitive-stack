"""Formation Validator - validates historical accuracy of formations."""

from typing import Dict, List, Any, Optional


class FormationValidator:
    """Validates historical accuracy of military formations."""
    
    def __init__(self, knowledge_base):
        self.kb = knowledge_base
    
    def validate_formation(
        self,
        formation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate formation for historical accuracy and tactical feasibility.
        
        Args:
            formation: Formation data to validate
            
        Returns:
            Validation report
        """
        report = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'suggestions': []
        }
        
        era = formation.get('era', '')
        formation_type = formation.get('type', '')
        units = formation.get('units', [])
        
        # Validate era exists
        available_eras = self._get_available_eras()
        if era not in available_eras:
            report['errors'].append(f"Unknown era: {era}")
            report['valid'] = False
        
        # Validate units exist for this era
        for unit_type in units:
            unit_data = self.kb.get_combat_unit(era, unit_type)
            if not unit_data:
                report['warnings'].append(f"Unit '{unit_type}' not found for era '{era}'")
        
        # Validate formation compatibility
        if formation_type and units:
            compatible = self._check_formation_compatibility(formation_type, units, era)
            if not compatible:
                report['warnings'].append(
                    f"Formation '{formation_type}' may not be optimal for these units"
                )
        
        # Tactical suggestions
        if formation_type == 'shieldwall' and 'archer' in units:
            report['suggestions'].append(
                "Consider placing archers behind shieldwall for protected fire support"
            )
        
        return report
    
    def _get_available_eras(self) -> List[str]:
        """Get list of available historical eras."""
        eras = set()
        for unit_id, unit in self.kb.combat_units.items():
            if 'era' in unit:
                eras.add(unit['era'])
        return list(eras)
    
    def _check_formation_compatibility(
        self,
        formation_type: str,
        units: List[str],
        era: str
    ) -> bool:
        """Check if formation is compatible with units."""
        # Get unit data and check if they support this formation
        for unit_type in units:
            unit_data = self.kb.get_combat_unit(era, unit_type)
            if unit_data and 'formations' in unit_data:
                if formation_type in unit_data['formations']:
                    return True
        
        return False
    
    def suggest_counter_formation(
        self,
        enemy_formation: str
    ) -> List[str]:
        """Suggest formations that counter the enemy formation."""
        counters = {
            'shieldwall': ['cavalry_charge', 'flanking_maneuver', 'archer_volley'],
            'line': ['cavalry_charge', 'wedge'],
            'wedge': ['envelopment', 'focus_fire'],
            'skirmish': ['cavalry_pursuit', 'fast_advance'],
            'cavalry_charge': ['pike_square', 'spear_wall']
        }
        
        return counters.get(enemy_formation, ['standard_tactics'])
