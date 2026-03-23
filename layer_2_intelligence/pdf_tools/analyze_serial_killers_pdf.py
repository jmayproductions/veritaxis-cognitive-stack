"""
Analyze Serial Killers PDF
Focus: Investigative, forensic, and behavioral analysis value
"""

import PyPDF2
import re
from collections import Counter

def analyze_serial_killers_pdf(pdf_path):
    """Analyze Serial Killers book for investigative/forensic value"""
    
    print("="*80)
    print("SERIAL KILLERS: METHOD AND MADNESS - Investigative Analysis")
    print("="*80)
    
    # Extract text
    print(f"\nExtracting: {pdf_path}")
    
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        num_pages = len(reader.pages)
        
        full_text = ""
        for page_num in range(num_pages):
            page = reader.pages[page_num]
            full_text += page.extract_text()
    
    print(f"Pages: {num_pages}")
    print(f"Characters: {len(full_text):,}")
    
    # Investigative techniques
    print("\n" + "="*80)
    print("INVESTIGATIVE TECHNIQUES")
    print("="*80)
    
    investigative_terms = {
        "investigation": len(re.findall(r'\binvestigation\b', full_text, re.I)),
        "profiling": len(re.findall(r'\bprofiling\b', full_text, re.I)),
        "behavioral analysis": len(re.findall(r'\bbehavioral analysis\b', full_text, re.I)),
        "crime scene": len(re.findall(r'\bcrime scene\b', full_text, re.I)),
        "modus operandi": len(re.findall(r'\bmodus operandi\b', full_text, re.I)),
        "MO": len(re.findall(r'\bMO\b', full_text)),
        "signature": len(re.findall(r'\bsignature\b', full_text, re.I)),
        "victimology": len(re.findall(r'\bvictimology\b', full_text, re.I)),
        "linkage analysis": len(re.findall(r'\blinkage analysis\b', full_text, re.I)),
        "pattern recognition": len(re.findall(r'\bpattern recognition\b', full_text, re.I)),
    }
    
    sorted_investigative = sorted(investigative_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_investigative:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Forensic analysis
    print("\n" + "="*80)
    print("FORENSIC ANALYSIS")
    print("="*80)
    
    forensic_terms = {
        "forensic": len(re.findall(r'\bforensic\b', full_text, re.I)),
        "evidence": len(re.findall(r'\bevidence\b', full_text, re.I)),
        "DNA": len(re.findall(r'\bDNA\b', full_text)),
        "fingerprint": len(re.findall(r'\bfingerprint\b', full_text, re.I)),
        "autopsy": len(re.findall(r'\bautopsy\b', full_text, re.I)),
        "pathology": len(re.findall(r'\bpathology\b', full_text, re.I)),
        "trace evidence": len(re.findall(r'\btrace evidence\b', full_text, re.I)),
        "crime lab": len(re.findall(r'\bcrime lab\b', full_text, re.I)),
        "physical evidence": len(re.findall(r'\bphysical evidence\b', full_text, re.I)),
    }
    
    sorted_forensic = sorted(forensic_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_forensic:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Psychological/behavioral analysis
    print("\n" + "="*80)
    print("PSYCHOLOGICAL/BEHAVIORAL ANALYSIS")
    print("="*80)
    
    psychology_terms = {
        "psychological": len(re.findall(r'\bpsychological\b', full_text, re.I)),
        "psychopath": len(re.findall(r'\bpsychopath\b', full_text, re.I)),
        "sociopath": len(re.findall(r'\bsociopath\b', full_text, re.I)),
        "personality": len(re.findall(r'\bpersonality\b', full_text, re.I)),
        "behavior": len(re.findall(r'\bbehavior\b', full_text, re.I)),
        "motivation": len(re.findall(r'\bmotivation\b', full_text, re.I)),
        "fantasy": len(re.findall(r'\bfantasy\b', full_text, re.I)),
        "trauma": len(re.findall(r'\btrauma\b', full_text, re.I)),
        "childhood": len(re.findall(r'\bchildhood\b', full_text, re.I)),
    }
    
    sorted_psychology = sorted(psychology_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_psychology[:8]:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Criminal typologies
    print("\n" + "="*80)
    print("CRIMINAL TYPOLOGIES")
    print("="*80)
    
    typology_terms = {
        "organized": len(re.findall(r'\borganized\b', full_text, re.I)),
        "disorganized": len(re.findall(r'\bdisorganized\b', full_text, re.I)),
        "power-control": len(re.findall(r'\bpower-control\b', full_text, re.I)),
        "sexual": len(re.findall(r'\bsexual\b', full_text, re.I)),
        "lust": len(re.findall(r'\blust\b', full_text, re.I)),
        "mission-oriented": len(re.findall(r'\bmission-oriented\b', full_text, re.I)),
        "visionary": len(re.findall(r'\bvisionary\b', full_text, re.I)),
        "hedonistic": len(re.findall(r'\bhedonistic\b', full_text, re.I)),
    }
    
    sorted_typology = sorted(typology_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_typology:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # FBI/Law enforcement
    print("\n" + "="*80)
    print("LAW ENFORCEMENT & AGENCIES")
    print("="*80)
    
    agency_terms = {
        "FBI": len(re.findall(r'\bFBI\b', full_text)),
        "police": len(re.findall(r'\bpolice\b', full_text, re.I)),
        "detective": len(re.findall(r'\bdetective\b', full_text, re.I)),
        "investigator": len(re.findall(r'\binvestigator\b', full_text, re.I)),
        "profiler": len(re.findall(r'\bprofiler\b', full_text, re.I)),
        "Behavioral Analysis Unit": len(re.findall(r'\bBehavioral Analysis Unit\b', full_text, re.I)),
        "BAU": len(re.findall(r'\bBAU\b', full_text)),
    }
    
    sorted_agency = sorted(agency_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_agency:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Case studies
    print("\n" + "="*80)
    print("CASE STUDY INDICATORS")
    print("="*80)
    
    case_terms = {
        "case": len(re.findall(r'\bcase\b', full_text, re.I)),
        "victim": len(re.findall(r'\bvictim\b', full_text, re.I)),
        "killer": len(re.findall(r'\bkiller\b', full_text, re.I)),
        "murder": len(re.findall(r'\bmurder\b', full_text, re.I)),
        "arrest": len(re.findall(r'\barrest\b', full_text, re.I)),
        "convicted": len(re.findall(r'\bconvicted\b', full_text, re.I)),
        "confession": len(re.findall(r'\bconfession\b', full_text, re.I)),
    }
    
    sorted_case = sorted(case_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_case:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Value assessment for modules
    print("\n" + "="*80)
    print("INVESTIGATIVE VALUE ASSESSMENT")
    print("="*80)
    
    investigative_value = 0
    
    # Criminal profiling
    if investigative_terms["profiling"] > 10:
        print("  ✓ Criminal profiling techniques")
        investigative_value += 20
    
    if investigative_terms["behavioral analysis"] > 5:
        print("  ✓ Behavioral analysis methods")
        investigative_value += 15
    
    # Crime scene analysis
    if investigative_terms["crime scene"] > 20:
        print("  ✓ Crime scene analysis")
        investigative_value += 15
    
    if investigative_terms["modus operandi"] > 10 or investigative_terms["MO"] > 10:
        print("  ✓ Modus operandi analysis")
        investigative_value += 15
    
    # Pattern recognition
    if investigative_terms["signature"] > 10:
        print("  ✓ Criminal signature identification")
        investigative_value += 10
    
    if investigative_terms["victimology"] > 5:
        print("  ✓ Victimology analysis")
        investigative_value += 10
    
    # Psychological profiling
    if psychology_terms["psychopath"] > 20 or psychology_terms["sociopath"] > 10:
        print("  ✓ Psychopathology analysis")
        investigative_value += 10
    
    # Case-based learning
    if case_terms["case"] > 100:
        print("  ✓ Rich case studies")
        investigative_value += 5
    
    print(f"\nInvestigative Value: {investigative_value}/100")
    
    # Forensic value
    print("\n" + "="*80)
    print("FORENSIC VALUE ASSESSMENT")
    print("="*80)
    
    forensic_value = 0
    
    if forensic_terms["forensic"] > 20:
        print("  ✓ Forensic techniques")
        forensic_value += 15
    
    if forensic_terms["evidence"] > 50:
        print("  ✓ Evidence analysis")
        forensic_value += 15
    
    if forensic_terms["autopsy"] > 10 or forensic_terms["pathology"] > 10:
        print("  ✓ Pathology/autopsy analysis")
        forensic_value += 10
    
    if forensic_terms["DNA"] > 10 or forensic_terms["fingerprint"] > 10:
        print("  ✓ Physical evidence techniques")
        forensic_value += 10
    
    print(f"\nForensic Value: {forensic_value}/100")
    
    # Module applications
    print("\n" + "="*80)
    print("POTENTIAL MODULE APPLICATIONS")
    print("="*80)
    
    modules = []
    
    if investigative_terms["profiling"] > 10:
        modules.append("1. Criminal Profiler - Behavioral pattern analysis & typology classification")
    
    if investigative_terms["modus operandi"] > 10:
        modules.append("2. MO Pattern Analyzer - Identify modus operandi patterns across cases")
    
    if investigative_terms["signature"] > 10:
        modules.append("3. Criminal Signature Detector - Identify unique behavioral signatures")
    
    if investigative_terms["victimology"] > 5:
        modules.append("4. Victimology Analyzer - Victim selection pattern analysis")
    
    if psychology_terms["psychopath"] > 20:
        modules.append("5. Psychopathy Assessment - PCL-R style assessment tool")
    
    if investigative_terms["linkage analysis"] > 3:
        modules.append("6. Case Linkage System - Connect related cases via patterns")
    
    if modules:
        for module in modules:
            print(f"  {module}")
    else:
        print("  ⚠️  Limited clear module applications")
    
    # Integration with existing modules
    print("\n" + "="*80)
    print("INTEGRATION WITH EXISTING MODULES")
    print("="*80)
    
    print("\nYour existing modules that could be enhanced:")
    print("  • profile_generator.py → Add criminal psychology profiling")
    print("  • bias_detector.py → Add psychopathic thinking patterns")
    print("  • persuasion_analyzer.py → Add manipulation tactics of psychopaths")
    print("  • interrogation_system.py → Add psychopath-specific interrogation")
    print("  • insider_threat_monitor.py → Add psychopathic behavioral indicators")
    
    integration_value = 0
    
    if investigative_terms["profiling"] > 10:
        print("\n  ✓ Criminal profiling complements psychological profiling")
        integration_value += 25
    
    if psychology_terms["behavior"] > 50:
        print("  ✓ Behavioral analysis extends existing behavioral modules")
        integration_value += 20
    
    if investigative_terms["modus operandi"] > 10:
        print("  ✓ MO analysis complements pattern detection modules")
        integration_value += 20
    
    if psychology_terms["motivation"] > 20:
        print("  ✓ Motivation analysis extends profile_generator")
        integration_value += 15
    
    print(f"\nIntegration Value: {integration_value}/100")
    
    # Overall recommendation
    print("\n" + "="*80)
    print("OVERALL RECOMMENDATION")
    print("="*80)
    
    total_value = max(investigative_value, forensic_value, integration_value)
    
    print(f"Best Value Score: {total_value}/100")
    
    if total_value >= 70:
        recommendation = "✅ HIGHLY RECOMMENDED - Build criminal profiling modules"
    elif total_value >= 50:
        recommendation = "✅ RECOMMENDED - Good investigative techniques"
    elif total_value >= 30:
        recommendation = "⚠️  MODERATE VALUE - Some useful concepts"
    else:
        recommendation = "❌ LIMITED VALUE - Consider alternatives"
    
    print(f"\n{recommendation}")
    
    # Specific use cases
    print("\n" + "="*80)
    print("SPECIFIC USE CASES")
    print("="*80)
    
    print("\nForensic/Investigative applications:")
    print("  • Criminal behavioral profiling")
    print("  • Modus operandi pattern analysis")
    print("  • Serial crime linkage")
    print("  • Victimology analysis")
    print("  • Psychopathic trait detection")
    print("  • Criminal signature identification")
    
    print("\nOSINT/Intelligence applications:")
    print("  • Threat actor profiling (cyber criminals)")
    print("  • Pattern recognition in criminal campaigns")
    print("  • Behavioral analysis of bad actors")
    print("  • Psychological profiling of targets")
    
    print("\n" + "="*80)
    print(f"Analysis complete: {num_pages} pages, {len(full_text):,} characters")
    print("="*80)
    
    return {
        "investigative_value": investigative_value,
        "forensic_value": forensic_value,
        "integration_value": integration_value,
        "total_value": total_value,
        "recommendation": recommendation
    }


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Serial Killers, The Method and Madness of Monsters.pdf"
    result = analyze_serial_killers_pdf(pdf_path)
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Investigative Value: {result['investigative_value']}/100")
    print(f"Forensic Value: {result['forensic_value']}/100")
    print(f"Integration Value: {result['integration_value']}/100")
    print(f"\n{result['recommendation']}")
