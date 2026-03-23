"""
Analyze Social Engineering PDF for OSINT/HUMINT value
Compare against existing modules:
- persuasion_analyzer.py
- bias_detector.py
- influence_mapper.py
- profile_generator.py
"""

import PyPDF2
import re
from collections import Counter

def analyze_social_engineering_pdf(pdf_path):
    """Extract and analyze social engineering techniques"""
    
    print("="*80)
    print("SOCIAL ENGINEERING PDF ANALYSIS")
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
    
    # Key technique categories
    print("\n" + "="*80)
    print("TECHNIQUE FREQUENCY ANALYSIS")
    print("="*80)
    
    techniques = {
        # Already covered in our modules
        "persuasion": len(re.findall(r'\bpersuasion\b', full_text, re.I)),
        "influence": len(re.findall(r'\binfluence\b', full_text, re.I)),
        "manipulation": len(re.findall(r'\bmanipulation\b', full_text, re.I)),
        "cognitive bias": len(re.findall(r'\bcognitive bias\b', full_text, re.I)),
        "psychological": len(re.findall(r'\bpsychological\b', full_text, re.I)),
        
        # Potentially new areas
        "pretexting": len(re.findall(r'\bpretexting\b', full_text, re.I)),
        "phishing": len(re.findall(r'\bphishing\b', full_text, re.I)),
        "vishing": len(re.findall(r'\bvishing\b', full_text, re.I)),
        "baiting": len(re.findall(r'\bbaiting\b', full_text, re.I)),
        "tailgating": len(re.findall(r'\btailgating\b', full_text, re.I)),
        "elicitation": len(re.findall(r'\belicitation\b', full_text, re.I)),
        "impersonation": len(re.findall(r'\bimpersonation\b', full_text, re.I)),
        
        # Attack vectors
        "attack vector": len(re.findall(r'\battack vector\b', full_text, re.I)),
        "attack surface": len(re.findall(r'\battack surface\b', full_text, re.I)),
        "vulnerability": len(re.findall(r'\bvulnerability\b', full_text, re.I)),
        "exploit": len(re.findall(r'\bexploit\b', full_text, re.I)),
        
        # Defenses
        "awareness training": len(re.findall(r'\bawareness training\b', full_text, re.I)),
        "security awareness": len(re.findall(r'\bsecurity awareness\b', full_text, re.I)),
        "defense": len(re.findall(r'\bdefense\b', full_text, re.I)),
        "countermeasure": len(re.findall(r'\bcountermeasure\b', full_text, re.I)),
        
        # Technical aspects
        "cyber": len(re.findall(r'\bcyber\b', full_text, re.I)),
        "hacking": len(re.findall(r'\bhacking\b', full_text, re.I)),
        "malware": len(re.findall(r'\bmalware\b', full_text, re.I)),
        "ransomware": len(re.findall(r'\bransomware\b', full_text, re.I)),
        
        # Nation-state/geopolitical
        "nation-state": len(re.findall(r'\bnation-state\b', full_text, re.I)),
        "espionage": len(re.findall(r'\bespionage\b', full_text, re.I)),
        "APT": len(re.findall(r'\bAPT\b', full_text)),
        "information warfare": len(re.findall(r'\binformation warfare\b', full_text, re.I)),
        "propaganda": len(re.findall(r'\bpropaganda\b', full_text, re.I)),
    }
    
    sorted_techniques = sorted(techniques.items(), key=lambda x: x[1], reverse=True)
    
    for technique, count in sorted_techniques:
        if count > 0:
            print(f"{technique:25s} {count:4d} mentions")
    
    # Identify specific tactics
    print("\n" + "="*80)
    print("SOCIAL ENGINEERING TACTICS IDENTIFIED")
    print("="*80)
    
    tactics = []
    
    # Check for specific SE tactics
    if re.search(r'\bpretexting\b', full_text, re.I):
        tactics.append("Pretexting - Creating false scenarios")
    if re.search(r'\bphishing\b', full_text, re.I):
        tactics.append("Phishing - Email-based deception")
    if re.search(r'\bvishing\b', full_text, re.I):
        tactics.append("Vishing - Voice/phone-based attacks")
    if re.search(r'\bsmishing\b', full_text, re.I):
        tactics.append("Smishing - SMS-based attacks")
    if re.search(r'\bbaiting\b', full_text, re.I):
        tactics.append("Baiting - Offering something to gain access")
    if re.search(r'\bquid pro quo\b', full_text, re.I):
        tactics.append("Quid Pro Quo - Exchange-based manipulation")
    if re.search(r'\btailgating\b', full_text, re.I):
        tactics.append("Tailgating - Physical access following")
    if re.search(r'\bimpersonation\b', full_text, re.I):
        tactics.append("Impersonation - Identity deception")
    if re.search(r'\bscareware\b', full_text, re.I):
        tactics.append("Scareware - Fear-based manipulation")
    if re.search(r'\bwatering hole\b', full_text, re.I):
        tactics.append("Watering Hole - Compromising frequented sites")
    
    for i, tactic in enumerate(tactics, 1):
        print(f"{i}. {tactic}")
    
    # OSINT/HUMINT applications
    print("\n" + "="*80)
    print("OSINT/HUMINT APPLICATIONS")
    print("="*80)
    
    applications = []
    
    if techniques["phishing"] > 5:
        applications.append("Phishing campaign detection and analysis")
    if techniques["pretexting"] > 5:
        applications.append("Pretext scenario identification")
    if techniques["impersonation"] > 5:
        applications.append("Impersonation attack detection")
    if techniques["elicitation"] > 5:
        applications.append("Elicitation technique recognition")
    if techniques["vulnerability"] > 20:
        applications.append("Human vulnerability assessment")
    if techniques["nation-state"] > 5 or techniques["espionage"] > 5:
        applications.append("State-sponsored SE campaign analysis")
    if techniques["propaganda"] > 10:
        applications.append("Information warfare detection")
    
    for i, app in enumerate(applications, 1):
        print(f"{i}. {app}")
    
    # Compare to existing modules
    print("\n" + "="*80)
    print("COMPARISON TO EXISTING MODULES")
    print("="*80)
    
    print("\nEXISTING COVERAGE:")
    print("  ✓ persuasion_analyzer.py - Cialdini principles, compliance techniques")
    print("  ✓ bias_detector.py - Cognitive bias exploitation")
    print("  ✓ influence_mapper.py - Network influence, bot detection")
    print("  ✓ profile_generator.py - Psychological profiling, vulnerability assessment")
    
    print("\nNEW COVERAGE FROM THIS PDF:")
    
    new_areas = []
    
    # Tactical SE techniques (vs psychological theory)
    if techniques["pretexting"] > 10:
        new_areas.append("Pretexting scenario analysis - tactical deception")
    if techniques["phishing"] > 20:
        new_areas.append("Phishing campaign analysis - email/digital attacks")
    if techniques["vishing"] > 5:
        new_areas.append("Vishing detection - voice-based attacks")
    if techniques["impersonation"] > 10:
        new_areas.append("Impersonation detection - identity fraud")
    
    # Technical integration
    if techniques["cyber"] > 30 or techniques["malware"] > 10:
        new_areas.append("Cyber-SE integration - technical + social attack chains")
    
    # Organizational/enterprise
    if techniques["attack surface"] > 5:
        new_areas.append("Organizational attack surface mapping")
    if techniques["awareness training"] > 5:
        new_areas.append("Security awareness assessment")
    
    # Nation-state
    if techniques["nation-state"] > 5 or techniques["information warfare"] > 5:
        new_areas.append("Nation-state SE campaign analysis")
    
    # Defense
    if techniques["defense"] > 20 or techniques["countermeasure"] > 5:
        new_areas.append("SE defense/countermeasure analysis")
    
    if new_areas:
        for i, area in enumerate(new_areas, 1):
            print(f"  + {area}")
    else:
        print("  ⚠️  Minimal new coverage - mostly overlaps existing modules")
    
    # Value assessment
    print("\n" + "="*80)
    print("VALUE ASSESSMENT")
    print("="*80)
    
    # Score based on new content
    overlap_score = 0
    if techniques["persuasion"] > 50:
        overlap_score += 20  # High overlap with persuasion_analyzer
    if techniques["cognitive bias"] > 20:
        overlap_score += 15  # High overlap with bias_detector
    if techniques["influence"] > 50:
        overlap_score += 15  # High overlap with influence_mapper
    if techniques["psychological"] > 50:
        overlap_score += 10  # Overlap with profile_generator
    
    new_content_score = 0
    if techniques["pretexting"] > 10:
        new_content_score += 15
    if techniques["phishing"] > 20:
        new_content_score += 15
    if techniques["impersonation"] > 10:
        new_content_score += 10
    if techniques["vishing"] > 5:
        new_content_score += 10
    if techniques["nation-state"] > 5:
        new_content_score += 15
    if techniques["cyber"] > 30:
        new_content_score += 10
    
    total_value = new_content_score
    overlap_penalty = overlap_score
    
    print(f"New Content Score: {new_content_score}/100")
    print(f"Overlap Penalty: -{overlap_penalty}/100")
    print(f"Net Value: {total_value}/100")
    
    if total_value >= 70:
        value_rating = "VERY HIGH - Significant new capabilities"
    elif total_value >= 50:
        value_rating = "HIGH - Notable additions"
    elif total_value >= 30:
        value_rating = "MODERATE - Some useful additions"
    elif total_value >= 15:
        value_rating = "LOW - Minor additions"
    else:
        value_rating = "MINIMAL - Mostly redundant"
    
    print(f"\nValue Rating: {value_rating}")
    
    # Automation potential
    automation_score = 0
    if techniques["phishing"] > 20:
        automation_score += 20  # Can automate phishing detection
    if techniques["pretexting"] > 10:
        automation_score += 15  # Can pattern-match pretexts
    if techniques["impersonation"] > 10:
        automation_score += 15  # Can detect identity anomalies
    if techniques["attack vector"] > 10:
        automation_score += 15  # Can map attack paths
    if techniques["vulnerability"] > 20:
        automation_score += 15  # Can assess vulnerabilities
    
    print(f"Automation Potential: {automation_score}%")
    
    # Recommendations
    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    
    if total_value >= 50:
        print("\n✅ RECOMMENDED: Build new modules")
        print("\nSuggested Modules:")
        
        module_suggestions = []
        
        if techniques["pretexting"] > 10:
            module_suggestions.append(
                "1. Pretexting Scenario Analyzer - Detect and analyze false pretext creation"
            )
        if techniques["phishing"] > 20:
            module_suggestions.append(
                "2. Phishing Campaign Analyzer - Analyze email/digital SE attacks"
            )
        if techniques["impersonation"] > 10:
            module_suggestions.append(
                "3. Impersonation Detector - Identify identity fraud attempts"
            )
        if techniques["attack surface"] > 5 or techniques["vulnerability"] > 30:
            module_suggestions.append(
                "4. SE Attack Surface Mapper - Map organizational vulnerabilities"
            )
        if techniques["nation-state"] > 5 or techniques["information warfare"] > 5:
            module_suggestions.append(
                "5. State-Sponsored SE Analyzer - Detect nation-state campaigns"
            )
        
        for suggestion in module_suggestions[:5]:
            print(f"  {suggestion}")
    
    elif total_value >= 30:
        print("\n⚠️  OPTIONAL: Consider 1-2 modules for specific use cases")
    else:
        print("\n❌ NOT RECOMMENDED: High overlap with existing modules")
        print("   Existing modules already cover most techniques")
    
    print("\n" + "="*80)
    print(f"Analysis complete: {num_pages} pages, {len(full_text):,} characters")
    print(f"Tactics identified: {len(tactics)}")
    print(f"OSINT applications: {len(applications)}")
    print("="*80)


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Social Engineering - Hacking Systems, Nations, and Societies By Michael Erbschloe.pdf"
    analyze_social_engineering_pdf(pdf_path)
