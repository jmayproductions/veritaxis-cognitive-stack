"""
PDF Text Extraction and Analysis: MI5 Spies, Lies & Whisleblowers
==================================================================

Analyzes PDF content to identify techniques for intelligence operations modules.
"""

import PyPDF2
import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Set
from collections import Counter

@dataclass
class PDFAnalysis:
    """Analysis results from PDF"""
    total_pages: int
    total_chars: int
    
    # Key topics
    counterintelligence_mentions: int
    surveillance_mentions: int
    vetting_mentions: int
    security_mentions: int
    deception_mentions: int
    mole_mentions: int
    double_agent_mentions: int
    penetration_mentions: int
    
    # Techniques identified
    ci_techniques: List[str]
    investigation_methods: List[str]
    security_procedures: List[str]
    
    # Intelligence value
    intelligence_value: str
    automation_potential: int
    recommended_modules: List[str]


def extract_pdf_text(pdf_path: str) -> tuple[str, int]:
    """Extract all text from PDF"""
    full_text = ""
    page_count = 0
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            page_count = len(pdf_reader.pages)
            
            print(f"Extracting text from {page_count} pages...")
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                if page_num % 50 == 0:
                    print(f"  Processed {page_num}/{page_count} pages...")
                
                text = page.extract_text()
                full_text += text + "\n"
            
            print(f"✓ Extraction complete: {len(full_text)} characters")
            
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return "", 0
    
    return full_text, page_count


def analyze_mi5_pdf(text: str, page_count: int) -> PDFAnalysis:
    """Analyze MI5 text for intelligence techniques"""
    
    text_lower = text.lower()
    
    # Count key topics
    counterintelligence = len(re.findall(r'\bcounteri?ntelligence\b', text_lower))
    surveillance = len(re.findall(r'\bsurveillance\b', text_lower))
    vetting = len(re.findall(r'\bvetting\b', text_lower))
    security = len(re.findall(r'\bsecurity\b', text_lower))
    deception = len(re.findall(r'\bdeception\b', text_lower))
    mole = len(re.findall(r'\bmole\b', text_lower))
    double_agent = len(re.findall(r'\bdouble.?agent\b', text_lower))
    penetration = len(re.findall(r'\bpenetration\b', text_lower))
    
    # Identify counterintelligence techniques
    ci_techniques = []
    investigation_methods = []
    security_procedures = []
    
    # CI techniques patterns
    if re.search(r'mole.{1,50}hunt', text_lower):
        ci_techniques.append("Mole hunting")
    if re.search(r'double.?agent', text_lower):
        ci_techniques.append("Double agent operations")
    if re.search(r'penetration.{1,50}(test|operation)', text_lower):
        ci_techniques.append("Penetration testing")
    if re.search(r'leak.{1,50}investigation', text_lower):
        ci_techniques.append("Leak investigation")
    if re.search(r'security.{1,50}(clearance|vetting)', text_lower):
        ci_techniques.append("Security vetting")
    if re.search(r'polygraph|lie.?detector', text_lower):
        ci_techniques.append("Polygraph testing")
    if re.search(r'(background|security).{1,50}check', text_lower):
        ci_techniques.append("Background investigations")
    if re.search(r'compartment', text_lower):
        ci_techniques.append("Compartmentalization")
    if re.search(r'need.?to.?know', text_lower):
        ci_techniques.append("Need-to-know access control")
    if re.search(r'surveillance.{1,50}detection', text_lower):
        ci_techniques.append("Surveillance detection")
    
    # Investigation methods
    if re.search(r'interrogation', text_lower):
        investigation_methods.append("Interrogation techniques")
    if re.search(r'debriefing', text_lower):
        investigation_methods.append("Debriefing procedures")
    if re.search(r'(interview|questioning).{1,50}technique', text_lower):
        investigation_methods.append("Interview techniques")
    if re.search(r'polygraph', text_lower):
        investigation_methods.append("Polygraph examination")
    if re.search(r'document.{1,50}analysis', text_lower):
        investigation_methods.append("Document analysis")
    if re.search(r'timeline.{1,50}analysis', text_lower):
        investigation_methods.append("Timeline reconstruction")
    if re.search(r'pattern.{1,50}analysis', text_lower):
        investigation_methods.append("Pattern analysis")
    
    # Security procedures
    if re.search(r'clearance.{1,50}process', text_lower):
        security_procedures.append("Clearance processing")
    if re.search(r'access.{1,50}control', text_lower):
        security_procedures.append("Access control")
    if re.search(r'secure.{1,50}facility', text_lower):
        security_procedures.append("Facility security")
    if re.search(r'classified.{1,50}(material|document)', text_lower):
        security_procedures.append("Classified material handling")
    if re.search(r'operational.{1,50}security', text_lower):
        security_procedures.append("Operational security (OPSEC)")
    
    # Determine intelligence value
    total_mentions = (counterintelligence + surveillance + vetting + 
                     security + deception + mole + double_agent + penetration)
    
    if total_mentions > 200:
        value = "VERY HIGH"
        automation = 85
    elif total_mentions > 100:
        value = "HIGH"
        automation = 70
    elif total_mentions > 50:
        value = "MEDIUM"
        automation = 50
    else:
        value = "LOW"
        automation = 30
    
    # Recommended modules
    recommendations = []
    
    if mole > 10 or counterintelligence > 50:
        recommendations.append("Mole Detection Engine - Pattern analysis for insider threats")
    
    if vetting > 20 or security > 100:
        recommendations.append("Security Vetting System - Background investigation automation")
    
    if double_agent > 10:
        recommendations.append("Double Agent Handler - Management of turned agents")
    
    if deception > 20:
        recommendations.append("Deception Detection Engine - Interview/interrogation analysis")
    
    if penetration > 15:
        recommendations.append("Penetration Assessment Tool - Security vulnerability testing")
    
    return PDFAnalysis(
        total_pages=page_count,
        total_chars=len(text),
        counterintelligence_mentions=counterintelligence,
        surveillance_mentions=surveillance,
        vetting_mentions=vetting,
        security_mentions=security,
        deception_mentions=deception,
        mole_mentions=mole,
        double_agent_mentions=double_agent,
        penetration_mentions=penetration,
        ci_techniques=ci_techniques,
        investigation_methods=investigation_methods,
        security_procedures=security_procedures,
        intelligence_value=value,
        automation_potential=automation,
        recommended_modules=recommendations
    )


def main():
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Spies, Lies & Whisleblowers MI5 - Staycare Mngmt.pdf"
    
    print("=" * 80)
    print("MI5 SPIES, LIES & WHISLEBLOWERS - Intelligence Analysis")
    print("=" * 80)
    print(f"\nAnalyzing: {Path(pdf_path).name}")
    print()
    
    # Extract text
    text, page_count = extract_pdf_text(pdf_path)
    
    if not text:
        print("Failed to extract text from PDF")
        return
    
    # Analyze
    print("\nAnalyzing content for counterintelligence techniques...")
    analysis = analyze_mi5_pdf(text, page_count)
    
    # Display results
    print("\n" + "=" * 80)
    print("ANALYSIS RESULTS")
    print("=" * 80)
    
    print(f"\nDocument Statistics:")
    print(f"  Pages: {analysis.total_pages}")
    print(f"  Characters: {analysis.total_chars:,}")
    
    print(f"\nKey Topic Mentions:")
    print(f"  Counterintelligence: {analysis.counterintelligence_mentions}")
    print(f"  Surveillance: {analysis.surveillance_mentions}")
    print(f"  Security Vetting: {analysis.vetting_mentions}")
    print(f"  Security: {analysis.security_mentions}")
    print(f"  Deception: {analysis.deception_mentions}")
    print(f"  Mole/Insider Threat: {analysis.mole_mentions}")
    print(f"  Double Agent: {analysis.double_agent_mentions}")
    print(f"  Penetration: {analysis.penetration_mentions}")
    
    print(f"\nCounterIntelligence Techniques Identified ({len(analysis.ci_techniques)}):")
    for technique in analysis.ci_techniques:
        print(f"  • {technique}")
    
    print(f"\nInvestigation Methods Identified ({len(analysis.investigation_methods)}):")
    for method in analysis.investigation_methods:
        print(f"  • {method}")
    
    print(f"\nSecurity Procedures Identified ({len(analysis.security_procedures)}):")
    for procedure in analysis.security_procedures:
        print(f"  • {procedure}")
    
    print(f"\n" + "=" * 80)
    print("INTELLIGENCE VALUE ASSESSMENT")
    print("=" * 80)
    print(f"\nValue Rating: {analysis.intelligence_value}")
    print(f"Automation Potential: {analysis.automation_potential}%")
    
    print(f"\nRecommended Modules to Build ({len(analysis.recommended_modules)}):")
    for i, rec in enumerate(analysis.recommended_modules, 1):
        print(f"  {i}. {rec}")
    
    print("\n" + "=" * 80)
    print("ASSESSMENT SUMMARY")
    print("=" * 80)
    
    total_mentions = (analysis.counterintelligence_mentions + 
                     analysis.surveillance_mentions + 
                     analysis.vetting_mentions +
                     analysis.mole_mentions +
                     analysis.double_agent_mentions +
                     analysis.penetration_mentions)
    
    print(f"\nThis document contains {total_mentions} counterintelligence-related mentions")
    print(f"across {analysis.total_pages} pages.")
    
    if analysis.intelligence_value in ["VERY HIGH", "HIGH"]:
        print(f"\n✓ EXCELLENT source for building counterintelligence modules")
        print(f"  Focus areas: Mole detection, security vetting, insider threat analysis")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
