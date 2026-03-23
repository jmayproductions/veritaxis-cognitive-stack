"""
Analyze Oxford Dictionary of Finance and Banking PDF
Focus: Financial networks, shell companies, money laundering, forensic finance
"""

import PyPDF2
import re
from collections import Counter

def analyze_finance_dictionary_pdf(pdf_path):
    """Extract and analyze financial intelligence value"""
    
    print("="*80)
    print("OXFORD DICTIONARY OF FINANCE AND BANKING - ANALYSIS")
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
    
    # Financial crime and forensic terms
    print("\n" + "="*80)
    print("FINANCIAL CRIME & FORENSIC INTELLIGENCE TERMS")
    print("="*80)
    
    crime_terms = {
        # Money laundering
        "money laundering": len(re.findall(r'\bmoney laundering\b', full_text, re.I)),
        "laundering": len(re.findall(r'\blaundering\b', full_text, re.I)),
        "smurfing": len(re.findall(r'\bsmurfing\b', full_text, re.I)),
        "structuring": len(re.findall(r'\bstructuring\b', full_text, re.I)),
        
        # Shell companies and fronts
        "shell company": len(re.findall(r'\bshell company\b', full_text, re.I)),
        "shell corporation": len(re.findall(r'\bshell corporation\b', full_text, re.I)),
        "front company": len(re.findall(r'\bfront company\b', full_text, re.I)),
        "nominee": len(re.findall(r'\bnominee\b', full_text, re.I)),
        "beneficial owner": len(re.findall(r'\bbeneficial owner\b', full_text, re.I)),
        
        # Offshore and tax havens
        "offshore": len(re.findall(r'\boffshore\b', full_text, re.I)),
        "tax haven": len(re.findall(r'\btax haven\b', full_text, re.I)),
        "secrecy jurisdiction": len(re.findall(r'\bsecrecy jurisdiction\b', full_text, re.I)),
        
        # Fraud
        "fraud": len(re.findall(r'\bfraud\b', full_text, re.I)),
        "embezzlement": len(re.findall(r'\bembezzlement\b', full_text, re.I)),
        "forgery": len(re.findall(r'\bforgery\b', full_text, re.I)),
        "Ponzi": len(re.findall(r'\bPonzi\b', full_text, re.I)),
        
        # Financial structures
        "trust": len(re.findall(r'\btrust\b', full_text, re.I)),
        "foundation": len(re.findall(r'\bfoundation\b', full_text, re.I)),
        "holding company": len(re.findall(r'\bholding company\b', full_text, re.I)),
        "subsidiary": len(re.findall(r'\bsubsidiary\b', full_text, re.I)),
        "parent company": len(re.findall(r'\bparent company\b', full_text, re.I)),
        
        # Transactions and transfers
        "wire transfer": len(re.findall(r'\bwire transfer\b', full_text, re.I)),
        "transfer": len(re.findall(r'\btransfer\b', full_text, re.I)),
        "transaction": len(re.findall(r'\btransaction\b', full_text, re.I)),
        "correspondent bank": len(re.findall(r'\bcorrespondent bank\b', full_text, re.I)),
        
        # Compliance and regulation
        "KYC": len(re.findall(r'\bKYC\b', full_text)),
        "know your customer": len(re.findall(r'\bknow your customer\b', full_text, re.I)),
        "due diligence": len(re.findall(r'\bdue diligence\b', full_text, re.I)),
        "AML": len(re.findall(r'\bAML\b', full_text)),
        "anti-money laundering": len(re.findall(r'\banti-money laundering\b', full_text, re.I)),
        "suspicious transaction": len(re.findall(r'\bsuspicious transaction\b', full_text, re.I)),
        
        # Financial instruments
        "derivative": len(re.findall(r'\bderivative\b', full_text, re.I)),
        "swap": len(re.findall(r'\bswap\b', full_text, re.I)),
        "option": len(re.findall(r'\boption\b', full_text, re.I)),
        "futures": len(re.findall(r'\bfutures\b', full_text, re.I)),
    }
    
    sorted_crime = sorted(crime_terms.items(), key=lambda x: x[1], reverse=True)
    
    print("\nFINANCIAL CRIME TERMS:")
    for term, count in sorted_crime[:15]:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Network analysis terms
    print("\n" + "="*80)
    print("NETWORK & STRUCTURE ANALYSIS TERMS")
    print("="*80)
    
    network_terms = {
        "network": len(re.findall(r'\bnetwork\b', full_text, re.I)),
        "chain": len(re.findall(r'\bchain\b', full_text, re.I)),
        "intermediary": len(re.findall(r'\bintermediary\b', full_text, re.I)),
        "layering": len(re.findall(r'\blayering\b', full_text, re.I)),
        "placement": len(re.findall(r'\bplacement\b', full_text, re.I)),
        "integration": len(re.findall(r'\bintegration\b', full_text, re.I)),
        "complex structure": len(re.findall(r'\bcomplex structure\b', full_text, re.I)),
        "corporate structure": len(re.findall(r'\bcorporate structure\b', full_text, re.I)),
        "ownership structure": len(re.findall(r'\bownership structure\b', full_text, re.I)),
    }
    
    sorted_network = sorted(network_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_network:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Banking and institutional terms
    print("\n" + "="*80)
    print("BANKING & INSTITUTIONAL TERMS (Sample)")
    print("="*80)
    
    banking_terms = {
        "bank": len(re.findall(r'\bbank\b', full_text, re.I)),
        "account": len(re.findall(r'\baccount\b', full_text, re.I)),
        "deposit": len(re.findall(r'\bdeposit\b', full_text, re.I)),
        "credit": len(re.findall(r'\bcredit\b', full_text, re.I)),
        "loan": len(re.findall(r'\bloan\b', full_text, re.I)),
        "investment": len(re.findall(r'\binvestment\b', full_text, re.I)),
    }
    
    for term, count in sorted(banking_terms.items(), key=lambda x: x[1], reverse=True)[:6]:
        print(f"  {term:25s} {count:4d} mentions")
    
    # OSINT/Financial Intelligence applications
    print("\n" + "="*80)
    print("FINANCIAL INTELLIGENCE APPLICATIONS")
    print("="*80)
    
    applications = []
    
    if crime_terms["shell company"] > 0 or crime_terms["nominee"] > 5:
        applications.append("Shell company identification and ownership tracing")
    
    if crime_terms["beneficial owner"] > 0:
        applications.append("Beneficial ownership analysis")
    
    if crime_terms["offshore"] > 10 or crime_terms["tax haven"] > 0:
        applications.append("Offshore structure mapping")
    
    if crime_terms["holding company"] > 5 or crime_terms["subsidiary"] > 10:
        applications.append("Corporate structure network analysis")
    
    if crime_terms["wire transfer"] > 0 or crime_terms["transfer"] > 50:
        applications.append("Transaction flow analysis")
    
    if crime_terms["money laundering"] > 0 or crime_terms["laundering"] > 0:
        applications.append("Money laundering pattern detection")
    
    if crime_terms["fraud"] > 5:
        applications.append("Financial fraud detection")
    
    if crime_terms["correspondent bank"] > 0:
        applications.append("Banking network mapping")
    
    if crime_terms["due diligence"] > 3:
        applications.append("Enhanced due diligence processes")
    
    for i, app in enumerate(applications, 1):
        print(f"{i}. {app}")
    
    # Assess dictionary vs narrative value
    print("\n" + "="*80)
    print("CONTENT TYPE ASSESSMENT")
    print("="*80)
    
    # Check if it's a dictionary (definitions) vs narrative (techniques)
    definition_markers = len(re.findall(r'\bn\s+1\.', full_text))  # "n 1." pattern
    definition_markers += len(re.findall(r'\badj\.', full_text))  # "adj." pattern
    definition_markers += len(re.findall(r'\bv\.\s+1\.', full_text))  # "v. 1." pattern
    
    print(f"Definition markers found: {definition_markers}")
    
    if definition_markers > 100:
        content_type = "DICTIONARY - Terminology reference"
        practical_value = "Provides terminology and concepts, not analytical techniques"
    else:
        content_type = "NARRATIVE - Methodology guide"
        practical_value = "Provides techniques and procedures"
    
    print(f"Content Type: {content_type}")
    print(f"Practical Value: {practical_value}")
    
    # Value assessment
    print("\n" + "="*80)
    print("VALUE ASSESSMENT FOR FINANCIAL NETWORK ANALYSIS")
    print("="*80)
    
    # Score components
    terminology_score = 0
    if crime_terms["shell company"] > 0:
        terminology_score += 15
    if crime_terms["beneficial owner"] > 0:
        terminology_score += 10
    if crime_terms["offshore"] > 10:
        terminology_score += 10
    if crime_terms["money laundering"] > 0:
        terminology_score += 15
    if crime_terms["nominee"] > 5:
        terminology_score += 10
    if crime_terms["holding company"] > 5:
        terminology_score += 10
    
    methodology_score = 0
    if network_terms["layering"] > 3:
        methodology_score += 20  # Money laundering stages
    if network_terms["ownership structure"] > 2:
        methodology_score += 15
    if crime_terms["due diligence"] > 5:
        methodology_score += 15
    
    # Dictionary penalty (less actionable than methodology guides)
    if definition_markers > 100:
        methodology_penalty = -30
        print(f"Terminology Score: {terminology_score}/100")
        print(f"Methodology Score: {methodology_score}/100")
        print(f"Dictionary Penalty: {methodology_penalty}/100")
        total_value = max(0, terminology_score + methodology_score + methodology_penalty)
    else:
        print(f"Terminology Score: {terminology_score}/100")
        print(f"Methodology Score: {methodology_score}/100")
        total_value = terminology_score + methodology_score
    
    print(f"\nNet Value: {total_value}/100")
    
    if total_value >= 70:
        value_rating = "VERY HIGH - Build modules"
    elif total_value >= 50:
        value_rating = "HIGH - Build 2-3 modules"
    elif total_value >= 30:
        value_rating = "MODERATE - Reference material"
    elif total_value >= 15:
        value_rating = "LOW - Terminology only"
    else:
        value_rating = "MINIMAL - Limited value"
    
    print(f"Value Rating: {value_rating}")
    
    # Module recommendations
    print("\n" + "="*80)
    print("MODULE RECOMMENDATIONS")
    print("="*80)
    
    if total_value >= 50:
        print("\n✅ RECOMMENDED: Build financial intelligence modules")
        print("\nSuggested Modules:")
        
        modules = []
        
        if crime_terms["shell company"] > 0 or crime_terms["nominee"] > 5:
            modules.append(
                "1. Shell Company Detector - Identify shell/front companies in networks"
            )
        
        if crime_terms["beneficial owner"] > 0 or crime_terms["nominee"] > 5:
            modules.append(
                "2. Ownership Network Tracer - Map beneficial ownership through layers"
            )
        
        if crime_terms["money laundering"] > 0 or network_terms["layering"] > 0:
            modules.append(
                "3. Money Laundering Pattern Detector - Identify placement/layering/integration"
            )
        
        if crime_terms["offshore"] > 10:
            modules.append(
                "4. Offshore Structure Analyzer - Map tax haven structures"
            )
        
        if crime_terms["wire transfer"] > 0 or crime_terms["transaction"] > 50:
            modules.append(
                "5. Transaction Flow Analyzer - Track money movement patterns"
            )
        
        for module in modules[:5]:
            print(f"  {module}")
    
    elif total_value >= 30:
        print("\n📚 REFERENCE VALUE: Use as terminology guide")
        print("   Good for understanding financial terms")
        print("   Limited procedural/analytical value")
        print("   Consider pairing with investigative finance manual")
    
    else:
        print("\n❌ NOT RECOMMENDED: Insufficient analytical value")
    
    # Automation potential
    print("\n" + "="*80)
    print("AUTOMATION POTENTIAL")
    print("="*80)
    
    if total_value >= 50:
        auto_score = 60
        print(f"Automation Score: {auto_score}%")
        print("  ✓ Pattern matching for shell companies")
        print("  ✓ Network graph analysis for ownership")
        print("  ✓ Transaction flow modeling")
        print("  ✓ Anomaly detection in financial structures")
    elif total_value >= 30:
        auto_score = 30
        print(f"Automation Score: {auto_score}%")
        print("  ⚠️  Terminology extraction possible")
        print("  ⚠️  Limited procedural automation")
    else:
        auto_score = 10
        print(f"Automation Score: {auto_score}%")
        print("  ❌ Insufficient actionable content")
    
    print("\n" + "="*80)
    print(f"Analysis complete: {num_pages} pages, {len(full_text):,} characters")
    print(f"Financial crime terms found: {sum(1 for c in crime_terms.values() if c > 0)}/{len(crime_terms)}")
    print(f"Applications identified: {len(applications)}")
    print("="*80)
    
    return {
        "value": total_value,
        "rating": value_rating,
        "content_type": content_type,
        "applications": len(applications),
        "automation": auto_score
    }


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Smullen J. Oxford Dictionary of Finance and Banking 3ed 2005.pdf"
    result = analyze_finance_dictionary_pdf(pdf_path)
