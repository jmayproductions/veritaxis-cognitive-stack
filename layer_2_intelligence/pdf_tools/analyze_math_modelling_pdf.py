"""
Analyze Mathematical Modelling Education PDF
Focus: OSINT or forensic analysis value?
"""

import PyPDF2
import re
from collections import Counter

def analyze_math_modelling_pdf(pdf_path):
    """Analyze if this helps with OSINT or forensic work"""
    
    print("="*80)
    print("MATHEMATICAL MODELLING EDUCATION - OSINT/Forensic Analysis")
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
    
    # OSINT terms
    print("\n" + "="*80)
    print("OSINT TERMS")
    print("="*80)
    
    osint_terms = {
        "intelligence": len(re.findall(r'\bintelligence\b', full_text, re.I)),
        "OSINT": len(re.findall(r'\bOSINT\b', full_text)),
        "surveillance": len(re.findall(r'\bsurveillance\b', full_text, re.I)),
        "investigation": len(re.findall(r'\binvestigation\b', full_text, re.I)),
        "analysis": len(re.findall(r'\banalysis\b', full_text, re.I)),
        "pattern": len(re.findall(r'\bpattern\b', full_text, re.I)),
        "network analysis": len(re.findall(r'\bnetwork analysis\b', full_text, re.I)),
        "social network": len(re.findall(r'\bsocial network\b', full_text, re.I)),
        "data mining": len(re.findall(r'\bdata mining\b', full_text, re.I)),
    }
    
    sorted_osint = sorted(osint_terms.items(), key=lambda x: x[1], reverse=True)
    
    osint_found = False
    for term, count in sorted_osint:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
            osint_found = True
    
    if not osint_found:
        print("  ❌ No OSINT terms found")
    
    # Forensic terms
    print("\n" + "="*80)
    print("FORENSIC TERMS")
    print("="*80)
    
    forensic_terms = {
        "forensic": len(re.findall(r'\bforensic\b', full_text, re.I)),
        "evidence": len(re.findall(r'\bevidence\b', full_text, re.I)),
        "crime": len(re.findall(r'\bcrime\b', full_text, re.I)),
        "fraud": len(re.findall(r'\bfraud\b', full_text, re.I)),
        "statistical analysis": len(re.findall(r'\bstatistical analysis\b', full_text, re.I)),
        "probability": len(re.findall(r'\bprobability\b', full_text, re.I)),
        "correlation": len(re.findall(r'\bcorrelation\b', full_text, re.I)),
        "anomaly": len(re.findall(r'\banomaly\b', full_text, re.I)),
    }
    
    sorted_forensic = sorted(forensic_terms.items(), key=lambda x: x[1], reverse=True)
    
    forensic_found = False
    for term, count in sorted_forensic:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
            forensic_found = True
    
    if not forensic_found:
        print("  ❌ No forensic terms found")
    
    # Education terms (likely focus)
    print("\n" + "="*80)
    print("EDUCATION TERMS (Likely Primary Focus)")
    print("="*80)
    
    education_terms = {
        "student": len(re.findall(r'\bstudent\b', full_text, re.I)),
        "teacher": len(re.findall(r'\bteacher\b', full_text, re.I)),
        "teaching": len(re.findall(r'\bteaching\b', full_text, re.I)),
        "learning": len(re.findall(r'\blearning\b', full_text, re.I)),
        "education": len(re.findall(r'\beducation\b', full_text, re.I)),
        "classroom": len(re.findall(r'\bclassroom\b', full_text, re.I)),
        "curriculum": len(re.findall(r'\bcurriculum\b', full_text, re.I)),
        "pedagogy": len(re.findall(r'\bpedagogy\b', full_text, re.I)),
        "school": len(re.findall(r'\bschool\b', full_text, re.I)),
    }
    
    sorted_education = sorted(education_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_education[:6]:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Mathematical modelling terms
    print("\n" + "="*80)
    print("MATHEMATICAL MODELLING TERMS")
    print("="*80)
    
    modelling_terms = {
        "mathematical model": len(re.findall(r'\bmathematical model\b', full_text, re.I)),
        "modelling": len(re.findall(r'\bmodelling\b', full_text, re.I)),
        "simulation": len(re.findall(r'\bsimulation\b', full_text, re.I)),
        "equation": len(re.findall(r'\bequation\b', full_text, re.I)),
        "optimization": len(re.findall(r'\boptimization\b', full_text, re.I)),
        "algorithm": len(re.findall(r'\balgorithm\b', full_text, re.I)),
    }
    
    sorted_modelling = sorted(modelling_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_modelling:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # COVID/pandemic (disruptive times context)
    print("\n" + "="*80)
    print("'DISRUPTIVE TIMES' CONTEXT")
    print("="*80)
    
    disruption_terms = {
        "COVID": len(re.findall(r'\bCOVID\b', full_text, re.I)),
        "pandemic": len(re.findall(r'\bpandemic\b', full_text, re.I)),
        "online learning": len(re.findall(r'\bonline learning\b', full_text, re.I)),
        "remote": len(re.findall(r'\bremote\b', full_text, re.I)),
        "virtual": len(re.findall(r'\bvirtual\b', full_text, re.I)),
        "disruption": len(re.findall(r'\bdisruption\b', full_text, re.I)),
    }
    
    sorted_disruption = sorted(disruption_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_disruption:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Content assessment
    print("\n" + "="*80)
    print("CONTENT ASSESSMENT")
    print("="*80)
    
    total_education = sum(education_terms.values())
    total_osint = sum(osint_terms.values())
    total_forensic = sum(forensic_terms.values())
    total_modelling = sum(modelling_terms.values())
    
    print(f"Education focus: {total_education} mentions")
    print(f"Mathematical modelling: {total_modelling} mentions")
    print(f"OSINT relevance: {total_osint} mentions")
    print(f"Forensic relevance: {total_forensic} mentions")
    
    if total_education > total_osint * 5 and total_education > total_forensic * 5:
        content_type = "EDUCATION PEDAGOGY - Teaching methodology"
        primary_focus = "How to TEACH mathematical modelling, not how to USE it for analysis"
    else:
        content_type = "MIXED CONTENT"
        primary_focus = "Unknown focus"
    
    print(f"\nContent Type: {content_type}")
    print(f"Primary Focus: {primary_focus}")
    
    # Value assessment
    print("\n" + "="*80)
    print("OSINT VALUE ASSESSMENT")
    print("="*80)
    
    osint_value = 0
    
    if osint_terms["network analysis"] > 5:
        print("  ✓ Network analysis techniques")
        osint_value += 20
    else:
        print("  ❌ No network analysis techniques")
    
    if osint_terms["data mining"] > 5:
        print("  ✓ Data mining methods")
        osint_value += 15
    else:
        print("  ❌ No data mining methods")
    
    if osint_terms["social network"] > 5:
        print("  ✓ Social network analysis")
        osint_value += 15
    else:
        print("  ❌ No social network analysis")
    
    if osint_terms["pattern"] > 20:
        print(f"  ~ Pattern analysis mentioned ({osint_terms['pattern']} times)")
        osint_value += 10
    
    print(f"\nOSINT Value: {osint_value}/100")
    
    print("\n" + "="*80)
    print("FORENSIC VALUE ASSESSMENT")
    print("="*80)
    
    forensic_value = 0
    
    if forensic_terms["forensic"] > 5:
        print("  ✓ Forensic applications")
        forensic_value += 25
    else:
        print("  ❌ No forensic applications")
    
    if forensic_terms["statistical analysis"] > 10:
        print("  ✓ Statistical analysis methods")
        forensic_value += 20
    else:
        print("  ❌ No statistical analysis focus")
    
    if forensic_terms["probability"] > 20:
        print(f"  ~ Probability theory ({forensic_terms['probability']} mentions)")
        forensic_value += 15
    
    if forensic_terms["anomaly"] > 5:
        print("  ✓ Anomaly detection")
        forensic_value += 15
    else:
        print("  ❌ No anomaly detection")
    
    print(f"\nForensic Value: {forensic_value}/100")
    
    # Overall value
    print("\n" + "="*80)
    print("OVERALL VALUE FOR YOUR WORK")
    print("="*80)
    
    max_value = max(osint_value, forensic_value)
    
    print(f"Best Use Case Value: {max_value}/100")
    
    if max_value >= 50:
        recommendation = "✅ USEFUL"
        if osint_value > forensic_value:
            use_case = "OSINT analytical techniques"
        else:
            use_case = "Forensic statistical methods"
    elif max_value >= 30:
        recommendation = "⚠️  LIMITED VALUE"
        use_case = "Some applicable concepts"
    else:
        recommendation = "❌ NOT USEFUL"
        use_case = "Wrong domain - education pedagogy"
    
    print(f"\n{recommendation}")
    print(f"Use Case: {use_case}")
    
    # What this actually is
    print("\n" + "="*80)
    print("WHAT THIS PDF ACTUALLY IS")
    print("="*80)
    
    if total_education > 100:
        print("""
This is a PEDAGOGY book about teaching mathematical modelling.

Target Audience: Math teachers and education researchers
Focus: How to teach modelling during COVID-19 disruptions

NOT about:
  ❌ Using math models for OSINT
  ❌ Forensic mathematical analysis
  ❌ Intelligence analysis techniques
  ❌ Crime pattern detection
  ❌ Network analysis for investigations

About:
  ✓ Teaching methods for math education
  ✓ Classroom pedagogy
  ✓ Student learning during pandemic
  ✓ Curriculum development
""")
    else:
        print("Mixed or unclear content")
    
    print("="*80)
    print(f"Analysis complete: {num_pages} pages, {len(full_text):,} characters")
    print("="*80)
    
    return {
        "osint_value": osint_value,
        "forensic_value": forensic_value,
        "max_value": max_value,
        "recommendation": recommendation
    }


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Siller H. Researching Mathematical Modelling Education in Disruptive Times 2024.pdf"
    result = analyze_math_modelling_pdf(pdf_path)
    
    print("\n" + "="*80)
    print("FINAL VERDICT")
    print("="*80)
    print(f"OSINT Value: {result['osint_value']}/100")
    print(f"Forensic Value: {result['forensic_value']}/100")
    print(f"\n{result['recommendation']} for intelligence/forensic work")
    
    if result['max_value'] < 30:
        print("\n🎓 This is an EDUCATION book, not an OSINT/forensic resource.")
        print("   Skip it - focus on intelligence manuals and investigative guides.")
