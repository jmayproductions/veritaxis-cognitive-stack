"""
Analyze LangChain Generative AI PDF
Focus: Does this help build LangChain OSINT applications?
"""

import PyPDF2
import re
from collections import Counter

def analyze_langchain_pdf(pdf_path):
    """Analyze LangChain book for OSINT application value"""
    
    print("="*80)
    print("GENERATIVE AI WITH LANGCHAIN - OSINT Analysis")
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
    
    # LangChain core concepts
    print("\n" + "="*80)
    print("LANGCHAIN CORE CONCEPTS")
    print("="*80)
    
    langchain_terms = {
        "LangChain": len(re.findall(r'\bLangChain\b', full_text, re.I)),
        "chain": len(re.findall(r'\bchain\b', full_text, re.I)),
        "agent": len(re.findall(r'\bagent\b', full_text, re.I)),
        "tool": len(re.findall(r'\btool\b', full_text, re.I)),
        "retriever": len(re.findall(r'\bretriever\b', full_text, re.I)),
        "embedding": len(re.findall(r'\bembedding\b', full_text, re.I)),
        "vector store": len(re.findall(r'\bvector store\b', full_text, re.I)),
        "prompt": len(re.findall(r'\bprompt\b', full_text, re.I)),
        "memory": len(re.findall(r'\bmemory\b', full_text, re.I)),
        "RAG": len(re.findall(r'\bRAG\b', full_text)),
        "retrieval": len(re.findall(r'\bretrieval\b', full_text, re.I)),
    }
    
    sorted_langchain = sorted(langchain_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_langchain:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # OSINT-specific terms
    print("\n" + "="*80)
    print("OSINT/INTELLIGENCE TERMS")
    print("="*80)
    
    osint_terms = {
        "OSINT": len(re.findall(r'\bOSINT\b', full_text)),
        "intelligence": len(re.findall(r'\bintelligence\b', full_text, re.I)),
        "investigation": len(re.findall(r'\binvestigation\b', full_text, re.I)),
        "surveillance": len(re.findall(r'\bsurveillance\b', full_text, re.I)),
        "reconnaissance": len(re.findall(r'\breconnaissance\b', full_text, re.I)),
        "threat": len(re.findall(r'\bthreat\b', full_text, re.I)),
        "analysis": len(re.findall(r'\banalysis\b', full_text, re.I)),
        "forensic": len(re.findall(r'\bforensic\b', full_text, re.I)),
    }
    
    sorted_osint = sorted(osint_terms.items(), key=lambda x: x[1], reverse=True)
    
    has_osint = False
    for term, count in sorted_osint:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
            has_osint = True
    
    if not has_osint:
        print("  ❌ No OSINT-specific terms found")
    
    # Data sources for OSINT
    print("\n" + "="*80)
    print("DATA SOURCE INTEGRATION")
    print("="*80)
    
    data_sources = {
        "web scraping": len(re.findall(r'\bweb scraping\b', full_text, re.I)),
        "API": len(re.findall(r'\bAPI\b', full_text)),
        "database": len(re.findall(r'\bdatabase\b', full_text, re.I)),
        "PDF": len(re.findall(r'\bPDF\b', full_text)),
        "document": len(re.findall(r'\bdocument\b', full_text, re.I)),
        "web search": len(re.findall(r'\bweb search\b', full_text, re.I)),
        "search engine": len(re.findall(r'\bsearch engine\b', full_text, re.I)),
        "social media": len(re.findall(r'\bsocial media\b', full_text, re.I)),
        "news": len(re.findall(r'\bnews\b', full_text, re.I)),
    }
    
    sorted_sources = sorted(data_sources.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_sources:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Agent/Tool capabilities
    print("\n" + "="*80)
    print("AGENT & TOOL CAPABILITIES")
    print("="*80)
    
    capabilities = {
        "search tool": len(re.findall(r'\bsearch tool\b', full_text, re.I)),
        "custom tool": len(re.findall(r'\bcustom tool\b', full_text, re.I)),
        "tool calling": len(re.findall(r'\btool calling\b', full_text, re.I)),
        "function calling": len(re.findall(r'\bfunction calling\b', full_text, re.I)),
        "ReAct": len(re.findall(r'\bReAct\b', full_text)),
        "autonomous": len(re.findall(r'\bautonomous\b', full_text, re.I)),
        "multi-agent": len(re.findall(r'\bmulti-agent\b', full_text, re.I)),
    }
    
    sorted_capabilities = sorted(capabilities.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_capabilities:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Practical application focus
    print("\n" + "="*80)
    print("PRACTICAL IMPLEMENTATION FOCUS")
    print("="*80)
    
    implementation = {
        "example": len(re.findall(r'\bexample\b', full_text, re.I)),
        "code": len(re.findall(r'\bcode\b', full_text, re.I)),
        "implementation": len(re.findall(r'\bimplementation\b', full_text, re.I)),
        "tutorial": len(re.findall(r'\btutorial\b', full_text, re.I)),
        "step-by-step": len(re.findall(r'\bstep-by-step\b', full_text, re.I)),
        "practical": len(re.findall(r'\bpractical\b', full_text, re.I)),
    }
    
    sorted_impl = sorted(implementation.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_impl:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # LLM/Model integration
    print("\n" + "="*80)
    print("LLM INTEGRATION")
    print("="*80)
    
    llm_terms = {
        "OpenAI": len(re.findall(r'\bOpenAI\b', full_text, re.I)),
        "GPT": len(re.findall(r'\bGPT\b', full_text)),
        "Claude": len(re.findall(r'\bClaude\b', full_text)),
        "Anthropic": len(re.findall(r'\bAnthropic\b', full_text)),
        "Hugging Face": len(re.findall(r'\bHugging Face\b', full_text, re.I)),
        "local model": len(re.findall(r'\blocal model\b', full_text, re.I)),
        "open source": len(re.findall(r'\bopen source\b', full_text, re.I)),
    }
    
    sorted_llm = sorted(llm_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_llm[:5]:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Value assessment for OSINT
    print("\n" + "="*80)
    print("OSINT APPLICATION VALUE ASSESSMENT")
    print("="*80)
    
    osint_value = 0
    
    # Core LangChain features (essential for OSINT automation)
    if langchain_terms["agent"] > 20:
        print("  ✓ Strong agent coverage - autonomous OSINT tasks")
        osint_value += 20
    
    if langchain_terms["tool"] > 30:
        print("  ✓ Tool integration coverage - custom OSINT tools")
        osint_value += 20
    
    if langchain_terms["RAG"] > 5 or langchain_terms["retrieval"] > 20:
        print("  ✓ RAG coverage - intelligence document retrieval")
        osint_value += 15
    
    if langchain_terms["vector store"] > 10 or langchain_terms["embedding"] > 20:
        print("  ✓ Vector store coverage - semantic search in intelligence data")
        osint_value += 15
    
    # Data source integration
    if data_sources["web scraping"] > 3 or data_sources["API"] > 20:
        print("  ✓ Data source integration - scraping/API for OSINT collection")
        osint_value += 10
    
    if data_sources["PDF"] > 10 or data_sources["document"] > 30:
        print("  ✓ Document processing - intelligence reports, PDFs")
        osint_value += 10
    
    # Practical implementation
    if implementation["example"] > 50 and implementation["code"] > 30:
        print("  ✓ Strong practical examples - code-heavy approach")
        osint_value += 10
    
    print(f"\nOSINT Value Score: {osint_value}/100")
    
    # Specific OSINT use cases
    print("\n" + "="*80)
    print("POTENTIAL OSINT USE CASES WITH LANGCHAIN")
    print("="*80)
    
    use_cases = []
    
    if langchain_terms["agent"] > 20 and langchain_terms["tool"] > 30:
        use_cases.append("1. Autonomous OSINT Agent - Multi-tool intelligence gathering")
    
    if langchain_terms["RAG"] > 5 or langchain_terms["retrieval"] > 20:
        use_cases.append("2. Intelligence Document RAG - Query your forensic/MI5/tradecraft modules")
    
    if data_sources["web scraping"] > 3 or data_sources["web search"] > 3:
        use_cases.append("3. Automated Web Intelligence - Search and extract OSINT from web")
    
    if langchain_terms["memory"] > 20:
        use_cases.append("4. Investigation Memory - Track multi-step investigations")
    
    if langchain_terms["chain"] > 100:
        use_cases.append("5. OSINT Pipeline Chains - Link analysis steps together")
    
    if data_sources["social media"] > 2:
        use_cases.append("6. Social Media Analysis - Automated social OSINT")
    
    if use_cases:
        for use_case in use_cases:
            print(f"  {use_case}")
    else:
        print("  ⚠️  Limited clear OSINT use cases")
    
    # Integration with existing modules
    print("\n" + "="*80)
    print("INTEGRATION WITH YOUR EXISTING MODULES")
    print("="*80)
    
    print("\nYour current modules that could benefit:")
    print("  • 23 intelligence_operations modules → LangChain agents could chain them")
    print("  • 7 forensic modules → RAG over forensic analysis results")
    print("  • influence_mapper.py → Agent could automate network data collection")
    print("  • profile_generator.py → Agent could gather behavioral data automatically")
    print("  • All PDF analyzers → RAG could query extracted intelligence")
    
    integration_value = 0
    
    if langchain_terms["agent"] > 20:
        print("\n  ✓ Agents could orchestrate your 30+ OSINT modules")
        integration_value += 25
    
    if langchain_terms["RAG"] > 5:
        print("  ✓ RAG could create queryable intelligence database")
        integration_value += 25
    
    if langchain_terms["tool"] > 30:
        print("  ✓ Could wrap each module as LangChain tool")
        integration_value += 25
    
    if langchain_terms["chain"] > 100:
        print("  ✓ Could chain forensic → intelligence → profile analysis")
        integration_value += 25
    
    print(f"\nIntegration Value: {integration_value}/100")
    
    # Overall recommendation
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    
    total_value = (osint_value + integration_value) / 2
    
    print(f"Total Value for OSINT: {total_value:.0f}/100")
    
    if total_value >= 70:
        recommendation = "✅ HIGHLY RECOMMENDED"
        action = "Build LangChain wrapper for your OSINT modules"
    elif total_value >= 50:
        recommendation = "✅ RECOMMENDED"
        action = "Use for automation and RAG over intelligence data"
    elif total_value >= 30:
        recommendation = "⚠️  MODERATE VALUE"
        action = "Useful for specific use cases, not essential"
    else:
        recommendation = "❌ NOT RECOMMENDED"
        action = "Limited OSINT focus"
    
    print(f"\n{recommendation}")
    print(f"Action: {action}")
    
    # Specific recommendations
    print("\n" + "="*80)
    print("SPECIFIC OSINT APPLICATIONS TO BUILD")
    print("="*80)
    
    if total_value >= 50:
        print("\nRecommended LangChain projects:")
        print("\n1. OSINT Agent Framework")
        print("   - Wrap your 30+ modules as LangChain tools")
        print("   - Create autonomous agent that can:")
        print("     * Run forensic analysis")
        print("     * Check for propaganda (bias_detector)")
        print("     * Map networks (influence_mapper)")
        print("     * Profile targets (profile_generator)")
        
        print("\n2. Intelligence RAG System")
        print("   - Embed all your PDF extractions (MI5, Social Psych, etc.)")
        print("   - Query: 'How do I detect insider threats?'")
        print("   - Returns: MI5 tradecraft + your insider_threat_monitor.py")
        
        print("\n3. Multi-Step Investigation Chain")
        print("   - Chain: PDF analysis → Pattern detection → Risk scoring")
        print("   - Example: Analyze document → Detect persuasion → Profile author")
        
        print("\n4. Automated OSINT Collection")
        print("   - Agent searches web → Extracts data → Runs through your analyzers")
        print("   - Memory tracks investigation state")
    else:
        print("\n⚠️  Focus on manual module usage first")
        print("   Add LangChain later for automation")
    
    print("\n" + "="*80)
    print(f"Analysis complete: {num_pages} pages, {len(full_text):,} characters")
    print("="*80)
    
    return {
        "osint_value": osint_value,
        "integration_value": integration_value,
        "total_value": total_value,
        "recommendation": recommendation
    }


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Singh P. Generative AI with LangChain. Build smart AI apps...2025.pdf"
    result = analyze_langchain_pdf(pdf_path)
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"OSINT Direct Value: {result['osint_value']}/100")
    print(f"Module Integration Value: {result['integration_value']}/100")
    print(f"Overall: {result['recommendation']}")
