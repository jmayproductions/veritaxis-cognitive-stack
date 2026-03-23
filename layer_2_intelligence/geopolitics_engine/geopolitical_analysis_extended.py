"""
Geopolitical Analysis System - Additional Methods and Example Usage

This file contains the remaining helper methods and comprehensive example usage
for the GeopoliticalAnalysisSystem class.
"""

from geopolitical_analysis import *


class GeopoliticalAnalysisSystemExtended(GeopoliticalAnalysisSystem):
    """Extended methods for the Geopolitical Analysis System"""
    
    def _calculate_shared_threats(self,
                                nation_a: NationStateProfile,
                                nation_b: NationStateProfile,
                                context: Dict[str, Any]) -> float:
        """Calculate shared threat perception between nations"""
        # Check for common historical grievances
        shared_grievances = set(nation_a.historical_grievances) & set(nation_b.historical_grievances)
        grievance_alignment = len(shared_grievances) / max(len(nation_a.historical_grievances), len(nation_b.historical_grievances)) if nation_a.historical_grievances and nation_b.historical_grievances else 0.0
        
        # Geographic proximity threats (simulated)
        geographic_threat_sharing = context.get('geographic_proximity', 0.5)
        
        # Current crisis context
        crisis_alignment = context.get('crisis_threat_alignment', 0.5)
        
        shared_threats = (grievance_alignment * 0.4 + geographic_threat_sharing * 0.3 + crisis_alignment * 0.3)
        
        return min(1.0, max(0.0, shared_threats))
    
    def _calculate_historical_compatibility(self,
                                          nation_a: NationStateProfile,
                                          nation_b: NationStateProfile) -> float:
        """Calculate historical relationship compatibility"""
        # Check if nations have historical grievances against each other
        a_grievance_against_b = nation_b.name in nation_a.historical_grievances or nation_b.nation_id in nation_a.historical_grievances
        b_grievance_against_a = nation_a.name in nation_b.historical_grievances or nation_a.nation_id in nation_b.historical_grievances
        
        if a_grievance_against_b or b_grievance_against_a:
            return 0.2  # Historical animosity
        
        # Check for positive historical connections (alliance preferences)
        a_prefers_b = nation_b.name in nation_a.alliance_preferences or nation_b.nation_id in nation_a.alliance_preferences
        b_prefers_a = nation_a.name in nation_b.alliance_preferences or nation_a.nation_id in nation_b.alliance_preferences
        
        if a_prefers_b and b_prefers_a:
            return 0.9  # Mutual historical alliance
        elif a_prefers_b or b_prefers_a:
            return 0.7  # One-sided preference
        
        return 0.5  # Neutral historical relationship
    
    def _calculate_military_synergy(self,
                                  nation_a: NationStateProfile,
                                  nation_b: NationStateProfile) -> float:
        """Calculate military capability complementarity"""
        # Compare military capabilities
        synergy_score = 0.0
        capability_count = 0
        
        for capability in ['conventional', 'nuclear', 'cyber', 'space']:
            if capability in nation_a.military_capabilities and capability in nation_b.military_capabilities:
                a_strength = nation_a.military_capabilities[capability]
                b_strength = nation_b.military_capabilities[capability]
                
                # Complementarity bonus if one is strong where the other is weak
                if (a_strength > 0.7 and b_strength < 0.4) or (b_strength > 0.7 and a_strength < 0.4):
                    synergy_score += 0.8
                # Mutual strength bonus
                elif a_strength > 0.6 and b_strength > 0.6:
                    synergy_score += 0.9
                # Average strength
                else:
                    synergy_score += (a_strength + b_strength) / 2
                    
                capability_count += 1
        
        return synergy_score / capability_count if capability_count > 0 else 0.5
    
    def _determine_alliance_types(self,
                                alliance_potential: float,
                                cultural_alignment: float,
                                economic_ties: float,
                                military_synergy: float) -> List[str]:
        """Determine recommended alliance types based on compatibility metrics"""
        alliance_types = []
        
        if alliance_potential > 0.8:
            alliance_types.append("Comprehensive Strategic Partnership")
        
        if military_synergy > 0.7:
            alliance_types.append("Defense Cooperation Agreement")
            
        if economic_ties > 0.7:
            alliance_types.append("Economic Partnership")
            
        if cultural_alignment > 0.8:
            alliance_types.append("Cultural Exchange Alliance")
            
        if alliance_potential > 0.6:
            alliance_types.append("Limited Cooperation Framework")
        
        if not alliance_types:
            alliance_types.append("Minimal Engagement Protocol")
            
        return alliance_types
    
    def _calculate_alliance_stability_factors(self,
                                            nation_a: NationStateProfile,
                                            nation_b: NationStateProfile,
                                            alliance_potential: float) -> Dict[str, Any]:
        """Calculate factors affecting alliance stability"""
        stability_factors = {
            'overall_stability': alliance_potential,
            'risk_factors': [],
            'stabilizing_factors': [],
            'predicted_duration': 'unknown'
        }
        
        # Risk factors
        if len(set(nation_a.historical_grievances) & set(nation_b.historical_grievances)) == 0:
            stability_factors['risk_factors'].append("No shared threat perception")
            
        if abs(nation_a.military_capabilities.get('conventional', 0) - nation_b.military_capabilities.get('conventional', 0)) > 0.5:
            stability_factors['risk_factors'].append("Significant military power imbalance")
            
        # Stabilizing factors
        if nation_a.cultural_frame == nation_b.cultural_frame:
            stability_factors['stabilizing_factors'].append("Shared cultural framework")
            
        economic_interdependence = max(
            nation_a.economic_dependencies.get(nation_b.nation_id, 0),
            nation_b.economic_dependencies.get(nation_a.nation_id, 0)
        )
        if economic_interdependence > 0.6:
            stability_factors['stabilizing_factors'].append("High economic interdependence")
            
        # Predict duration
        if alliance_potential > 0.8 and len(stability_factors['risk_factors']) <= 1:
            stability_factors['predicted_duration'] = 'long_term'
        elif alliance_potential > 0.6:
            stability_factors['predicted_duration'] = 'medium_term'
        else:
            stability_factors['predicted_duration'] = 'short_term'
            
        return stability_factors
    
    def _calculate_crisis_response_profile(self,
                                         nation: NationStateProfile,
                                         crisis_type: CrisisType,
                                         context: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate how a nation responds to a crisis"""
        response_profile = {
            'response_speed': 0.5,
            'response_intensity': 0.5,
            'cooperation_willingness': 0.5,
            'unilateral_action_likelihood': 0.5,
            'primary_concerns': [],
            'preferred_channels': []
        }
        
        # Cultural frame influences response style
        if nation.cultural_frame == CulturalFrame.CONFUCIAN_HIERARCHY:
            response_profile['response_speed'] = 0.3  # Deliberate response
            response_profile['cooperation_willingness'] = 0.8  # Prefers multilateral
            
        elif nation.cultural_frame == CulturalFrame.EURO_LIBERAL_HUMANISM:
            response_profile['response_speed'] = 0.6
            response_profile['cooperation_willingness'] = 0.9  # Strong multilateral preference
            
        elif nation.cultural_frame == CulturalFrame.ISLAMIC_IDENTITY:
            response_profile['response_speed'] = 0.7
            response_profile['unilateral_action_likelihood'] = 0.6  # More autonomous
            
        # Crisis type modifiers
        if crisis_type == CrisisType.WAR:
            response_profile['response_intensity'] = 0.9
            response_profile['response_speed'] = 0.8
            response_profile['primary_concerns'].extend(['security', 'sovereignty'])
            
        elif crisis_type == CrisisType.PANDEMIC:
            response_profile['cooperation_willingness'] = 0.7
            response_profile['primary_concerns'].extend(['public_health', 'economic_stability'])
            
        elif crisis_type == CrisisType.CYBER_ATTACK:
            response_profile['unilateral_action_likelihood'] = 0.8
            response_profile['primary_concerns'].extend(['cybersecurity', 'attribution'])
            
        # Determine preferred channels
        for channel, preference in nation.preferred_media_channels.items():
            if preference > 0.6:
                response_profile['preferred_channels'].append(channel)
                
        return response_profile
    
    def _simulate_actor_crisis_response(self,
                                      actor: DiplomaticActor,
                                      crisis_type: CrisisType,
                                      nation_response: Dict[str, Any],
                                      context: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate individual diplomatic actor response to crisis"""
        actor_response = {
            'response_message': "",
            'platforms_used': [],
            'emotional_tone': 0.0,
            'coordination_level': 0.5,
            'effectiveness_score': 0.0
        }
        
        # Determine emotional tone based on triggers
        emotional_intensity = 0.5
        for trigger, sensitivity in actor.emotional_triggers.items():
            if trigger in str(crisis_type.value) or trigger in str(context):
                emotional_intensity = max(emotional_intensity, sensitivity)
                
        actor_response['emotional_tone'] = emotional_intensity
        
        # Platform selection based on preferences and crisis urgency
        crisis_urgency = nation_response.get('response_speed', 0.5)
        for platform, preference in actor.platform_preferences.items():
            if preference * crisis_urgency > 0.5:
                actor_response['platforms_used'].append(platform)
                
        # Communication style affects coordination
        diplomatic_style = actor.communication_style.get('diplomatic', 0.5)
        actor_response['coordination_level'] = diplomatic_style * 0.8 + 0.2
        
        # Calculate effectiveness
        actor_response['effectiveness_score'] = (
            diplomatic_style * 0.4 +
            actor_response['coordination_level'] * 0.3 +
            (1.0 - abs(emotional_intensity - 0.5)) * 0.3  # Moderate emotion most effective
        )
        
        # Generate response message template
        if crisis_type == CrisisType.WAR:
            actor_response['response_message'] = f"Diplomatic response to conflict emphasizing {nation_response.get('primary_concerns', ['peace'])[0]}"
        elif crisis_type == CrisisType.PANDEMIC:
            actor_response['response_message'] = f"Health crisis coordination focusing on {nation_response.get('primary_concerns', ['cooperation'])[0]}"
        else:
            actor_response['response_message'] = f"Crisis response addressing {crisis_type.value}"
            
        return actor_response
    
    def _calculate_crisis_cascade_effects(self,
                                        nation_responses: Dict[str, Dict],
                                        actor_responses: Dict[str, Dict],
                                        context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Calculate cascade effects of crisis responses"""
        cascade_effects = []
        
        # Coordination cascade
        coordination_levels = [resp.get('coordination_level', 0.5) for resp in actor_responses.values()]
        avg_coordination = sum(coordination_levels) / len(coordination_levels) if coordination_levels else 0.5
        
        if avg_coordination > 0.7:
            cascade_effects.append({
                'type': 'positive_coordination_cascade',
                'description': 'High diplomatic coordination creates stability',
                'impact_score': 0.8
            })
        elif avg_coordination < 0.3:
            cascade_effects.append({
                'type': 'coordination_breakdown',
                'description': 'Poor coordination amplifies crisis',
                'impact_score': -0.6
            })
            
        # Emotional cascade
        emotional_tones = [resp.get('emotional_tone', 0.5) for resp in actor_responses.values()]
        avg_emotion = sum(emotional_tones) / len(emotional_tones) if emotional_tones else 0.5
        
        if avg_emotion > 0.8:
            cascade_effects.append({
                'type': 'emotional_escalation',
                'description': 'High emotional responses escalate tensions',
                'impact_score': -0.7
            })
            
        return cascade_effects
    
    def _calculate_crisis_alliance_impacts(self,
                                         affected_nations: List[str],
                                         nation_responses: Dict[str, Dict],
                                         context: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate impact of crisis on existing and potential alliances"""
        alliance_impacts = {
            'strengthened_alliances': [],
            'weakened_alliances': [],
            'new_alliance_opportunities': [],
            'overall_alliance_system_stability': 0.5
        }
        
        # Check cooperation willingness patterns
        high_cooperation_nations = [
            nation_id for nation_id, response in nation_responses.items()
            if response.get('cooperation_willingness', 0.5) > 0.7
        ]
        
        low_cooperation_nations = [
            nation_id for nation_id, response in nation_responses.items()
            if response.get('cooperation_willingness', 0.5) < 0.3
        ]
        
        # High cooperation nations may form new alliances
        if len(high_cooperation_nations) >= 2:
            alliance_impacts['new_alliance_opportunities'].extend([
                f"Crisis cooperation between {nation_id}" for nation_id in high_cooperation_nations[:3]
            ])
            
        # Low cooperation may strain existing alliances
        for nation_id in low_cooperation_nations:
            if nation_id in self.alliance_matrix:
                for partner_id, strength in self.alliance_matrix[nation_id].items():
                    if strength > 0.6:  # Existing strong alliance
                        alliance_impacts['weakened_alliances'].append(f"Strain between {nation_id} and {partner_id}")
                        
        # Calculate overall stability
        cooperation_average = sum(
            response.get('cooperation_willingness', 0.5) for response in nation_responses.values()
        ) / len(nation_responses) if nation_responses else 0.5
        
        alliance_impacts['overall_alliance_system_stability'] = cooperation_average
        
        return alliance_impacts
    
    def _assess_crisis_stability(self,
                               nation_responses: Dict[str, Dict],
                               cascade_effects: List[Dict],
                               alliance_impacts: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall stability after crisis responses"""
        stability_assessment = {
            'overall_stability': 0.5,
            'stability_factors': [],
            'instability_factors': [],
            'predicted_trajectory': 'stable'
        }
        
        # Calculate base stability from cooperation
        cooperation_levels = [resp.get('cooperation_willingness', 0.5) for resp in nation_responses.values()]
        avg_cooperation = sum(cooperation_levels) / len(cooperation_levels) if cooperation_levels else 0.5
        
        # Factor in cascade effects
        cascade_impact = sum(effect.get('impact_score', 0) for effect in cascade_effects) / len(cascade_effects) if cascade_effects else 0
        
        # Factor in alliance stability
        alliance_stability = alliance_impacts.get('overall_alliance_system_stability', 0.5)
        
        # Calculate overall stability
        stability_assessment['overall_stability'] = (avg_cooperation * 0.4 + alliance_stability * 0.4 + (0.5 + cascade_impact * 0.5) * 0.2)
        
        # Determine factors
        if avg_cooperation > 0.7:
            stability_assessment['stability_factors'].append("High international cooperation")
        if avg_cooperation < 0.3:
            stability_assessment['instability_factors'].append("Low cooperation willingness")
            
        if len(alliance_impacts.get('weakened_alliances', [])) > 2:
            stability_assessment['instability_factors'].append("Multiple alliance strains")
            
        # Predict trajectory
        if stability_assessment['overall_stability'] > 0.7:
            stability_assessment['predicted_trajectory'] = 'stabilizing'
        elif stability_assessment['overall_stability'] < 0.3:
            stability_assessment['predicted_trajectory'] = 'destabilizing'
        else:
            stability_assessment['predicted_trajectory'] = 'stable'
            
        return stability_assessment
    
    def _are_compatible_frames(self, frame_a: CulturalFrame, frame_b: CulturalFrame) -> bool:
        """Check if two cultural frames are generally compatible"""
        compatible_pairs = [
            (CulturalFrame.EURO_LIBERAL_HUMANISM, CulturalFrame.AFRICAN_UBUNTU),
            (CulturalFrame.CONFUCIAN_HIERARCHY, CulturalFrame.ORTHODOX_TRADITION),
            (CulturalFrame.ISLAMIC_IDENTITY, CulturalFrame.AFRICAN_UBUNTU)
        ]
        
        return (frame_a, frame_b) in compatible_pairs or (frame_b, frame_a) in compatible_pairs


if __name__ == "__main__":
    # Comprehensive example usage
    print("Initializing Geopolitical Analysis System...")
    geo_system = GeopoliticalAnalysisSystemExtended()
    
    # Create nation-states
    print("\n=== Creating Nation-States ===")
    
    # Nation A: Democratic state with liberal values
    nation_a_chars = {
        'core_myth': 'Founded on principles of democracy and individual freedom',
        'civic_values': ['democracy', 'individual_rights', 'rule_of_law'],
        'cultural_lexicon': ['freedom', 'democracy', 'human_rights', 'liberty'],
        'trust_nodes': ['journalists', 'academics', 'civil_society'],
        'alliance_preferences': ['democratic_nations', 'western_allies'],
        'economic_dependencies': {},
        'military_capabilities': {
            'conventional': 0.8,
            'nuclear': 0.3,
            'cyber': 0.7,
            'space': 0.6
        },
        'soft_power_assets': ['universities', 'media', 'technology', 'culture']
    }
    
    nation_a = geo_system.create_nation_state(
        "Democratia",
        CulturalFrame.EURO_LIBERAL_HUMANISM,
        nation_a_chars
    )
    
    # Nation B: Authoritarian state with hierarchy emphasis
    nation_b_chars = {
        'core_myth': 'Ancient civilization with strong leadership tradition',
        'civic_values': ['stability', 'harmony', 'collective_prosperity'],
        'cultural_lexicon': ['harmony', 'stability', 'prosperity', 'order'],
        'trust_nodes': ['state_media', 'party_officials', 'traditional_leaders'],
        'alliance_preferences': ['regional_powers', 'authoritarian_states'],
        'economic_dependencies': {nation_a.nation_id: 0.4},  # Some economic dependence
        'military_capabilities': {
            'conventional': 0.9,
            'nuclear': 0.7,
            'cyber': 0.8,
            'space': 0.4
        },
        'soft_power_assets': ['cultural_exports', 'investment', 'infrastructure']
    }
    
    nation_b = geo_system.create_nation_state(
        "Hierarchia",
        CulturalFrame.CONFUCIAN_HIERARCHY,
        nation_b_chars
    )
    
    print(f"Created: {nation_a.name} ({nation_a.cultural_frame.value})")
    print(f"Created: {nation_b.name} ({nation_b.cultural_frame.value})")
    
    # Create diplomatic actors
    print("\n=== Creating Diplomatic Actors ===")
    
    # Diplomat from Nation A
    diplomat_a_profile = {
        'communication_style': {
            'formal': 0.6,
            'informal': 0.7,
            'aggressive': 0.2,
            'diplomatic': 0.9
        },
        'platform_preferences': {
            'twitter': 0.8,
            'telegram': 0.3,
            'youtube': 0.5,
            'official_channels': 0.8
        },
        'emotional_triggers': {
            'human_rights': 0.9,
            'democratic_values': 0.8,
            'trade_disputes': 0.6,
            'territorial_issues': 0.7
        },
        'negotiation_style': {
            'collaborative': 0.8,
            'competitive': 0.4,
            'accommodating': 0.6,
            'compromising': 0.9
        }
    }
    
    diplomat_a = geo_system.create_diplomatic_actor(
        "Ambassador Sarah Johnson",
        ActorType.PUBLIC_DIPLOMAT,
        nation_a.nation_id,
        diplomat_a_profile
    )
    
    # Diplomat from Nation B
    diplomat_b_profile = {
        'communication_style': {
            'formal': 0.9,
            'informal': 0.3,
            'aggressive': 0.6,
            'diplomatic': 0.7
        },
        'platform_preferences': {
            'twitter': 0.4,
            'telegram': 0.7,
            'youtube': 0.6,
            'official_channels': 0.9
        },
        'emotional_triggers': {
            'sovereignty': 0.9,
            'national_honor': 0.8,
            'economic_development': 0.7,
            'territorial_issues': 0.9
        },
        'negotiation_style': {
            'collaborative': 0.5,
            'competitive': 0.8,
            'accommodating': 0.3,
            'compromising': 0.6
        }
    }
    
    diplomat_b = geo_system.create_diplomatic_actor(
        "Minister Li Wei",
        ActorType.MFA,
        nation_b.nation_id,
        diplomat_b_profile
    )
    
    print(f"Created: {diplomat_a.name} ({diplomat_a.actor_type.value})")
    print(f"Created: {diplomat_b.name} ({diplomat_b.actor_type.value})")
    
    # Calculate alliance potential
    print("\n=== Alliance Potential Analysis ===")
    
    context_factors = {
        'geographic_proximity': 0.8,  # Neighbors
        'crisis_threat_alignment': 0.3,  # Different threat perceptions
        'current_tensions': 0.6
    }
    
    alliance_analysis = geo_system.calculate_alliance_potential(
        nation_a.nation_id,
        nation_b.nation_id,
        context_factors
    )
    
    print(f"Alliance Potential: {alliance_analysis['alliance_potential']:.2f}")
    print(f"Cultural Alignment: {alliance_analysis['cultural_alignment']:.2f}")
    print(f"Economic Ties: {alliance_analysis['economic_ties']:.2f}")
    print(f"Historical Compatibility: {alliance_analysis['historical_compatibility']:.2f}")
    print(f"Military Synergy: {alliance_analysis['military_synergy']:.2f}")
    print(f"Recommended Alliance Types:")
    for alliance_type in alliance_analysis['recommended_alliance_types']:
        print(f"  - {alliance_type}")
    
    # Simulate diplomatic crisis
    print("\n=== Crisis Response Simulation ===")
    
    crisis_context = {
        'severity': 0.8,
        'international_attention': 0.9,
        'economic_implications': 0.7,
        'security_implications': 0.6
    }
    
    crisis_simulation = geo_system.simulate_diplomatic_crisis_response(
        "Border skirmish escalates to naval confrontation",
        CrisisType.WAR,
        [nation_a.nation_id, nation_b.nation_id],
        crisis_context
    )
    
    print(f"Crisis: {crisis_simulation['crisis_event']}")
    print(f"Overall Stability: {crisis_simulation['stability_assessment']['overall_stability']:.2f}")
    print(f"Predicted Trajectory: {crisis_simulation['stability_assessment']['predicted_trajectory']}")
    
    print(f"\nNation Responses:")
    for nation_id, response in crisis_simulation['nation_responses'].items():
        nation_name = next(n.name for n in [nation_a, nation_b] if n.nation_id == nation_id)
        print(f"  {nation_name}:")
        print(f"    Response Speed: {response['response_speed']:.2f}")
        print(f"    Cooperation Willingness: {response['cooperation_willingness']:.2f}")
        print(f"    Primary Concerns: {', '.join(response['primary_concerns'])}")
    
    print(f"\nCascade Effects:")
    for effect in crisis_simulation['cascade_effects']:
        print(f"  - {effect['type']}: {effect['description']} (Impact: {effect['impact_score']:.2f})")
    
    print(f"\nAlliance Impacts:")
    alliance_impacts = crisis_simulation['alliance_impacts']
    if alliance_impacts['new_alliance_opportunities']:
        print(f"  New Opportunities: {', '.join(alliance_impacts['new_alliance_opportunities'])}")
    if alliance_impacts['weakened_alliances']:
        print(f"  Weakened Alliances: {', '.join(alliance_impacts['weakened_alliances'])}")
    print(f"  Alliance System Stability: {alliance_impacts['overall_alliance_system_stability']:.2f}")
    
    print(f"\nActor Responses:")
    for actor_id, response in crisis_simulation['actor_responses'].items():
        actor_name = next(a.name for a in [diplomat_a, diplomat_b] if a.actor_id == actor_id)
        print(f"  {actor_name}:")
        print(f"    Platforms Used: {', '.join(response['platforms_used'])}")
        print(f"    Emotional Tone: {response['emotional_tone']:.2f}")
        print(f"    Effectiveness: {response['effectiveness_score']:.2f}")
        print(f"    Message: {response['response_message']}")
    
    print(f"\n=== System Summary ===")
    print(f"Nations Created: {len(geo_system.nation_states)}")
    print(f"Diplomatic Actors: {len(geo_system.diplomatic_actors)}")
    print(f"Operations Logged: {len(geo_system.operation_log)}")
    
    # Display alliance matrix
    print(f"\nAlliance Matrix:")
    for nation_id, alliances in geo_system.alliance_matrix.items():
        nation_name = next(n.name for n in [nation_a, nation_b] if n.nation_id == nation_id)
        print(f"  {nation_name}: {alliances}")