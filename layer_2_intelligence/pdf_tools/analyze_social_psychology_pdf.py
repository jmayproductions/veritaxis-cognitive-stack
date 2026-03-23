"""
Analyze Social Psychology PDF for OSINT/HUMINT applications
"""

import PyPDF2
from dataclasses import dataclass
from typing import List, Set
import re


@dataclass
class PDFAnalysis:
    """Analysis results"""
    total_pages: int
    total_chars: int
    
    # Key topics
    social_influence_mentions: int
    persuasion_mentions: int
    conformity_mentions: int
    obedience_mentions: int
    group_behavior_mentions: int
    attitude_change_mentions: int
    deception_mentions: int
    
    # OSINT relevant
    online_behavior_mentions: int
    social_media_mentions: int
    influence_operations_mentions: int
    propaganda_mentions: int
    
    # HUMINT relevant
    interrogation_mentions: int
    manipulation_mentions: int
    trust_mentions: int
    credibility_mentions: int
    
    # Behavioral
    cognitive_bias_mentions: int
    behavioral_prediction_mentions: int
    
    # Identified techniques
    psychological_techniques: List[str]
    osint_applications: List[str]
    humint_applications: List[str]


def analyze_pdf(pdf_path: str) -> PDFAnalysis:
    """Extract and analyze PDF content"""
    
    print(f"Analyzing: {pdf_path}")
    print("Extracting text from PDF...")
    
    text = ""
    page_count = 0
    
    with open(pdf_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        page_count = len(pdf_reader.pages)
        
        print(f"Total pages: {page_count}")
        
        for i, page in enumerate(pdf_reader.pages):
            if i % 50 == 0:
                print(f"Processing page {i}/{page_count}...")
            text += page.extract_text()
    
    print(f"✓ Extraction complete: {len(text)} characters\n")
    
    text_lower = text.lower()
    
    # Count key topics
    analysis = PDFAnalysis(
        total_pages=page_count,
        total_chars=len(text),
        
        social_influence_mentions=text_lower.count('social influence'),
        persuasion_mentions=text_lower.count('persuasion'),
        conformity_mentions=text_lower.count('conformity'),
        obedience_mentions=text_lower.count('obedience'),
        group_behavior_mentions=text_lower.count('group behavior') + text_lower.count('group dynamics'),
        attitude_change_mentions=text_lower.count('attitude change'),
        deception_mentions=text_lower.count('deception'),
        
        online_behavior_mentions=text_lower.count('online') + text_lower.count('internet behavior'),
        social_media_mentions=text_lower.count('social media') + text_lower.count('facebook') + text_lower.count('twitter'),
        influence_operations_mentions=text_lower.count('influence campaign') + text_lower.count('influence operation'),
        propaganda_mentions=text_lower.count('propaganda'),
        
        interrogation_mentions=text_lower.count('interrogation'),
        manipulation_mentions=text_lower.count('manipulation'),
        trust_mentions=text_lower.count('trust'),
        credibility_mentions=text_lower.count('credibility'),
        
        cognitive_bias_mentions=text_lower.count('cognitive bias') + text_lower.count('bias'),
        behavioral_prediction_mentions=text_lower.count('predict') + text_lower.count('behavioral pattern'),
        
        psychological_techniques=[],
        osint_applications=[],
        humint_applications=[]
    )
    
    # Identify psychological techniques
    techniques = []
    
    if analysis.persuasion_mentions > 50:
        techniques.append("Persuasion techniques (foot-in-door, door-in-face, reciprocity)")
    
    if analysis.conformity_mentions > 20:
        techniques.append("Conformity principles (social proof, normative influence)")
    
    if analysis.obedience_mentions > 20:
        techniques.append("Obedience to authority (Milgram principles)")
    
    if analysis.group_behavior_mentions > 30:
        techniques.append("Group dynamics (groupthink, polarization, deindividuation)")
    
    if analysis.cognitive_bias_mentions > 100:
        techniques.append("Cognitive biases (confirmation, availability, anchoring)")
    
    if analysis.attitude_change_mentions > 20:
        techniques.append("Attitude change mechanisms (cognitive dissonance, elaboration)")
    
    if 'foot-in-the-door' in text_lower or 'foot in the door' in text_lower:
        techniques.append("Foot-in-the-door technique")
    
    if 'door-in-the-face' in text_lower or 'door in the face' in text_lower:
        techniques.append("Door-in-the-face technique")
    
    if 'social proof' in text_lower:
        techniques.append("Social proof principle")
    
    if 'cognitive dissonance' in text_lower:
        techniques.append("Cognitive dissonance theory")
    
    if 'groupthink' in text_lower:
        techniques.append("Groupthink phenomena")
    
    if 'attribution' in text_lower:
        techniques.append("Attribution theory (fundamental attribution error)")
    
    if 'stereotyp' in text_lower:
        techniques.append("Stereotyping and prejudice mechanisms")
    
    if 'reciproc' in text_lower:
        techniques.append("Reciprocity norm")
    
    analysis.psychological_techniques = techniques
    
    # OSINT applications
    osint_apps = []
    
    if analysis.online_behavior_mentions > 10 or analysis.social_media_mentions > 10:
        osint_apps.append("Social media behavior analysis and prediction")
    
    if analysis.group_behavior_mentions > 30:
        osint_apps.append("Online group dynamics and echo chamber detection")
    
    if analysis.persuasion_mentions > 50:
        osint_apps.append("Influence operation detection and analysis")
    
    if analysis.propaganda_mentions > 5:
        osint_apps.append("Propaganda technique identification")
    
    if analysis.cognitive_bias_mentions > 100:
        osint_apps.append("Cognitive bias exploitation in disinformation")
    
    osint_apps.append("Behavioral profiling from public online activity")
    osint_apps.append("Social network influence mapping")
    osint_apps.append("Attitude prediction from digital footprints")
    
    analysis.osint_applications = osint_apps
    
    # HUMINT applications
    humint_apps = []
    
    if analysis.persuasion_mentions > 50:
        humint_apps.append("Agent recruitment persuasion strategies")
        humint_apps.append("Elicitation technique optimization")
    
    if analysis.trust_mentions > 50:
        humint_apps.append("Trust-building in agent relationships")
    
    if analysis.conformity_mentions > 20:
        humint_apps.append("Conformity pressure in recruitment")
    
    if analysis.manipulation_mentions > 10:
        humint_apps.append("Detection of manipulation attempts")
    
    if analysis.credibility_mentions > 20:
        humint_apps.append("Source credibility assessment")
    
    if analysis.deception_mentions > 10:
        humint_apps.append("Deception detection in interviews")
    
    humint_apps.append("Psychological profiling of targets")
    humint_apps.append("Rapport-building techniques")
    humint_apps.append("Resistance to interrogation understanding")
    
    analysis.humint_applications = humint_apps
    
    return analysis


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\SOCIAL PSYCHOLOGY, 13e - David G. Myers.pdf"
    
    analysis = analyze_pdf(pdf_path)
    
    print("=" * 80)
    print("SOCIAL PSYCHOLOGY PDF ANALYSIS")
    print("=" * 80)
    
    print(f"\nDocument Statistics:")
    print(f"  Pages: {analysis.total_pages}")
    print(f"  Characters: {analysis.total_chars:,}")
    
    print(f"\n{'=' * 80}")
    print("KEY TOPIC MENTIONS")
    print("=" * 80)
    print(f"  Social Influence: {analysis.social_influence_mentions}")
    print(f"  Persuasion: {analysis.persuasion_mentions}")
    print(f"  Conformity: {analysis.conformity_mentions}")
    print(f"  Obedience: {analysis.obedience_mentions}")
    print(f"  Group Behavior: {analysis.group_behavior_mentions}")
    print(f"  Attitude Change: {analysis.attitude_change_mentions}")
    print(f"  Cognitive Bias: {analysis.cognitive_bias_mentions}")
    print(f"  Deception: {analysis.deception_mentions}")
    
    print(f"\n{'=' * 80}")
    print("OSINT-RELEVANT TOPICS")
    print("=" * 80)
    print(f"  Online Behavior: {analysis.online_behavior_mentions}")
    print(f"  Social Media: {analysis.social_media_mentions}")
    print(f"  Propaganda: {analysis.propaganda_mentions}")
    
    print(f"\n{'=' * 80}")
    print("HUMINT-RELEVANT TOPICS")
    print("=" * 80)
    print(f"  Trust: {analysis.trust_mentions}")
    print(f"  Credibility: {analysis.credibility_mentions}")
    print(f"  Manipulation: {analysis.manipulation_mentions}")
    print(f"  Interrogation: {analysis.interrogation_mentions}")
    
    print(f"\n{'=' * 80}")
    print(f"PSYCHOLOGICAL TECHNIQUES IDENTIFIED ({len(analysis.psychological_techniques)})")
    print("=" * 80)
    for tech in analysis.psychological_techniques:
        print(f"  • {tech}")
    
    print(f"\n{'=' * 80}")
    print(f"OSINT APPLICATIONS ({len(analysis.osint_applications)})")
    print("=" * 80)
    for app in analysis.osint_applications:
        print(f"  • {app}")
    
    print(f"\n{'=' * 80}")
    print(f"HUMINT APPLICATIONS ({len(analysis.humint_applications)})")
    print("=" * 80)
    for app in analysis.humint_applications:
        print(f"  • {app}")
    
    print(f"\n{'=' * 80}")
    print("VALUE ASSESSMENT")
    print("=" * 80)
    
    if analysis.persuasion_mentions > 50 and analysis.cognitive_bias_mentions > 100:
        print("Value Rating: VERY HIGH")
        print("Automation Potential: 80%")
        print("\nThis textbook provides foundational psychology for:")
        print("  ✓ Understanding influence operations")
        print("  ✓ Agent recruitment psychology")
        print("  ✓ Behavioral prediction models")
        print("  ✓ Social engineering defenses")
        print("  ✓ Group behavior analysis")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDED MODULES TO BUILD")
    print("=" * 80)
    
    modules = []
    
    if analysis.persuasion_mentions > 50:
        modules.append("Persuasion Technique Analyzer - Identify persuasion tactics in communications")
    
    if analysis.cognitive_bias_mentions > 100:
        modules.append("Cognitive Bias Exploitation Detector - Detect bias manipulation in content")
    
    if analysis.group_behavior_mentions > 30:
        modules.append("Group Dynamics Analyzer - Model online group polarization and influence")
    
    if analysis.social_influence_mentions > 20:
        modules.append("Social Influence Mapper - Track influence spread in networks")
    
    modules.append("Psychological Profile Generator - Build psychological profiles from behavior")
    
    for i, module in enumerate(modules, 1):
        print(f"  {i}. {module}")
    
    print(f"\n✓ Analysis complete")
