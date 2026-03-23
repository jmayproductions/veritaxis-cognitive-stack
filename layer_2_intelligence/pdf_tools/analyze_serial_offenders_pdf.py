"""
Deep Analysis: Serial Offenders - Current Thought, Recent Findings
==================================================================

Analyzes research PDF for enhancing criminal psychology modules.
"""

import PyPDF2
import re
from collections import Counter, defaultdict

def analyze_serial_offenders_pdf():
    """Comprehensive analysis of Serial Offenders PDF"""
    
    pdf_path = r"s:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Serial Offenders Current Thought Recent Findings.pdf"
    
    print("="*80)
    print("SERIAL OFFENDERS PDF - DEEP ANALYSIS")
    print("="*80)
    
    with open(pdf_path, 'rb') as pdf_file:
        reader = PyPDF2.PdfReader(pdf_file)
        total_pages = len(reader.pages)
        
        print(f"\n📄 PDF Structure:")
        print(f"   Total Pages: {total_pages}")
        
        # Extract all text
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text()
        
        print(f"   Total Characters: {len(full_text):,}")
        
        # 1. PCL-R ANALYSIS
        print(f"\n{'='*80}")
        print("1. PCL-R (PSYCHOPATHY CHECKLIST-REVISED) ANALYSIS")
        print("="*80)
        
        pclr_patterns = {
            "PCL-R scoring": r"PCL-R\s+(?:score|scoring|total)[s]?\s+(?:of\s+)?(\d+)",
            "PCL-R cutoff": r"(?:cutoff|threshold|criterion)\s+(?:of\s+)?(\d+)",
            "PCL-R factors": r"(?:factor|facet)\s+(\d+|one|two|three|four|1|2|3|4)",
            "PCL-R validation": r"PCL-R.*?(?:validity|reliability|validation)",
            "PCL-R prediction": r"PCL-R.*?(?:predict|prediction|predictive)",
        }
        
        for pattern_name, pattern in pclr_patterns.items():
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            print(f"\n{pattern_name}: {len(matches)} mentions")
            if matches and len(matches) <= 10:
                unique = list(set(matches))[:5]
                print(f"   Examples: {unique}")
        
        # 2. RECIDIVISM & RISK ASSESSMENT
        print(f"\n{'='*80}")
        print("2. RECIDIVISM & RISK ASSESSMENT")
        print("="*80)
        
        recidivism_terms = {
            "recidivism": 0,
            "reoffend": 0,
            "reoffense": 0,
            "re-arrest": 0,
            "reconviction": 0,
            "failure rate": 0,
            "survival analysis": 0,
            "base rate": 0,
        }
        
        for term in recidivism_terms.keys():
            count = len(re.findall(r'\b' + term + r'\w*', full_text, re.IGNORECASE))
            recidivism_terms[term] = count
        
        print("\nRecidivism Terms:")
        for term, count in sorted(recidivism_terms.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"   {term}: {count}")
        
        # Find recidivism rates
        rate_patterns = [
            r'(\d+)%?\s+(?:recidivism|reoffense|re-?arrest)',
            r'(?:recidivism|reoffense)\s+(?:rate|of)\s+(\d+)%',
        ]
        
        rates = []
        for pattern in rate_patterns:
            matches = re.findall(pattern, full_text, re.IGNORECASE)
            rates.extend([int(m) for m in matches if m.isdigit()])
        
        if rates:
            print(f"\n   Recidivism Rates Found: {len(rates)} mentions")
            print(f"   Range: {min(rates)}% - {max(rates)}%")
            print(f"   Average: {sum(rates)/len(rates):.1f}%")
        
        # 3. TREATMENT & INTERVENTION
        print(f"\n{'='*80}")
        print("3. TREATMENT & INTERVENTION")
        print("="*80)
        
        treatment_terms = {
            "cognitive behavioral": 0,
            "CBT": 0,
            "treatment program": 0,
            "intervention": 0,
            "therapy": 0,
            "rehabilitation": 0,
            "treatment outcome": 0,
            "treatment effectiveness": 0,
            "treatment amenability": 0,
            "treatment resistance": 0,
        }
        
        for term in treatment_terms.keys():
            count = len(re.findall(r'\b' + term + r'\w*', full_text, re.IGNORECASE))
            treatment_terms[term] = count
        
        print("\nTreatment Terms:")
        for term, count in sorted(treatment_terms.items(), key=lambda x: x[1], reverse=True)[:10]:
            if count > 0:
                print(f"   {term}: {count}")
        
        # 4. OFFENDER TYPOLOGIES
        print(f"\n{'='*80}")
        print("4. OFFENDER TYPOLOGIES")
        print("="*80)
        
        typology_terms = {
            "sexual offender": 0,
            "violent offender": 0,
            "serial killer": 0,
            "serial rapist": 0,
            "psychopathic offender": 0,
            "organized offender": 0,
            "disorganized offender": 0,
            "sadistic": 0,
            "predatory": 0,
            "opportunistic": 0,
        }
        
        for term in typology_terms.keys():
            count = len(re.findall(r'\b' + term + r'\w*', full_text, re.IGNORECASE))
            typology_terms[term] = count
        
        print("\nOffender Types:")
        for term, count in sorted(typology_terms.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"   {term}: {count}")
        
        # 5. BEHAVIORAL ANALYSIS
        print(f"\n{'='*80}")
        print("5. BEHAVIORAL ANALYSIS")
        print("="*80)
        
        behavior_terms = {
            "modus operandi": 0,
            "MO": 0,
            "signature": 0,
            "behavioral pattern": 0,
            "crime scene": 0,
            "victimology": 0,
            "victim selection": 0,
            "escalation": 0,
            "cooling-off period": 0,
            "fantasy": 0,
        }
        
        for term in behavior_terms.keys():
            count = len(re.findall(r'\b' + term + r'\w*', full_text, re.IGNORECASE))
            behavior_terms[term] = count
        
        print("\nBehavioral Terms:")
        for term, count in sorted(behavior_terms.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"   {term}: {count}")
        
        # 6. VIOLENCE & AGGRESSION
        print(f"\n{'='*80}")
        print("6. VIOLENCE & AGGRESSION")
        print("="*80)
        
        violence_terms = {
            "violence": 0,
            "violent": 0,
            "aggression": 0,
            "aggressive": 0,
            "homicide": 0,
            "murder": 0,
            "assault": 0,
            "sadism": 0,
            "brutality": 0,
            "violence risk": 0,
        }
        
        for term in violence_terms.keys():
            count = len(re.findall(r'\b' + term + r'\w*', full_text, re.IGNORECASE))
            violence_terms[term] = count
        
        print("\nViolence Terms:")
        for term, count in sorted(violence_terms.items(), key=lambda x: x[1], reverse=True)[:10]:
            if count > 0:
                print(f"   {term}: {count}")
        
        # 7. PSYCHOLOGICAL TRAITS
        print(f"\n{'='*80}")
        print("7. PSYCHOLOGICAL TRAITS")
        print("="*80)
        
        trait_terms = {
            "psychopathy": 0,
            "psychopathic": 0,
            "narcissism": 0,
            "narcissistic": 0,
            "antisocial": 0,
            "empathy": 0,
            "remorse": 0,
            "guilt": 0,
            "manipulation": 0,
            "callous": 0,
            "superficial charm": 0,
            "grandiosity": 0,
            "impulsivity": 0,
        }
        
        for term in trait_terms.keys():
            count = len(re.findall(r'\b' + term + r'\w*', full_text, re.IGNORECASE))
            trait_terms[term] = count
        
        print("\nPsychological Traits:")
        for term, count in sorted(trait_terms.items(), key=lambda x: x[1], reverse=True)[:10]:
            if count > 0:
                print(f"   {term}: {count}")
        
        # 8. ASSESSMENT TOOLS
        print(f"\n{'='*80}")
        print("8. ASSESSMENT TOOLS & INSTRUMENTS")
        print("="*80)
        
        assessment_tools = {
            "PCL-R": 0,
            "PCL-SV": 0,
            "VRAG": 0,
            "SORAG": 0,
            "Static-99": 0,
            "HCR-20": 0,
            "MMPI": 0,
            "risk assessment": 0,
            "actuarial": 0,
        }
        
        for term in assessment_tools.keys():
            count = len(re.findall(r'\b' + term + r'\w*', full_text, re.IGNORECASE))
            assessment_tools[term] = count
        
        print("\nAssessment Tools:")
        for term, count in sorted(assessment_tools.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"   {term}: {count}")
        
        # 9. EXTRACT KEY INSIGHTS
        print(f"\n{'='*80}")
        print("9. KEY INSIGHTS FOR MODULE ENHANCEMENT")
        print("="*80)
        
        # Find sections about PCL-R factors
        factor_mentions = re.findall(
            r'(?:factor|facet)\s+(?:1|2|3|4|one|two|three|four)[:\s]+([^.]+)',
            full_text[:100000],  # First part of document
            re.IGNORECASE
        )
        
        if factor_mentions:
            print("\nPCL-R Factor Descriptions Found:")
            for i, mention in enumerate(factor_mentions[:5], 1):
                clean = mention.strip()[:100]
                print(f"   {i}. {clean}...")
        
        # Find treatment effectiveness mentions
        treatment_effectiveness = re.findall(
            r'treatment.*?(?:effective|ineffective|success|failure)[^.]*\.',
            full_text,
            re.IGNORECASE
        )
        
        if treatment_effectiveness:
            print(f"\nTreatment Effectiveness Mentions: {len(treatment_effectiveness)}")
            print(f"   Sample: {treatment_effectiveness[0][:150]}...")
        
        # 10. MODULE ENHANCEMENT RECOMMENDATIONS
        print(f"\n{'='*80}")
        print("10. MODULE ENHANCEMENT RECOMMENDATIONS")
        print("="*80)
        
        print("\n📊 PSYCHOPATHY_ASSESSMENT.PY Enhancements:")
        if assessment_tools["PCL-R"] > 20:
            print("   ✅ Add PCL-SV (Screening Version) for rapid assessment")
        if assessment_tools["VRAG"] > 0 or assessment_tools["SORAG"] > 0:
            print("   ✅ Integrate VRAG/SORAG violence risk scores")
        if assessment_tools["Static-99"] > 0:
            print("   ✅ Add Static-99 for sexual offender risk assessment")
        if recidivism_terms["recidivism"] > 100:
            print("   ✅ Add recidivism prediction models from empirical data")
        
        print("\n📊 CRIMINAL_PROFILER.PY Enhancements:")
        if typology_terms["sexual offender"] > 50:
            print("   ✅ Add specialized sexual offender profiling")
        if behavior_terms["escalation"] > 20:
            print("   ✅ Enhance escalation detection algorithms")
        if behavior_terms["cooling-off period"] > 10:
            print("   ✅ Add cooling-off period temporal analysis")
        if behavior_terms["fantasy"] > 50:
            print("   ✅ Integrate fantasy-driven behavior detection")
        
        print("\n📊 PROFILE_GENERATOR.PY Enhancements:")
        if treatment_terms["treatment amenability"] > 5:
            print("   ✅ Refine treatment amenability scoring")
        if trait_terms["narcissism"] > 50:
            print("   ✅ Expand narcissistic personality disorder assessment")
        if typology_terms["sadistic"] > 20:
            print("   ✅ Add sadistic personality traits")
        
        # 11. STATISTICAL SUMMARY
        print(f"\n{'='*80}")
        print("11. STATISTICAL SUMMARY")
        print("="*80)
        
        total_keywords = (
            sum(recidivism_terms.values()) +
            sum(treatment_terms.values()) +
            sum(typology_terms.values()) +
            sum(behavior_terms.values()) +
            sum(violence_terms.values()) +
            sum(trait_terms.values()) +
            sum(assessment_tools.values())
        )
        
        print(f"\nTotal Relevant Keywords: {total_keywords:,}")
        print(f"Keyword Density: {(total_keywords/len(full_text))*100:.2f}%")
        
        # Overall value assessment
        investigative_value = min(100, (
            (assessment_tools["PCL-R"] * 2) +
            (recidivism_terms["recidivism"] / 2) +
            (treatment_terms["treatment program"] / 2) +
            (behavior_terms["modus operandi"] * 3)
        ))
        
        forensic_value = min(100, (
            (behavior_terms["crime scene"] * 2) +
            (behavior_terms["signature"] * 2) +
            (behavior_terms["victimology"] * 2)
        ))
        
        research_value = min(100, (
            (treatment_terms["intervention"] / 2) +
            (recidivism_terms["recidivism"] / 2) +
            (assessment_tools["actuarial"] * 3)
        ))
        
        print(f"\n{'='*80}")
        print("VALUE ASSESSMENT")
        print("="*80)
        print(f"Investigative Value: {investigative_value:.0f}/100")
        print(f"Forensic Value: {forensic_value:.0f}/100")
        print(f"Research Value: {research_value:.0f}/100")
        print(f"Overall Value: {(investigative_value + forensic_value + research_value)/3:.0f}/100")
        
        # Recommendation
        overall = (investigative_value + forensic_value + research_value)/3
        
        print(f"\n{'='*80}")
        print("FINAL RECOMMENDATION")
        print("="*80)
        
        if overall >= 70:
            print("✅ HIGHLY RECOMMENDED - Excellent source for module enhancement")
            print("   This PDF contains substantial empirical research on:")
            print("   • PCL-R validation and scoring")
            print("   • Recidivism prediction models")
            print("   • Treatment effectiveness data")
            print("   • Risk assessment methodologies")
        elif overall >= 50:
            print("✅ RECOMMENDED - Good research value")
        else:
            print("⚠️  LIMITED VALUE - Consider other sources")
        
        print(f"\n{'='*80}")
        print("INTEGRATION OPPORTUNITIES")
        print("="*80)
        print("\n1. PCL-R Enhancement:")
        print("   • Add empirically-validated cutoff scores")
        print("   • Integrate factor analysis from research")
        print("   • Add predictive validity data")
        
        print("\n2. Recidivism Modeling:")
        print("   • Add base rate calculations")
        print("   • Integrate survival analysis")
        print("   • Add actuarial risk tools (VRAG, Static-99)")
        
        print("\n3. Treatment Framework:")
        print("   • Add CBT program modules")
        print("   • Integrate treatment outcome predictors")
        print("   • Add resistance indicators")
        
        print("\n4. Typology Expansion:")
        print("   • Add sexual offender subtypes")
        print("   • Enhance violent offender classification")
        print("   • Add predatory vs opportunistic distinction")

if __name__ == "__main__":
    analyze_serial_offenders_pdf()
    print("\n✅ Analysis Complete")
