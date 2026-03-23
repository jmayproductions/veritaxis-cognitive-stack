"""
Political Intelligence Module - Comprehensive Demonstration
Based on: Urdinez F. "R for Political Data Science" (2021)

Demonstrates all political intelligence capabilities:
1. Electoral intelligence and campaign finance tracking
2. Political network analysis and power structures
3. Government data collection and legislative tracking
4. Political social media monitoring
5. Political text mining and discourse analysis
6. Cross-module integration and institutional power analysis
"""

import sys
from datetime import datetime
from decimal import Decimal

# Import all political intelligence components
try:
    from electoral_intelligence import create_sample_election, ElectoralIntelligenceAnalyzer
    from political_network_analysis import create_sample_political_network
    from government_data_collection import create_sample_government_data
    from political_social_media import create_sample_social_media_data
    from political_text_mining import create_sample_text_analysis
    from integration import (
        PoliticalIntelligenceIntegrator,
        FinancialPoliticalBridge,
        demonstrate_integration
    )
except ImportError:
    from .electoral_intelligence import create_sample_election, ElectoralIntelligenceAnalyzer
    from .political_network_analysis import create_sample_political_network
    from .government_data_collection import create_sample_government_data
    from .political_social_media import create_sample_social_media_data
    from .political_text_mining import create_sample_text_analysis
    from .integration import (
        PoliticalIntelligenceIntegrator,
        FinancialPoliticalBridge,
        demonstrate_integration
    )


def demonstrate_electoral_intelligence():
    """Demonstrate electoral intelligence capabilities"""
    print("\n" + "="*80)
    print("1. ELECTORAL INTELLIGENCE")
    print("="*80)
    
    # Create sample election
    election = create_sample_election()
    
    # Create analyzer
    analyzer = ElectoralIntelligenceAnalyzer()
    analyzer.add_election(election)
    
    print("\nElection Overview:")
    print(f"  Election: {election.election_id}")
    print(f"  Type: {election.election_type.value}")
    print(f"  Date: {election.date.strftime('%Y-%m-%d')}")
    print(f"  Country: {election.country}")
    
    print("\nResults:")
    print(f"  Total Votes: {election.results.total_votes_cast:,}")
    print(f"  Turnout: {election.results.turnout_pct:.1f}%")
    print(f"  Winner: {election.results.winner()}")
    print(f"  Margin: {election.results.margin_of_victory():,} votes")
    
    print("\nCandidates:")
    for candidate in election.candidates:
        print(f"\n  {candidate.name} ({candidate.party}):")
        print(f"    Position: {candidate.position}")
        print(f"    Campaign Finance: ${candidate.campaign_finance_raised:,}")
        print(f"    Cash on Hand: ${candidate.cash_on_hand():,}")
        print(f"    Polling Average: {candidate.polling_average:.1f}%")
        print(f"    Endorsements: {len(candidate.endorsements)}")
    
    print("\nVoting Patterns:")
    if election.voting_patterns:
        print("  By Age Group:")
        for age_group, support in election.voting_patterns.voting_by_age.items():
            print(f"    {age_group}: {support:.1f}% support")
        
        print("\n  By Geography:")
        for geo, support in election.voting_patterns.voting_by_geography.items():
            print(f"    {geo}: {support:.1f}% support")
    
    print("\nCampaign Finance:")
    for donor in election.campaign_finance:
        print(f"\n  {donor.donor_name} ({donor.donor_type}):")
        print(f"    Total Contributions: ${donor.total_contributions:,}")
        print(f"    Recipients: {', '.join(donor.recipient_candidates)}")
        print(f"    Political Leaning: {donor.political_leaning()}")
    
    # Electoral anomalies
    print("\nElectoral Integrity:")
    anomalies = analyzer.detect_electoral_anomalies(election.election_id)
    if anomalies:
        print("  Anomalies Detected:")
        for anomaly in anomalies:
            print(f"    - {anomaly}")
    else:
        print("  No significant anomalies detected")
    print(f"  Integrity Score: {election.integrity_score}/100")


def demonstrate_political_networks():
    """Demonstrate political network analysis"""
    print("\n" + "="*80)
    print("2. POLITICAL NETWORK ANALYSIS")
    print("="*80)
    
    mapper = create_sample_political_network()
    
    print("\nPolitical Actors:")
    for actor_id, actor in mapper.actors.items():
        print(f"\n  {actor.name} ({actor.actor_type.value}):")
        print(f"    Formal Power: {actor.formal_power}/100")
        print(f"    Informal Influence: {actor.informal_influence}/100")
        print(f"    Total Influence: {actor.total_influence_score():.1f}")
        print(f"    Connections: {len(actor.connections)}")
        if actor.public_approval > 0:
            print(f"    Public Approval: {actor.public_approval:.1f}%")
    
    print("\nPolitical Relationships:")
    for rel_key, rel in mapper.relationships.items():
        source = mapper.actors[rel.source_actor_id].name
        target = mapper.actors[rel.target_actor_id].name
        print(f"\n  {source} -> {target}:")
        print(f"    Type: {rel.relationship_type.value}")
        print(f"    Strength: {rel.strength:.2f}")
        if rel.financial_flows > 0:
            print(f"    Financial Flows: ${rel.financial_flows:,}")
        print(f"    Interaction Frequency: {rel.interaction_frequency} times/year")
    
    print("\nPower Brokers:")
    power_brokers = mapper.identify_power_brokers(top_n=5)
    for i, (actor_id, score) in enumerate(power_brokers, 1):
        actor = mapper.actors[actor_id]
        print(f"  {i}. {actor.name}: {score:.1f} influence score")
    
    print("\nCoalitions:")
    for coalition_id, coalition in mapper.coalitions.items():
        print(f"\n  {coalition.name}:")
        print(f"    Members: {len(coalition.members)}")
        print(f"    Ideological Coherence: {coalition.ideological_coherence:.2f}")
        print(f"    Voting Cohesion: {coalition.voting_cohesion:.2f}")
        print(f"    Stability: {coalition.predict_stability()}")
        print(f"    Combined Seats: {coalition.combined_seats}")
    
    print("\nLobbying Networks:")
    for network_id, network in mapper.lobbying_networks.items():
        print(f"\n  {network.industry_sector} Lobbying:")
        print(f"    Total Spend: ${network.total_lobbying_spend:,}")
        print(f"    Disclosed: ${network.disclosed_amount:,}")
        print(f"    Dark Money: ${network.dark_money_estimate:,} ({network.calculate_dark_money_pct():.1f}%)")
        print(f"    Targets: {len(network.target_politicians)} politicians")
        print(f"    Legislation Influenced: {len(network.legislation_influenced)} bills")


def demonstrate_government_data():
    """Demonstrate government data collection"""
    print("\n" + "="*80)
    print("3. GOVERNMENT DATA COLLECTION")
    print("="*80)
    
    collector = create_sample_government_data()
    
    print("\nLegislative Activity:")
    for legislator_id, activity in collector.legislators.items():
        print(f"\n  {activity.legislator_name}:")
        print(f"    Bills Sponsored: {activity.bills_sponsored}")
        print(f"    Bills Passed: {activity.bills_passed}")
        print(f"    Legislative Effectiveness: {activity.legislative_effectiveness():.1f}%")
        print(f"    Votes Cast: {activity.votes_cast}")
        print(f"    Attendance Rate: {activity.attendance_rate():.1f}%")
        print(f"    Committee Assignments: {len(activity.committee_assignments)}")
    
    print("\nBill Tracking:")
    for bill_id, bill in collector.legislation.items():
        print(f"\n  {bill.title} ({bill_id}):")
        print(f"    Sponsor: {bill.sponsor_id}")
        print(f"    Cosponsors: {len(bill.cosponsors)}")
        print(f"    Status: {bill.current_status}")
        print(f"    Committee: {bill.committee_assigned}")
        print(f"    Estimated Cost: ${bill.estimated_cost:,.0f}")
        print(f"    Policy Areas: {', '.join(bill.policy_areas)}")
        print(f"    Support: {len(bill.lobbying_groups_supporting)} groups")
        print(f"    Opposition: {len(bill.lobbying_groups_opposing)} groups")
    
    print("\nVoting Records:")
    for vote_id, vote in list(collector.voting_records.items())[:3]:
        print(f"\n  Vote on {vote.bill_title}:")
        print(f"    Legislator: {vote.legislator_name}")
        print(f"    Position: {vote.position.value}")
        print(f"    Date: {vote.vote_date.strftime('%Y-%m-%d')}")
        print(f"    Party Line Vote: {vote.party_line_vote}")
        print(f"    Outcome: {vote.final_outcome}")


def demonstrate_social_media():
    """Demonstrate political social media monitoring"""
    print("\n" + "="*80)
    print("4. POLITICAL SOCIAL MEDIA MONITORING")
    print("="*80)
    
    monitor = create_sample_social_media_data()
    
    print("\nHashtag Analysis:")
    for hashtag, analysis in monitor.hashtag_analyses.items():
        print(f"\n  {hashtag}:")
        print(f"    Platform: {analysis.platform.value}")
        print(f"    Total Uses: {analysis.total_uses:,}")
        print(f"    Unique Users: {analysis.unique_users:,}")
        print(f"    Reach Estimate: {analysis.reach_estimate:,}")
        print(f"    Virality Score: {analysis.virality_score():.1f}")
        print(f"    Bot Percentage: {analysis.bot_percentage:.1f}%")
        print(f"    Dominant Sentiment: {analysis.dominant_sentiment.value}")
        print(f"    Usage Trend: {analysis.usage_trend}")
        print(f"    Related Politicians: {', '.join(analysis.related_politicians)}")
    
    print("\nSocial Media Campaigns:")
    for campaign_id, campaign in monitor.campaigns.items():
        print(f"\n  {campaign.name}:")
        print(f"    Organizer: {campaign.organizer}")
        print(f"    Platform: {campaign.platform.value}")
        print(f"    Duration: {campaign.start_date.strftime('%Y-%m-%d')} to {campaign.end_date.strftime('%Y-%m-%d')}")
        print(f"    Engagement: {campaign.engagement_count:,}")
        print(f"    Reach: {campaign.reach:,}")
        print(f"    Conversion Rate: {campaign.conversion_rate:.2f}%")
        print(f"    Hashtags: {', '.join(campaign.hashtags_used)}")
        if campaign.coordination_detected or campaign.foreign_actors_involved:
            print(f"    FLAGS: Coordination: {campaign.coordination_detected}, Foreign: {campaign.foreign_actors_involved}")
    
    print("\nSentiment Tracking:")
    for topic, tracker in monitor.sentiment_trackers.items():
        print(f"\n  {topic}:")
        print(f"    Current Sentiment: {tracker.current_sentiment:+.2f} (-1 to +1)")
        print(f"    Trend: {tracker.sentiment_trend}")
        print(f"    Current Volume: {tracker.current_volume:,} mentions/day")
        print(f"    Data Points: {len(tracker.sentiment_over_time)}")


def demonstrate_text_analysis():
    """Demonstrate political text mining"""
    print("\n" + "="*80)
    print("5. POLITICAL TEXT MINING")
    print("="*80)
    
    analyzer = create_sample_text_analysis()
    
    print("\nSpeech Analysis:")
    for speech_id, speech in analyzer.speeches.items():
        print(f"\n  {speech.title}:")
        print(f"    Speaker: {speech.speaker}")
        print(f"    Date: {speech.date.strftime('%Y-%m-%d')}")
        print(f"    Word Count: {speech.word_count}")
        print(f"    Readability: {speech.readability_score:.1f}/100")
        print(f"    Overall Tone: {speech.overall_tone}")
        print(f"    Key Themes: {', '.join(speech.key_themes)}")
        print(f"    Rhetorical Devices:")
        for device, count in speech.rhetorical_devices_used.items():
            print(f"      {device.value}: {count} instances")
        print(f"    Lexical Diversity: {speech.calculate_lexical_diversity():.3f}")
    
    print("\nRhetoric Patterns:")
    for politician_id, pattern in analyzer.rhetoric_patterns.items():
        print(f"\n  {politician_id} Rhetorical Signature:")
        print(f"    Speeches Analyzed: {len(pattern.analyzed_texts)}")
        print(f"    Common Themes: {', '.join(pattern.common_themes)}")
        print(f"    Preferred Devices: {[d.value for d in pattern.preferred_rhetorical_devices]}")
    
    print("\nPolicy Documents:")
    for doc_id, doc in analyzer.policy_documents.items():
        print(f"\n  {doc.title}:")
        print(f"    Issuing Body: {doc.issuing_body}")
        print(f"    Policy Area: {doc.policy_area}")
        print(f"    Estimated Cost: ${doc.estimated_cost:,.0f}")
        print(f"    Political Feasibility: {doc.political_feasibility:.2f}")
        print(f"    Partisan Leaning: {doc.partisan_leaning}")
        print(f"    Key Provisions: {len(doc.key_provisions)}")


def main():
    """Run all demonstrations"""
    print("\n")
    print("#" * 80)
    print("# POLITICAL INTELLIGENCE MODULE - COMPREHENSIVE DEMONSTRATION")
    print("# Based on: Urdinez F. 'R for Political Data Science' (2021)")
    print("#" * 80)
    
    try:
        # Individual module demonstrations
        demonstrate_electoral_intelligence()
        demonstrate_political_networks()
        demonstrate_government_data()
        demonstrate_social_media()
        demonstrate_text_analysis()
        
        # Integrated demonstration
        print("\n" + "="*80)
        print("6. INTEGRATED POLITICAL INTELLIGENCE")
        print("="*80)
        demonstrate_integration()
        
        print("\n" + "#" * 80)
        print("# DEMONSTRATION COMPLETE")
        print("# All political intelligence modules operational")
        print("#" * 80)
        print()
        
    except Exception as e:
        print(f"\nError during demonstration: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
