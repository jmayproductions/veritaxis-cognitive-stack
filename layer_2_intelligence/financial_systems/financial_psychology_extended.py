"""
Financial Psychology System - Extended Methods and Example Usage

This file contains the remaining helper methods and comprehensive example usage
for the FinancialPsychologySystem class with market manipulation and economic warfare.
"""

from financial_psychology import *


class FinancialPsychologySystemExtended(FinancialPsychologySystem):
    """Extended methods for the Financial Psychology System"""
    
    def create_economic_warfare_target(self,
                                     target_name: str,
                                     target_type: str,
                                     vulnerability_data: Dict[str, Any]) -> EconomicWarfareTarget:
        """Create economic warfare target profile"""
        target_id = self._generate_target_id(target_name)
        
        economic_vulnerabilities = vulnerability_data.get('economic_vulnerabilities', {
            'currency_dependency': 0.7,
            'resource_reliance': 0.6,
            'financial_sector_concentration': 0.5,
            'trade_dependency': 0.8
        })
        
        financial_dependencies = vulnerability_data.get('financial_dependencies', {
            'foreign_investment': 0.6,
            'debt_obligations': 0.4,
            'payment_systems': 0.7,
            'commodity_imports': 0.5
        })
        
        systemic_importance = vulnerability_data.get('systemic_importance', 0.5)
        network_centrality = vulnerability_data.get('network_centrality', 0.5)
        regulatory_strength = vulnerability_data.get('regulatory_strength', 0.6)
        counter_intelligence = vulnerability_data.get('counter_intelligence', 0.5)
        economic_resilience = vulnerability_data.get('economic_resilience', 0.5)
        
        target = EconomicWarfareTarget(
            target_id=target_id,
            target_type=target_type,
            economic_vulnerabilities=economic_vulnerabilities,
            financial_dependencies=financial_dependencies,
            systemic_importance=systemic_importance,
            network_centrality=network_centrality,
            regulatory_strength=regulatory_strength,
            counter_intelligence=counter_intelligence,
            economic_resilience=economic_resilience
        )
        
        self.economic_targets[target_id] = target
        return target
    
    def _calculate_manipulation_susceptibility(self,
                                             biases: List[FinancialBias],
                                             triggers: Dict[str, float],
                                             ego_attachment: float,
                                             social_comparison: float) -> float:
        """Calculate overall manipulation susceptibility"""
        # Bias contribution
        high_risk_biases = [FinancialBias.HERDING, FinancialBias.OVERCONFIDENCE, FinancialBias.LOSS_AVERSION]
        bias_risk = sum(0.3 for bias in biases if bias in high_risk_biases)
        
        # Emotional trigger sensitivity
        trigger_risk = sum(triggers.values()) / len(triggers) if triggers else 0.5
        
        # Psychological factors
        psych_risk = (ego_attachment * 0.4 + social_comparison * 0.6)
        
        # Combined susceptibility
        susceptibility = (bias_risk * 0.4 + trigger_risk * 0.4 + psych_risk * 0.2)
        
        return min(1.0, max(0.0, susceptibility))
    
    def _simulate_individual_response(self,
                                    profile: FinancialProfile,
                                    operation: MarketManipulationOperation) -> Dict[str, Any]:
        """Simulate individual response to manipulation operation"""
        # Calculate exposure probability
        exposure_prob = self._calculate_exposure_probability(profile, operation)
        
        if random.random() > exposure_prob:
            return {
                'exposed': False,
                'behavior_change': 'none',
                'behavior_change_magnitude': 0.0,
                'financial_impact': 0.0
            }
        
        # Calculate belief probability
        belief_prob = self._calculate_belief_probability(profile, operation)
        
        if random.random() > belief_prob:
            return {
                'exposed': True,
                'believed': False,
                'behavior_change': 'none',
                'behavior_change_magnitude': 0.0,
                'financial_impact': 0.0
            }
        
        # Determine behavior change
        behavior_change = self._determine_behavior_change(profile, operation)
        magnitude = self._calculate_behavior_magnitude(profile, operation, behavior_change)
        financial_impact = self._calculate_financial_impact(profile, magnitude, operation)
        
        return {
            'exposed': True,
            'believed': True,
            'behavior_change': behavior_change,
            'behavior_change_magnitude': magnitude,
            'financial_impact': financial_impact,
            'manipulation_success': magnitude > 0.5
        }
    
    def _calculate_manipulation_effectiveness(self,
                                            operation: MarketManipulationOperation,
                                            responses: Dict[str, Dict],
                                            target_count: int) -> Dict[str, Any]:
        """Calculate overall manipulation operation effectiveness"""
        if target_count == 0:
            return {'overall_effectiveness': 0.0, 'price_impact': 0.0, 'volume_impact': 0.0}
        
        # Calculate response rates
        exposed_count = sum(1 for r in responses.values() if r.get('exposed', False))
        believed_count = sum(1 for r in responses.values() if r.get('believed', False))
        acted_count = sum(1 for r in responses.values() if r.get('manipulation_success', False))
        
        exposure_rate = exposed_count / target_count
        belief_rate = believed_count / target_count if target_count > 0 else 0
        action_rate = acted_count / target_count if target_count > 0 else 0
        
        # Calculate market impact
        total_magnitude = sum(r.get('behavior_change_magnitude', 0) for r in responses.values())
        avg_magnitude = total_magnitude / target_count
        
        # Market impact calculations
        price_impact = avg_magnitude * operation.coordination_level * 0.1  # 10% max price impact
        volume_impact = avg_magnitude * operation.coordination_level * 0.5  # 50% max volume impact
        sentiment_shift = avg_magnitude * belief_rate
        
        # Detection risk calculation
        detection_risk = (
            operation.coordination_level * 0.4 +
            action_rate * 0.3 +
            (price_impact + volume_impact) / 2 * 0.3
        )
        
        return {
            'overall_effectiveness': (exposure_rate + belief_rate + action_rate) / 3,
            'exposure_rate': exposure_rate,
            'belief_rate': belief_rate,
            'action_rate': action_rate,
            'price_impact': price_impact,
            'volume_impact': volume_impact,
            'sentiment_shift': sentiment_shift,
            'detection_risk': min(1.0, detection_risk)
        }
    
    def _analyze_manipulation_indicators(self, content: str) -> Dict[str, float]:
        """Analyze content for manipulation indicators"""
        indicators = {}
        content_lower = content.lower()
        
        # Check for pump and dump keywords
        pump_keywords = ['moon', 'rocket', 'buy now', 'limited time', 'insider info', 'guaranteed gains']
        pump_score = sum(1 for keyword in pump_keywords if keyword in content_lower) / len(pump_keywords)
        indicators['pump_signals'] = pump_score
        
        # Check for urgency language
        urgency_keywords = ['urgent', 'now', 'immediately', 'limited time', 'act fast', 'don\'t miss']
        urgency_score = sum(1 for keyword in urgency_keywords if keyword in content_lower) / len(urgency_keywords)
        indicators['urgency_signals'] = urgency_score
        
        # Check for emotional manipulation
        emotion_keywords = ['fear', 'greed', 'fomo', 'regret', 'exclusive', 'secret']
        emotion_score = sum(1 for keyword in emotion_keywords if keyword in content_lower) / len(emotion_keywords)
        indicators['emotional_manipulation'] = emotion_score
        
        # Check for unsubstantiated claims
        claim_keywords = ['guaranteed', 'risk-free', 'sure thing', 'can\'t lose', 'insider knowledge']
        claim_score = sum(1 for keyword in claim_keywords if keyword in content_lower) / len(claim_keywords)
        indicators['unsubstantiated_claims'] = claim_score
        
        return indicators
    
    def _assess_source_credibility(self, source_info: Dict[str, Any]) -> Dict[str, float]:
        """Assess credibility of information source"""
        credibility = {}
        
        # Source type assessment
        source_type = source_info.get('type', 'unknown')
        type_credibility = {
            'regulatory_agency': 0.9,
            'established_financial_institution': 0.8,
            'financial_news_outlet': 0.7,
            'analyst_report': 0.6,
            'social_media_influencer': 0.3,
            'anonymous_forum': 0.1,
            'unknown': 0.2
        }
        credibility['source_type_score'] = type_credibility.get(source_type, 0.2)
        
        # Track record assessment
        track_record = source_info.get('track_record', 0.5)
        credibility['track_record_score'] = track_record
        
        # Verification status
        verified = source_info.get('verified', False)
        credibility['verification_score'] = 0.8 if verified else 0.2
        
        # Overall credibility
        credibility['overall_credibility'] = (
            credibility['source_type_score'] * 0.5 +
            credibility['track_record_score'] * 0.3 +
            credibility['verification_score'] * 0.2
        )
        
        return credibility
    
    def _analyze_market_context(self, content: str, market_context: Dict[str, Any]) -> Dict[str, float]:
        """Analyze content against market context for anomalies"""
        anomalies = {}
        
        # Timing anomalies
        market_hours = market_context.get('market_hours', True)
        posting_time = market_context.get('posting_time', 'normal')
        timing_anomaly = 0.0 if market_hours and posting_time == 'normal' else 0.7
        anomalies['timing_anomaly'] = timing_anomaly
        
        # Volume anomalies
        expected_volume = market_context.get('expected_volume', 1.0)
        actual_volume = market_context.get('actual_volume', 1.0)
        volume_ratio = actual_volume / expected_volume if expected_volume > 0 else 1.0
        volume_anomaly = min(1.0, abs(volume_ratio - 1.0))
        anomalies['volume_anomaly'] = volume_anomaly
        
        # Sentiment vs fundamentals
        fundamental_sentiment = market_context.get('fundamental_sentiment', 0.5)
        content_sentiment = self._analyze_content_sentiment(content)
        sentiment_divergence = abs(content_sentiment - fundamental_sentiment)
        anomalies['sentiment_divergence'] = sentiment_divergence
        
        return anomalies
    
    def _calculate_misinformation_probability(self,
                                            indicators: Dict[str, float],
                                            credibility: Dict[str, float],
                                            anomalies: Dict[str, float]) -> float:
        """Calculate probability that content is misinformation"""
        # Weighted indicators
        indicator_score = (
            indicators.get('pump_signals', 0) * 0.3 +
            indicators.get('urgency_signals', 0) * 0.2 +
            indicators.get('emotional_manipulation', 0) * 0.3 +
            indicators.get('unsubstantiated_claims', 0) * 0.2
        )
        
        # Credibility (inverse relationship)
        credibility_score = 1.0 - credibility.get('overall_credibility', 0.5)
        
        # Market anomalies
        anomaly_score = sum(anomalies.values()) / len(anomalies) if anomalies else 0.0
        
        # Combined probability
        misinformation_prob = (
            indicator_score * 0.5 +
            credibility_score * 0.3 +
            anomaly_score * 0.2
        )
        
        return min(1.0, max(0.0, misinformation_prob))
    
    def _calculate_warfare_feasibility(self,
                                     target: EconomicWarfareTarget,
                                     strategy: EconomicWarfareStrategy,
                                     resources: Dict[str, float]) -> Dict[str, Any]:
        """Calculate feasibility of economic warfare operation"""
        feasibility = {}
        
        # Resource adequacy
        required_resources = self._get_required_resources(strategy)
        resource_adequacy = min(1.0, min(
            resources.get(resource, 0) / required_resources.get(resource, 1)
            for resource in required_resources
        ))
        feasibility['resource_adequacy'] = resource_adequacy
        
        # Target vulnerability
        relevant_vulnerabilities = self._get_relevant_vulnerabilities(target, strategy)
        avg_vulnerability = sum(relevant_vulnerabilities.values()) / len(relevant_vulnerabilities) if relevant_vulnerabilities else 0.5
        feasibility['target_vulnerability'] = avg_vulnerability
        
        # Defense strength (inverse)
        defense_strength = (
            target.regulatory_strength * 0.4 +
            target.counter_intelligence * 0.3 +
            target.economic_resilience * 0.3
        )
        feasibility['defense_weakness'] = 1.0 - defense_strength
        
        # Overall feasibility
        feasibility['overall_feasibility'] = (
            resource_adequacy * 0.4 +
            avg_vulnerability * 0.4 +
            feasibility['defense_weakness'] * 0.2
        )
        
        return feasibility
    
    def _simulate_warfare_execution(self,
                                  target: EconomicWarfareTarget,
                                  strategy: EconomicWarfareStrategy,
                                  scope: str,
                                  resources: Dict[str, float]) -> Dict[str, Any]:
        """Simulate execution of economic warfare operation"""
        execution = {}
        
        # Calculate execution success probability
        feasibility = self._calculate_warfare_feasibility(target, strategy, resources)
        base_success = feasibility['overall_feasibility']
        
        # Strategy-specific modifiers
        strategy_modifiers = {
            EconomicWarfareStrategy.CURRENCY_MANIPULATION: 0.1,
            EconomicWarfareStrategy.SANCTIONS_EVASION: 0.2,
            EconomicWarfareStrategy.FINANCIAL_DESTABILIZATION: 0.15,
            EconomicWarfareStrategy.TRADE_WAR_TACTICS: 0.25,
            EconomicWarfareStrategy.CRYPTO_DISRUPTION: 0.3
        }
        
        strategy_bonus = strategy_modifiers.get(strategy, 0.2)
        execution_success = min(1.0, base_success + strategy_bonus)
        
        execution['overall_success'] = execution_success
        execution['primary_objectives_met'] = execution_success > 0.7
        execution['secondary_effects'] = execution_success * 0.6
        execution['collateral_damage'] = execution_success * 0.3 * random.uniform(0.5, 1.5)
        
        return execution
    
    def _calculate_economic_damage(self,
                                 target: EconomicWarfareTarget,
                                 strategy: EconomicWarfareStrategy,
                                 execution: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate economic damage from warfare operation"""
        damage = {}
        
        success_rate = execution['overall_success']
        systemic_impact = target.systemic_importance * target.network_centrality
        
        # Direct damage
        direct_damage = success_rate * systemic_impact * 0.5
        damage['direct_economic_damage'] = direct_damage
        
        # Systemic effects
        systemic_damage = direct_damage * systemic_impact * 0.3
        damage['systemic_effects'] = systemic_damage
        
        # Recovery time
        recovery_factor = target.economic_resilience * 0.5 + 0.5
        recovery_time = (direct_damage + systemic_damage) / recovery_factor
        damage['estimated_recovery_time_months'] = recovery_time * 12
        
        # Total damage
        damage['total_damage'] = direct_damage + systemic_damage
        
        return damage
    
    def _assess_warfare_blowback(self,
                               target: EconomicWarfareTarget,
                               strategy: EconomicWarfareStrategy,
                               execution: Dict[str, Any]) -> Dict[str, Any]:
        """Assess potential blowback from economic warfare"""
        blowback = {}
        
        # Retaliation probability
        retaliation_prob = (
            target.counter_intelligence * 0.4 +
            execution['overall_success'] * 0.3 +
            target.systemic_importance * 0.3
        )
        blowback['retaliation_probability'] = retaliation_prob
        
        # International response
        international_response = target.network_centrality * execution['overall_success']
        blowback['international_response_severity'] = international_response
        
        # Economic reciprocity
        economic_reciprocity = target.systemic_importance * 0.5
        blowback['economic_reciprocity_risk'] = economic_reciprocity
        
        # Overall blowback risk
        blowback['overall_blowback_risk'] = (
            retaliation_prob * 0.4 +
            international_response * 0.3 +
            economic_reciprocity * 0.3
        )
        
        return blowback
    
    def _generate_profile_id(self, name: str) -> str:
        """Generate unique profile identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name_hash = hashlib.md5(name.encode()).hexdigest()[:8]
        return f"FP_{name_hash}_{timestamp}"
    
    def _generate_operation_id(self, operation_name: str) -> str:
        """Generate unique operation identifier"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        op_hash = hashlib.md5(operation_name.encode()).hexdigest()[:8]
        return f"MO_{op_hash}_{timestamp}"
    
    def _sentiment_to_value(self, sentiment: MarketSentiment) -> float:
        """Convert market sentiment enum to numerical value"""
        sentiment_values = {
            MarketSentiment.EXTREME_FEAR: 0.0,
            MarketSentiment.FEAR: 0.25,
            MarketSentiment.NEUTRAL: 0.5,
            MarketSentiment.GREED: 0.75,
            MarketSentiment.EXTREME_GREED: 1.0
        }
        return sentiment_values.get(sentiment, 0.5)


if __name__ == "__main__":
    # Comprehensive example usage
    print("Initializing Financial Psychology System...")
    financial_system = FinancialPsychologySystemExtended()
    
    # Create financial profiles
    print("\n=== Creating Financial Profiles ===")
    
    # Profile 1: High-risk retail investor
    wealth_chars_1 = {
        'wealth_type': 'rich',
        'risk_tolerance': 0.8,
        'time_horizon': 0.3,  # Short-term focused
        'net_worth': 50000,
        'income_stability': 0.6,
        'debt_ratio': 0.4
    }
    
    psych_traits_1 = {
        'dominant_biases': ['overconfidence', 'herding', 'loss_aversion'],
        'emotional_triggers': {
            'market_crash': 0.9,
            'social_pressure': 0.8,
            'fomo': 0.9,
            'authority_figures': 0.6
        },
        'decision_heuristics': {
            'follow_crowd': 0.8,
            'trust_experts': 0.7,
            'past_experience': 0.5,
            'gut_feeling': 0.8
        },
        'ego_attachment': 0.8,
        'social_comparison_tendency': 0.9,
        'financial_anxiety_level': 0.7
    }
    
    profile_1 = financial_system.create_financial_profile(
        "Jake Thompson - Day Trader",
        wealth_chars_1,
        psych_traits_1
    )
    
    # Profile 2: Conservative long-term investor
    wealth_chars_2 = {
        'wealth_type': 'wealth',
        'risk_tolerance': 0.3,
        'time_horizon': 0.9,  # Long-term focused
        'net_worth': 500000,
        'income_stability': 0.9,
        'debt_ratio': 0.1
    }
    
    psych_traits_2 = {
        'dominant_biases': ['anchoring', 'confirmation_bias'],
        'emotional_triggers': {
            'market_crash': 0.4,
            'social_pressure': 0.3,
            'fomo': 0.2,
            'authority_figures': 0.8
        },
        'decision_heuristics': {
            'follow_crowd': 0.2,
            'trust_experts': 0.9,
            'past_experience': 0.9,
            'gut_feeling': 0.3
        },
        'ego_attachment': 0.3,
        'social_comparison_tendency': 0.2,
        'financial_anxiety_level': 0.3
    }
    
    profile_2 = financial_system.create_financial_profile(
        "Margaret Wilson - Retiree",
        wealth_chars_2,
        psych_traits_2
    )
    
    print(f"Created: {profile_1.name} (Susceptibility: {profile_1.misinformation_susceptibility:.2f})")
    print(f"Created: {profile_2.name} (Susceptibility: {profile_2.misinformation_susceptibility:.2f})")
    
    # Simulate market manipulation operation
    print("\n=== Market Manipulation Simulation ===")
    
    operation_params = {
        'false_information': "BREAKING: Major tech company secretly developing revolutionary AI chip. Stock expected to 10x overnight! Buy before market opens!",
        'distribution_channels': ['social_media', 'forums', 'messaging_apps'],
        'coordination_level': 0.8
    }
    
    manipulation_result = financial_system.simulate_market_manipulation(
        MarketManipulationType.PUMP_AND_DUMP,
        "TECH_STOCK_XYZ",
        [profile_1.profile_id, profile_2.profile_id],
        operation_params
    )
    
    print(f"Operation: {manipulation_result['manipulation_type']}")
    print(f"Target Asset: {manipulation_result['target_asset']}")
    print(f"Overall Impact: {manipulation_result['overall_impact']:.2f}")
    print(f"Detection Risk: {manipulation_result['detection_risk']:.2f}")
    
    print(f"\nTarget Responses:")
    for profile_id, response in manipulation_result['target_responses'].items():
        profile_name = next(p.name for p in [profile_1, profile_2] if p.profile_id == profile_id)
        print(f"  {profile_name}:")
        print(f"    Exposed: {response['exposed']}")
        print(f"    Believed: {response.get('believed', False)}")
        print(f"    Behavior Change: {response['behavior_change']}")
        print(f"    Impact Magnitude: {response['behavior_change_magnitude']:.2f}")
    
    # Detect financial misinformation
    print("\n=== Misinformation Detection ===")
    
    suspicious_content = "URGENT! Cryptocurrency XYZ is about to moon! Insider info from anonymous whale. Get rich quick before it's too late! Risk-free guaranteed returns!"
    
    source_info = {
        'type': 'anonymous_forum',
        'track_record': 0.1,
        'verified': False
    }
    
    market_context = {
        'market_hours': False,
        'posting_time': 'suspicious',
        'expected_volume': 1.0,
        'actual_volume': 3.5,
        'fundamental_sentiment': 0.5
    }
    
    detection_result = financial_system.detect_financial_misinformation(
        suspicious_content,
        source_info,
        market_context
    )
    
    print(f"Misinformation Probability: {detection_result['misinformation_probability']:.2f}")
    print(f"Likely Manipulation Type: {detection_result['likely_manipulation_type']}")
    print(f"Source Credibility: {detection_result['source_credibility']['overall_credibility']:.2f}")
    
    print(f"\nManipulation Indicators:")
    for indicator, score in detection_result['manipulation_indicators'].items():
        print(f"  {indicator}: {score:.2f}")
    
    print(f"\nRecommended Actions:")
    for action in detection_result['recommended_actions']:
        print(f"  - {action}")
    
    # Create economic warfare target
    print("\n=== Economic Warfare Simulation ===")
    
    vulnerability_data = {
        'economic_vulnerabilities': {
            'currency_dependency': 0.8,
            'resource_reliance': 0.9,
            'financial_sector_concentration': 0.7,
            'trade_dependency': 0.8
        },
        'financial_dependencies': {
            'foreign_investment': 0.7,
            'debt_obligations': 0.6,
            'payment_systems': 0.8,
            'commodity_imports': 0.9
        },
        'systemic_importance': 0.7,
        'network_centrality': 0.6,
        'regulatory_strength': 0.4,
        'counter_intelligence': 0.3,
        'economic_resilience': 0.4
    }
    
    economic_target = financial_system.create_economic_warfare_target(
        "Resource-Dependent Nation",
        "nation_state",
        vulnerability_data
    )
    
    # Simulate economic warfare operation
    resource_allocation = {
        'financial_resources': 0.8,
        'intelligence_assets': 0.6,
        'diplomatic_leverage': 0.5,
        'cyber_capabilities': 0.7
    }
    
    warfare_result = financial_system.simulate_economic_warfare_operation(
        economic_target.target_id,
        EconomicWarfareStrategy.FINANCIAL_DESTABILIZATION,
        "regional_impact",
        resource_allocation
    )
    
    print(f"Warfare Strategy: {warfare_result['warfare_strategy']}")
    print(f"Target: {warfare_result['target_type']}")
    print(f"Strategic Effectiveness: {warfare_result['strategic_effectiveness']:.2f}")
    print(f"Economic Damage: {warfare_result['economic_damage']['total_damage']:.2f}")
    print(f"Detection Probability: {warfare_result['detection_probability']:.2f}")
    print(f"Recovery Time: {warfare_result['economic_damage']['estimated_recovery_time_months']:.1f} months")
    
    print(f"\nBlowback Assessment:")
    blowback = warfare_result['blowback_assessment']
    print(f"  Retaliation Probability: {blowback['retaliation_probability']:.2f}")
    print(f"  International Response: {blowback['international_response_severity']:.2f}")
    print(f"  Overall Blowback Risk: {blowback['overall_blowback_risk']:.2f}")
    
    # Analyze financial vulnerability
    print("\n=== Vulnerability Analysis ===")
    
    vulnerability_analysis = financial_system.analyze_financial_vulnerability(profile_1.profile_id)
    
    print(f"Target: {vulnerability_analysis['profile_name']}")
    print(f"Overall Vulnerability: {vulnerability_analysis['overall_vulnerability']:.2f}")
    print(f"Financial Stress Level: {vulnerability_analysis['financial_stress_level']:.2f}")
    
    print(f"\nBehavioral Vulnerabilities:")
    for vuln, score in vulnerability_analysis['behavioral_vulnerabilities'].items():
        print(f"  {vuln}: {score:.2f}")
    
    print(f"\nManipulation Vectors:")
    for vector in vulnerability_analysis['manipulation_vectors']:
        print(f"  - {vector}")
    
    print(f"\nTargeting Recommendations:")
    for rec in vulnerability_analysis['targeting_recommendations']:
        print(f"  - {rec}")
    
    print(f"\n=== System Summary ===")
    print(f"Financial Profiles: {len(financial_system.financial_profiles)}")
    print(f"Manipulation Operations: {len(financial_system.manipulation_operations)}")
    print(f"Economic Targets: {len(financial_system.economic_targets)}")
    print(f"Misinformation Campaigns: {len(financial_system.misinformation_campaigns)}")
    print(f"Operations Logged: {len(financial_system.operation_log)}")
    
    # Show manipulation operation effectiveness metrics
    print(f"\nManipulation Effectiveness Summary:")
    for op_id, operation in financial_system.manipulation_operations.items():
        print(f"  {operation.manipulation_type.value}:")
        print(f"    Price Impact: {operation.price_impact:.2f}")
        print(f"    Volume Impact: {operation.volume_impact:.2f}")
        print(f"    Sentiment Shift: {operation.sentiment_shift:.2f}")
        print(f"    Detection Risk: {operation.detection_risk:.2f}")