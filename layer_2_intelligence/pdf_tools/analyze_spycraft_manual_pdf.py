"""
Spycraft Manual Analysis for Intelligence Operations Module

Analyzes "Spycraft Manual.pdf" to extract operational techniques
for intelligence gathering, tradecraft, and OSINT automation.
"""

import PyPDF2
from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Any
from enum import Enum


class OperationalTechnique(Enum):
    """Types of intelligence techniques"""
    SURVEILLANCE = "surveillance"
    COUNTER_SURVEILLANCE = "counter_surveillance"
    DEAD_DROP = "dead_drop"
    BRUSH_PASS = "brush_pass"
    SAFE_HOUSE = "safe_house"
    COVER_IDENTITY = "cover_identity"
    CRYPTOGRAPHY = "cryptography"
    SIGNAL_INTELLIGENCE = "signal_intelligence"
    HUMAN_INTELLIGENCE = "human_intelligence"
    ELICITATION = "elicitation"
    RECRUITMENT = "recruitment"
    TRADECRAFT = "tradecraft"


@dataclass
class TechniqueExtraction:
    """Extracted intelligence technique"""
    technique_type: OperationalTechnique
    name: str
    description: str
    automation_potential: float  # 0-1
    osint_application: str
    implementation_notes: str


def extract_pdf_content(pdf_path: str) -> str:
    """Extract text from PDF"""
    print(f"Reading PDF: {pdf_path}")
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            num_pages = len(pdf_reader.pages)
            
            print(f"Total pages: {num_pages}")
            
            # Extract all text
            full_text = ""
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                full_text += text + "\n"
            
            print(f"Extracted {len(full_text)} characters")
            return full_text
    
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""


def analyze_spycraft_content(content: str) -> Dict[str, Any]:
    """Analyze content for intelligence techniques"""
    
    # Keywords to search for
    technique_keywords = {
        "surveillance": ["surveillance", "tail", "follow", "watch", "observe", "monitor"],
        "counter_surveillance": ["counter-surveillance", "detection", "SDR", "surveillance detection route"],
        "dead_drop": ["dead drop", "hiding place", "cache", "concealment"],
        "communication": ["communication", "signal", "message", "cipher", "code"],
        "tradecraft": ["tradecraft", "methodology", "technique", "procedure"],
        "elicitation": ["elicitation", "social engineering", "questioning", "interview"],
        "recruitment": ["recruitment", "asset", "agent", "source"],
        "cover": ["cover", "legend", "identity", "alias"],
        "cryptography": ["encryption", "decrypt", "cipher", "cryptography", "code"],
        "intelligence": ["intelligence", "HUMINT", "SIGINT", "OSINT", "collection"]
    }
    
    content_lower = content.lower()
    
    # Count occurrences
    keyword_counts = {}
    for category, keywords in technique_keywords.items():
        count = sum(content_lower.count(kw) for kw in keywords)
        keyword_counts[category] = count
    
    # Extract key sections
    sections = []
    lines = content.split('\n')
    
    for i, line in enumerate(lines):
        # Look for chapter/section headers
        if any(keyword in line.lower() for keywords in technique_keywords.values() for keyword in keywords):
            if len(line) < 100:  # Likely a header
                sections.append({
                    'line_num': i,
                    'header': line.strip(),
                    'context': '\n'.join(lines[max(0, i-2):min(len(lines), i+10)])
                })
    
    analysis = {
        'total_chars': len(content),
        'keyword_counts': keyword_counts,
        'sections_identified': len(sections),
        'top_categories': sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:10],
        'sample_sections': sections[:20]  # First 20 sections
    }
    
    return analysis


def generate_intelligence_assessment(analysis: Dict[str, Any]) -> List[TechniqueExtraction]:
    """Generate assessment of buildable intelligence modules"""
    
    techniques = []
    
    # Based on keyword frequency, suggest modules
    top_categories = analysis['top_categories']
    
    for category, count in top_categories:
        if count < 5:  # Skip if not enough content
            continue
        
        if category == "surveillance":
            techniques.append(TechniqueExtraction(
                technique_type=OperationalTechnique.SURVEILLANCE,
                name="Surveillance Detection Engine",
                description="Automated surveillance pattern detection, tail recognition, pattern-of-life analysis",
                automation_potential=0.85,
                osint_application="Social media timeline analysis, location pattern detection, meeting frequency",
                implementation_notes="Track location patterns, detect anomalous behavior, identify surveillance teams"
            ))
        
        elif category == "counter_surveillance":
            techniques.append(TechniqueExtraction(
                technique_type=OperationalTechnique.COUNTER_SURVEILLANCE,
                name="Counter-Surveillance Module",
                description="SDR route planning, detection of followers, evasion techniques",
                automation_potential=0.70,
                osint_application="Detect coordinated social media monitoring, identify troll farms",
                implementation_notes="Pattern recognition for coordinated accounts, timing analysis"
            ))
        
        elif category == "communication":
            techniques.append(TechniqueExtraction(
                technique_type=OperationalTechnique.CRYPTOGRAPHY,
                name="Signal Analysis Engine",
                description="Communication pattern analysis, encryption detection, steganography",
                automation_potential=0.90,
                osint_application="Detect covert channels in social media, analyze communication patterns",
                implementation_notes="Frequency analysis, traffic pattern detection, metadata extraction"
            ))
        
        elif category == "elicitation":
            techniques.append(TechniqueExtraction(
                technique_type=OperationalTechnique.ELICITATION,
                name="Elicitation Technique Detector",
                description="Recognize elicitation attempts, social engineering detection",
                automation_potential=0.75,
                osint_application="Detect phishing campaigns, identify information gathering attempts",
                implementation_notes="NLP analysis of conversation patterns, question clustering"
            ))
        
        elif category == "tradecraft":
            techniques.append(TechniqueExtraction(
                technique_type=OperationalTechnique.TRADECRAFT,
                name="Tradecraft Pattern Analyzer",
                description="Identify operational patterns, recognize professional techniques",
                automation_potential=0.80,
                osint_application="Identify state-sponsored operations, detect professional APTs",
                implementation_notes="Signature detection, TTPs (Tactics, Techniques, Procedures) matching"
            ))
        
        elif category == "intelligence":
            techniques.append(TechniqueExtraction(
                technique_type=OperationalTechnique.HUMAN_INTELLIGENCE,
                name="HUMINT Source Evaluator",
                description="Source credibility assessment, information triangulation",
                automation_potential=0.65,
                osint_application="Social media source verification, witness credibility scoring",
                implementation_notes="Cross-reference verification, bias detection, reliability metrics"
            ))
    
    return techniques


if __name__ == "__main__":
    print("=" * 80)
    print("SPYCRAFT MANUAL ANALYSIS")
    print("Extracting Intelligence Operations Techniques")
    print("=" * 80)
    
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Spycraft manual.pdf"
    
    # Extract content
    content = extract_pdf_content(pdf_path)
    
    if not content:
        print("\n❌ Failed to extract PDF content")
        exit(1)
    
    # Analyze
    print("\n" + "=" * 80)
    print("CONTENT ANALYSIS")
    print("=" * 80)
    
    analysis = analyze_spycraft_content(content)
    
    print(f"\nTotal Characters: {analysis['total_chars']:,}")
    print(f"Sections Identified: {analysis['sections_identified']}")
    
    print(f"\nTop Categories by Keyword Frequency:")
    for category, count in analysis['top_categories']:
        print(f"  {category:20} : {count:4} mentions")
    
    print(f"\nSample Sections Found:")
    for i, section in enumerate(analysis['sample_sections'][:10], 1):
        print(f"\n  {i}. Line {section['line_num']}: {section['header'][:80]}")
    
    # Generate intelligence assessment
    print("\n" + "=" * 80)
    print("INTELLIGENCE OPERATIONS MODULE ASSESSMENT")
    print("=" * 80)
    
    techniques = generate_intelligence_assessment(analysis)
    
    print(f"\nBuildable Modules: {len(techniques)}")
    
    for i, tech in enumerate(techniques, 1):
        print(f"\n{i}. {tech.name}")
        print(f"   Type: {tech.technique_type.value}")
        print(f"   Description: {tech.description}")
        print(f"   Automation Potential: {tech.automation_potential:.0%}")
        print(f"   OSINT Application: {tech.osint_application}")
        print(f"   Implementation: {tech.implementation_notes}")
    
    # Overall assessment
    print("\n" + "=" * 80)
    print("OVERALL ASSESSMENT")
    print("=" * 80)
    
    if len(techniques) >= 5:
        print("\n✅ HIGH VALUE - Sufficient content for intelligence operations module")
        print(f"   Recommended: Build {len(techniques)} specialized engines")
    elif len(techniques) >= 3:
        print("\n⚠️  MODERATE VALUE - Some useful content")
        print(f"   Recommended: Build {len(techniques)} core modules")
    else:
        print("\n❌ LOW VALUE - Limited actionable content")
    
    # Save detailed analysis
    output_file = "SPYCRAFT_INTELLIGENCE_ASSESSMENT.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Spycraft Manual Intelligence Assessment\n\n")
        f.write(f"**Analysis Date:** {analysis.get('analysis_date', 'N/A')}\n\n")
        f.write(f"**Total Content:** {analysis['total_chars']:,} characters\n\n")
        
        f.write("## Keyword Analysis\n\n")
        for category, count in analysis['top_categories']:
            f.write(f"- **{category}**: {count} mentions\n")
        
        f.write("\n## Buildable Intelligence Modules\n\n")
        for i, tech in enumerate(techniques, 1):
            f.write(f"### {i}. {tech.name}\n\n")
            f.write(f"- **Type:** {tech.technique_type.value}\n")
            f.write(f"- **Description:** {tech.description}\n")
            f.write(f"- **Automation Potential:** {tech.automation_potential:.0%}\n")
            f.write(f"- **OSINT Application:** {tech.osint_application}\n")
            f.write(f"- **Implementation:** {tech.implementation_notes}\n\n")
        
        f.write("\n## Sample Content Sections\n\n")
        for i, section in enumerate(analysis['sample_sections'][:15], 1):
            f.write(f"### Section {i} (Line {section['line_num']})\n")
            f.write(f"**Header:** {section['header']}\n\n")
            f.write("```\n")
            f.write(section['context'][:500])
            f.write("\n```\n\n")
    
    print(f"\n📄 Detailed assessment saved to: {output_file}")
    print("\n✅ Analysis complete")
