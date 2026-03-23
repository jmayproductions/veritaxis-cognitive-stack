"""
Heresy Control Simulator

Models state orthodoxy enforcement and sectarian suppression dynamics.
"""

from typing import List, Dict
from ..schemas import (
    HeresyControl, HeresyThreatLevel, OrthodoxyConsolidation,
    PhilosophicalSchool, SectarianMovement
)


class HeresyControlSimulator:
    """
    Simulates state responses to heterodox movements.
    
    Based on Weber's Ch. 12: Persecution of Heresies in China
    """
    
    def __init__(self):
        self.name = "HeresyControlSimulator"
        
    def assess_sect_threat(self,
                          charismatic_leader: bool,
                          organized_outside_state: bool,
                          promises_salvation: bool,
                          popular_traction: bool,
                          magical_practices: bool = True) -> HeresyControl:
        """
        Assess sectarian threat level using Chinese imperial logic.
        
        Args:
            charismatic_leader: Has prophetic/charismatic authority
            organized_outside_state: Independent organization
            promises_salvation: Offers spiritual salvation
            popular_traction: Gaining mass following
            magical_practices: Uses magic/ritual
            
        Returns:
            HeresyControl model with threat assessment
        """
        # Calculate threat score
        threat_score = 0
        if charismatic_leader:
            threat_score += 3  # Prophets are political time bombs
        if organized_outside_state:
            threat_score += 3  # Independent organization = rival authority
        if promises_salvation:
            threat_score += 2  # Competes with state ritual
        if popular_traction:
            threat_score += 4  # Mass mobilization capacity
        if not magical_practices:
            threat_score += 1  # Ethical doctrine harder to co-opt
        
        # Determine threat level and action
        if threat_score >= 10:
            threat_level = HeresyThreatLevel.ZERO
            action = "executed"
            rationale = "Extreme threat to social order and state authority"
        elif threat_score >= 7:
            threat_level = HeresyThreatLevel.LOW
            action = "suppressed"
            rationale = "Political mobilization risk - preemptive suppression required"
        elif threat_score >= 4:
            threat_level = HeresyThreatLevel.MODERATE
            action = "watched"
            rationale = "Potential threat - surveillance and containment"
        elif threat_score >= 2:
            threat_level = HeresyThreatLevel.HIGH
            action = "tolerated"
            rationale = "Low political risk - cultural tolerance acceptable"
        else:
            threat_level = HeresyThreatLevel.FULL
            action = "integrated"
            rationale = "Can be incorporated into state ritual system"
        
        sect_name = self._generate_sect_name(charismatic_leader, promises_salvation)
        
        return HeresyControl(
            sect_name=sect_name,
            threat_level=threat_level,
            charismatic_leader=charismatic_leader,
            organized_outside_state=organized_outside_state,
            promises_salvation=promises_salvation,
            popular_traction=popular_traction,
            state_action=action,
            suppression_rationale=rationale
        )
    
    def _generate_sect_name(self, charismatic: bool, salvation: bool) -> str:
        """Generate representative sect name"""
        if charismatic and salvation:
            return "White Lotus-style Millenarian Sect"
        elif charismatic:
            return "Charismatic Prophet Movement"
        elif salvation:
            return "Salvation-oriented Sect"
        else:
            return "Ritual/Philosophical Society"
    
    def model_orthodoxy_consolidation(self,
                                     competing_schools: List[Dict[str, any]],
                                     imperial_strength: float) -> OrthodoxyConsolidation:
        """
        Model how Confucian orthodoxy emerges from philosophical competition.
        
        Args:
            competing_schools: List of rival philosophies
            imperial_strength: State power (0-100)
            
        Returns:
            OrthodoxyConsolidation model
        """
        schools = []
        for school_data in competing_schools:
            # Assess compatibility with bureaucratic state
            compatibility = self._assess_state_compatibility(school_data)
            
            # Determine status
            if compatibility > 70:
                status = "assimilated"
            elif compatibility > 40:
                status = "heterodox"
            elif imperial_strength > 60:
                status = "suppressed"
            else:
                status = "heterodox"
            
            schools.append(PhilosophicalSchool(
                name=school_data['name'],
                stance=school_data['stance'],
                compatibility_with_state=compatibility,
                status=status
            ))
        
        # Crisis response logic
        if imperial_strength < 50:
            crisis_response = "Ideological competition intensifies; Confucians defensively reassert doctrine"
        else:
            crisis_response = "Confucian orthodoxy suppresses rivals via censorship and book burning"
        
        return OrthodoxyConsolidation(
            dominant_school="Confucianism",
            competing_schools=schools,
            bureaucratic_anchoring=imperial_strength > 50,
            ritual_legitimation=True,
            examination_system=imperial_strength > 60,
            textual_canon=["Analects", "Mencius", "Shih Ching", "Book of Rites"],
            crisis_response=crisis_response
        )
    
    def _assess_state_compatibility(self, school: Dict[str, any]) -> float:
        """Assess how compatible a philosophy is with bureaucratic state"""
        stance = school['stance'].lower()
        
        # Pro-state factors
        score = 50.0
        if 'ritual' in stance or 'propriety' in stance:
            score += 20
        if 'hierarchy' in stance or 'order' in stance:
            score += 15
        if 'education' in stance or 'literacy' in stance:
            score += 10
        
        # Anti-state factors
        if 'fatalism' in stance or 'anarchi' in stance:
            score -= 40
        if 'egalitarian' in stance and 'radical' in stance:
            score -= 30
        if 'emotion' in stance or 'mysticism' in stance:
            score -= 20
        if 'anti-education' in stance:
            score -= 35
        
        return max(0, min(100, score))
    
    def simulate_tai_ping_rebellion(self) -> SectarianMovement:
        """
        Model the T'ai P'ing Rebellion (1850-1864) - most systematic anti-Confucian insurgency.
        
        Returns:
            SectarianMovement model
        """
        return SectarianMovement(
            name="T'ai P'ing Rebellion",
            period="1850-1864",
            founder="Hung Hsiu-ch'uan (Heavenly King)",
            ideology_sources=[
                "Protestant Christianity (Bible)",
                "Confucian classics (reinterpreted)",
                "Taoist mysticism",
                "Islamic iconoclasm"
            ],
            anti_confucian=True,
            iconoclastic=True,
            ascetic_rules=[
                "No opium",
                "No alcohol",
                "No tobacco",
                "No foot-binding",
                "No prostitution (capital punishment)",
                "No idol worship",
                "Strict gender segregation"
            ],
            political_ambition=True,
            military_capacity=True,
            outcome="suppressed"
        )
    
    def compare_heresy_control(self) -> Dict[str, any]:
        """
        Compare Chinese vs Western heresy control logic.
        
        Returns:
            Comparative analysis
        """
        return {
            'chinese_logic': {
                'basis': 'Social order disruption',
                'target': 'Political mobilization capacity',
                'tolerance': 'High for belief content, low for organization',
                'method': 'Preemptive civil suppression',
                'goal': 'Stability maintenance'
            },
            'western_logic': {
                'basis': 'Doctrinal error',
                'target': 'Theological deviation',
                'tolerance': 'Low for heterodox belief',
                'method': 'Inquisitional investigation',
                'goal': 'Spiritual purification'
            },
            'key_difference': 'China suppresses behavior; West suppresses belief'
        }
    
    def model_white_lotus_suppression(self) -> HeresyControl:
        """Model historical White Lotus sect suppression"""
        return self.assess_sect_threat(
            charismatic_leader=True,
            organized_outside_state=True,
            promises_salvation=True,
            popular_traction=True,
            magical_practices=True
        )
    
    def assess_tolerance_threshold(self,
                                   ritual_oriented: bool,
                                   avoids_charisma: bool,
                                   elite_only: bool) -> str:
        """
        Determine if sect crosses tolerance threshold.
        
        Args:
            ritual_oriented: Focuses on ritual vs doctrine
            avoids_charisma: No prophetic leaders
            elite_only: Limited to educated class
            
        Returns:
            State response prediction
        """
        if ritual_oriented and avoids_charisma:
            if elite_only:
                return "Full tolerance - may receive state recognition in limited capacity"
            else:
                return "High tolerance - allowed with surveillance"
        elif not avoids_charisma:
            if not ritual_oriented:
                return "Zero tolerance - execution or exile"
            else:
                return "Low tolerance - suppression likely"
        else:
            return "Moderate tolerance - watched but not actively suppressed"
