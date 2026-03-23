"""
Financial Intelligence Module - Comprehensive Demonstration
===========================================================

This demonstrates the full capabilities of the financial intelligence
module and its cross-integration with other OSINT/forensic modules.

Based on: Wansleben L. "The Rise of Central Banks" (2023)
"""

try:
    from core.intelligence.osint.financial_intelligence import (
        # Core analyzers
        CentralBankAnalyzer,
        MonetaryPolicyAnalyzer,
        FinancialSystemMapper,
        CrisisForensicAnalyzer,
        
        # Integration
        FinancialIntelligenceIntegrator,
        OSINTFinancialFusion,
        ForensicAccountingBridge,
        
        # Data structures
        CentralBankType,
        PolicyType,
        CrisisType,
        InstitutionType,
    )
except ImportError:
    # Fallback for running as standalone module
    from central_bank_intelligence import CentralBankAnalyzer, CentralBankType
    from monetary_policy_forensics import MonetaryPolicyAnalyzer, PolicyType
    from financial_system_mapper import FinancialSystemMapper, InstitutionType
    from crisis_forensics import CrisisForensicAnalyzer, CrisisType
    from integration import (
        FinancialIntelligenceIntegrator,
        OSINTFinancialFusion,
        ForensicAccountingBridge,
    )


def demonstrate_central_bank_intelligence():
    """Demonstrate central bank institutional analysis"""
    print("\n" + "=" * 80)
    print("1. CENTRAL BANK INTELLIGENCE")
    print("=" * 80)
    
    analyzer = CentralBankAnalyzer()
    
    # Analyze Federal Reserve
    print("\n📊 Federal Reserve Analysis:")
    fed = analyzer.analyze_institution("fed")
    print(f"  • Independence Score: {fed['independence_score']}/100")
    print(f"  • Power Classification: {fed['power_classification']}")
    print(f"  • Mandate: {fed['mandate_type']}")
    print(f"  • International Connectivity: {fed['international_connectivity']} swap lines")
    print(f"  • Crisis Experience: {fed['crisis_experience_count']} major interventions")
    
    # Compare central banks
    print("\n🔄 Fed vs ECB Comparison:")
    comparison = analyzer.compare_institutions("fed", "ecb")
    print(f"  • Independence Gap: {comparison['independence']['difference']:.1f} points")
    print(f"  • Balance Sheet Ratio: {comparison['balance_sheet']['ratio']:.2f}x")
    print(f"  • Shared Swap Partners: {len(comparison['international_network']['shared_partners'])}")
    
    # Network map
    print("\n🌐 Central Bank Network:")
    network = analyzer.institutional_network_map()
    print(f"  • Total Institutions: {len(network['nodes'])}")
    print(f"  • Swap Line Relationships: {len(network['edges'])}")
    print(f"  • Power Clusters: {len(network['clusters'])}")


def demonstrate_monetary_policy_forensics():
    """Demonstrate monetary policy and crisis response analysis"""
    print("\n" + "=" * 80)
    print("2. MONETARY POLICY FORENSICS")
    print("=" * 80)
    
    analyzer = MonetaryPolicyAnalyzer()
    
    # 2008 crisis response
    print("\n🚨 2008 Financial Crisis Response:")
    crisis_2008 = analyzer.analyze_crisis_response("2008 Global Financial Crisis")
    print(f"  • Intervention Intensity: {crisis_2008['intervention_intensity']}")
    print(f"  • Emergency Lending: ${crisis_2008['emergency_measures']['emergency_lending_bn']}B")
    print(f"  • Asset Purchases: ${crisis_2008['emergency_measures']['asset_purchases_bn']}B")
    print(f"  • Special Facilities: {len(crisis_2008['emergency_measures']['special_facilities'])}")
    print(f"  • Stability Restored: {crisis_2008['outcomes']['stability_restored']}")
    print(f"  • Moral Hazard: {crisis_2008['outcomes']['moral_hazard_created']}")
    
    # QE1 program analysis
    print("\n💰 QE1 Program Analysis:")
    qe1 = analyzer.qe_program_analysis("QE1")
    print(f"  • Scale: {qe1['scale_assessment']}")
    print(f"  • Total Purchases: ${qe1['program_details']['total_purchases_bn']}B")
    print(f"  • Duration: {qe1['program_details']['duration_months']:.0f} months")
    print(f"  • Yield Impact: {qe1['market_impact']['yield_impact_bps']} basis points")
    print(f"  • Equity Return: {qe1['market_impact']['equity_return_pct']:.1f}%")
    
    # Compare 2008 vs 2020
    print("\n⚖️  Crisis Comparison (2008 vs 2020):")
    comparison = analyzer.compare_crisis_responses(
        "2008 Global Financial Crisis",
        "COVID-19 Pandemic Crisis"
    )
    print(f"  • 2008 Emergency Lending: ${comparison['emergency_lending']['2008 Global Financial Crisis']}B")
    print(f"  • 2020 Emergency Lending: ${comparison['emergency_lending']['COVID-19 Pandemic Crisis']}B")
    print(f"  • 2008 Political Backlash: {comparison['outcomes_comparison']['2008 Global Financial Crisis']['political_backlash']}")
    print(f"  • 2020 Political Backlash: {comparison['outcomes_comparison']['COVID-19 Pandemic Crisis']['political_backlash']}")


def demonstrate_financial_system_mapping():
    """Demonstrate financial system network analysis"""
    print("\n" + "=" * 80)
    print("3. FINANCIAL SYSTEM MAPPING")
    print("=" * 80)
    
    mapper = FinancialSystemMapper()
    
    # Regulatory hierarchy
    print("\n🏛️  Regulatory Hierarchy:")
    hierarchy = mapper.get_regulatory_hierarchy()
    print(f"  • Central Banks: {len(hierarchy['central_banks'])}")
    print(f"  • Supervised Banks: {len(hierarchy['supervised_banks'])}")
    print(f"  • Shadow Banking: {len(hierarchy['shadow_banking'])}")
    
    # Systemic institutions
    print("\n⚠️  Systemically Important Institutions:")
    systemic = mapper.identify_systemic_institutions(threshold=70.0)
    for inst_id, risk_score in systemic[:3]:
        inst = mapper.institutions[inst_id]
        print(f"  • {inst.name}: {risk_score:.1f}/100 (${inst.total_assets_bn:.0f}B assets)")
    
    # Contagion analysis
    print("\n🔗 Contagion Pathway Analysis (JPMorgan):")
    contagion = mapper.map_contagion_pathways("jpm")
    print(f"  • Source Assets: ${contagion['source_assets_bn']:.0f}B")
    print(f"  • Direct Exposure: {contagion['direct_exposure_count']} institutions")
    print(f"  • Second Order: {contagion['second_order_count']} institutions")
    print(f"  • Contagion Risk: {contagion['contagion_risk']}")
    
    # Crisis intervention analysis
    print("\n🛡️  Crisis Intervention Strategy:")
    intervention = mapper.crisis_intervention_analysis("systemic_banking_crisis")
    print(f"  • Priority Targets: {len(intervention['priority_intervention_targets'])}")
    print(f"  • Bridge Institutions: {len(intervention['bridge_institutions'])}")
    print(f"  • Emergency Lending Network: {len(intervention['emergency_lending_network'])} connections")
    print(f"  • Recommendation: {intervention['recommendation'][:80]}...")


def demonstrate_crisis_forensics():
    """Demonstrate financial crisis forensic analysis"""
    print("\n" + "=" * 80)
    print("4. CRISIS FORENSICS")
    print("=" * 80)
    
    analyzer = CrisisForensicAnalyzer()
    
    # 2008 crisis anatomy
    print("\n📋 2008 Global Financial Crisis Anatomy:")
    crisis = analyzer.analyze_crisis("2008_gfc")
    print(f"  • Type: {crisis['type'].upper()}")
    print(f"  • Scope: {crisis['scope']}")
    print(f"  • Duration: {crisis['timeline']['total_duration_days']} days")
    print(f"  • Trigger: {crisis['causes']['trigger_event']}")
    print(f"  • Failed Institutions: {crisis['institutional_damage']['failed_count']}")
    print(f"  • Bailed Out: {crisis['institutional_damage']['bailout_count']}")
    print(f"  • GDP Contraction: {crisis['economic_impact']['gdp_contraction_pct']}%")
    print(f"  • Total Bailout: ${crisis['policy_response']['total_bailout_bn']}B")
    
    # AIG bailout forensics
    print("\n🏦 AIG Bailout Analysis:")
    aig = analyzer.analyze_bailout("aig_2008")
    print(f"  • Total Support: ${aig['bailout_structure']['total_support_bn']}B")
    print(f"  • Response Time: {aig['timeline']['response_time_hours']:.1f} hours")
    print(f"  • Justification Score: {aig['justification']['justification_score']:.1f}/100")
    print(f"  • Taxpayer Recovery: {aig['outcomes']['taxpayer_recovery_pct']:.0f}%")
    print(f"  • Moral Hazard: {aig['outcomes']['moral_hazard']}")
    print(f"  • Public Opposition: {aig['controversy']['public_opposition']}/100")
    
    # Eurozone comparison
    print("\n🇪🇺 Eurozone Crisis Comparison:")
    euro_crisis = analyzer.analyze_crisis("eurozone_2010")
    print(f"  • Type: {euro_crisis['type'].upper()}")
    print(f"  • Epicenter: {euro_crisis['geography']['epicenter']}")
    print(f"  • Affected Countries: {len(euro_crisis['geography']['affected_countries'])}")
    print(f"  • GDP Impact (Greece): {euro_crisis['economic_impact']['gdp_contraction_pct']}%")


def demonstrate_integrated_investigation():
    """Demonstrate integrated financial intelligence investigation"""
    print("\n" + "=" * 80)
    print("5. INTEGRATED INVESTIGATION")
    print("=" * 80)
    
    integrator = FinancialIntelligenceIntegrator()
    
    # Start comprehensive investigation
    print("\n🔍 Starting Investigation:")
    inv_id = integrator.start_investigation(
        case_name="2008 Financial Crisis - Complete Forensic Analysis",
        investigation_type="crisis_forensics",
        targets={
            "institutions": ["JPMorgan Chase", "Bank of America", "AIG"],
            "central_banks": ["fed", "ecb"],
            "individuals": []
        },
        lead_investigator="Financial Intelligence Team"
    )
    print(f"  • Investigation ID: {inv_id}")
    print(f"  • Type: crisis_forensics")
    
    # Central bank network analysis
    print("\n🏦 Central Bank Network Analysis:")
    cb_analysis = integrator.analyze_central_bank_network(inv_id, ["fed", "ecb"])
    print(f"  • Central Banks Analyzed: {len(cb_analysis.get('central_banks_analyzed', []))}")
    print(f"  • Network Nodes: {len(cb_analysis.get('institutional_network', {}).get('nodes', []))}")
    
    # Crisis investigation
    print("\n🚨 Crisis Investigation:")
    crisis_inv = integrator.investigate_crisis(inv_id, "2008_gfc", include_bailouts=True)
    print(f"  • Crisis: {crisis_inv.get('crisis_analysis', {}).get('crisis_name', 'Unknown')}")
    print(f"  • Bailouts Analyzed: {len(crisis_inv.get('bailout_analyses', []))}")
    print(f"  • Policy Response: {crisis_inv.get('policy_response', {}).get('intervention_intensity', 'Unknown')}")
    
    # Contagion mapping
    print("\n🔗 Contagion Pathway Mapping:")
    contagion = integrator.map_institutional_contagion(inv_id, "jpm")
    print(f"  • Source Institution: jpm")
    print(f"  • Contagion Risk: {contagion.get('contagion_analysis', {}).get('contagion_risk', 'Unknown')}")
    
    # Generate report
    print("\n📊 Investigation Report:")
    report = integrator.generate_investigation_report(inv_id)
    print(f"  • Case: {report.get('case_name')}")
    print(f"  • Modules Activated: {sum(report.get('modules_activated', {}).values())}")
    print(f"  • Key Findings: {len(report.get('findings', {}).get('key_findings', []))}")
    
    # Display key findings
    print("\n📌 Key Findings:")
    for i, finding in enumerate(report.get('findings', {}).get('key_findings', [])[:5], 1):
        print(f"  {i}. {finding[:100]}...")


def demonstrate_cross_integration():
    """Demonstrate cross-integration with other modules"""
    print("\n" + "=" * 80)
    print("6. CROSS-MODULE INTEGRATION")
    print("=" * 80)
    
    # OSINT Fusion
    print("\n🔗 OSINT Module Integration:")
    fusion = OSINTFinancialFusion()
    osint_inv = fusion.create_financial_investigation(
        case_name="Central Bank Power Network Analysis",
        targets={
            "central_banks": ["fed", "ecb", "boe"],
            "institutions": ["jpm", "bac"]
        }
    )
    if "error" in osint_inv:
        print(f"  • Status: {osint_inv.get('error', 'Not available')}")
        print(f"  • Fallback: Standalone financial intelligence mode")
    else:
        print(f"  • OSINT Investigation: {osint_inv.get('osint_investigation_id', 'N/A')}")
        print(f"  • FinInt Investigation: {osint_inv.get('finint_investigation_id', 'N/A')}")
    
    # Forensic Accounting Bridge
    print("\n💼 Forensic Accounting Integration:")
    bridge = ForensicAccountingBridge()
    financial_analysis = bridge.analyze_institution_financials(
        institution_name="JPMorgan Chase",
        financial_data={
            "net_income": 50000000000,
            "cash_from_operations": 45000000000,
            "accounts_receivable": 150000000000,
            "revenue": 120000000000,
            "total_assets": 3800000000000,
            "intangible_assets": 500000000000,
        }
    )
    if "error" in financial_analysis:
        print(f"  • Status: {financial_analysis.get('error', 'Not available')}")
        print(f"  • Capability: Available when forensic_accounting module loaded")
    else:
        print(f"  • Institution: {financial_analysis.get('institution')}")
        print(f"  • Earnings Quality: {financial_analysis.get('earnings_quality', {}).get('quality_rating')}")


def main():
    """Run comprehensive demonstration"""
    print("=" * 80)
    print("FINANCIAL INTELLIGENCE MODULE - COMPREHENSIVE DEMONSTRATION")
    print("Based on: Wansleben L. 'The Rise of Central Banks' (2023)")
    print("=" * 80)
    
    demonstrate_central_bank_intelligence()
    demonstrate_monetary_policy_forensics()
    demonstrate_financial_system_mapping()
    demonstrate_crisis_forensics()
    demonstrate_integrated_investigation()
    demonstrate_cross_integration()
    
    print("\n" + "=" * 80)
    print("✅ DEMONSTRATION COMPLETE")
    print("=" * 80)
    print("\nThis module provides:")
    print("  • Central bank institutional intelligence")
    print("  • Monetary policy forensics")
    print("  • Financial system network mapping")
    print("  • Crisis and bailout analysis")
    print("  • Integrated investigation workflow")
    print("  • Cross-module integration with OSINT & forensic accounting")
    print("\nFor federal forensics and financial web mapping.")
    print("=" * 80)


if __name__ == "__main__":
    main()
