"""
Analyze Mathematics of Neural Networks PDF
Focus: Does this help with frontend node/edge data communication and visualization?
"""

import PyPDF2
import re
from collections import Counter

def analyze_neural_networks_pdf(pdf_path):
    """Analyze if this helps with graph visualization and node/edge communication"""
    
    print("="*80)
    print("MATHEMATICS OF NEURAL NETWORKS - Frontend Graph Analysis")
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
    
    # Frontend/Visualization terms
    print("\n" + "="*80)
    print("FRONTEND/VISUALIZATION TERMS")
    print("="*80)
    
    frontend_terms = {
        # Graph visualization
        "graph visualization": len(re.findall(r'\bgraph visualization\b', full_text, re.I)),
        "network visualization": len(re.findall(r'\bnetwork visualization\b', full_text, re.I)),
        "interactive": len(re.findall(r'\binteractive\b', full_text, re.I)),
        "rendering": len(re.findall(r'\brendering\b', full_text, re.I)),
        "D3": len(re.findall(r'\bD3\b', full_text)),
        "canvas": len(re.findall(r'\bcanvas\b', full_text, re.I)),
        "SVG": len(re.findall(r'\bSVG\b', full_text)),
        "WebGL": len(re.findall(r'\bWebGL\b', full_text)),
        
        # UI/UX
        "user interface": len(re.findall(r'\buser interface\b', full_text, re.I)),
        "UI": len(re.findall(r'\bUI\b', full_text)),
        "frontend": len(re.findall(r'\bfrontend\b', full_text, re.I)),
        "web": len(re.findall(r'\bweb\b', full_text, re.I)),
        "browser": len(re.findall(r'\bbrowser\b', full_text, re.I)),
        
        # Data flow/communication
        "data flow": len(re.findall(r'\bdata flow\b', full_text, re.I)),
        "message passing": len(re.findall(r'\bmessage passing\b', full_text, re.I)),
        "event": len(re.findall(r'\bevent\b', full_text, re.I)),
        "callback": len(re.findall(r'\bcallback\b', full_text, re.I)),
        "state": len(re.findall(r'\bstate\b', full_text, re.I)),
    }
    
    sorted_frontend = sorted(frontend_terms.items(), key=lambda x: x[1], reverse=True)
    
    print("\nFrontend/UI terms:")
    has_frontend = False
    for term, count in sorted_frontend:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
            has_frontend = True
    
    if not has_frontend:
        print("  ❌ No frontend/visualization terms found")
    
    # Graph theory terms (nodes/edges)
    print("\n" + "="*80)
    print("GRAPH THEORY TERMS (Node/Edge Structure)")
    print("="*80)
    
    graph_terms = {
        "node": len(re.findall(r'\bnode\b', full_text, re.I)),
        "edge": len(re.findall(r'\bedge\b', full_text, re.I)),
        "vertex": len(re.findall(r'\bvertex\b', full_text, re.I)),
        "graph": len(re.findall(r'\bgraph\b', full_text, re.I)),
        "network": len(re.findall(r'\bnetwork\b', full_text, re.I)),
        "adjacency": len(re.findall(r'\badjacency\b', full_text, re.I)),
        "topology": len(re.findall(r'\btopology\b', full_text, re.I)),
        "connection": len(re.findall(r'\bconnection\b', full_text, re.I)),
        "layer": len(re.findall(r'\blayer\b', full_text, re.I)),
    }
    
    sorted_graph = sorted(graph_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_graph:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Neural network specific terms
    print("\n" + "="*80)
    print("NEURAL NETWORK TERMS (Mathematical Focus)")
    print("="*80)
    
    nn_terms = {
        "neural network": len(re.findall(r'\bneural network\b', full_text, re.I)),
        "neuron": len(re.findall(r'\bneuron\b', full_text, re.I)),
        "activation": len(re.findall(r'\bactivation\b', full_text, re.I)),
        "weight": len(re.findall(r'\bweight\b', full_text, re.I)),
        "bias": len(re.findall(r'\bbias\b', full_text, re.I)),
        "backpropagation": len(re.findall(r'\bbackpropagation\b', full_text, re.I)),
        "gradient": len(re.findall(r'\bgradient\b', full_text, re.I)),
        "training": len(re.findall(r'\btraining\b', full_text, re.I)),
        "learning": len(re.findall(r'\blearning\b', full_text, re.I)),
    }
    
    sorted_nn = sorted(nn_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_nn[:6]:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Mathematical focus
    print("\n" + "="*80)
    print("MATHEMATICAL FOCUS")
    print("="*80)
    
    math_terms = {
        "theorem": len(re.findall(r'\btheorem\b', full_text, re.I)),
        "proof": len(re.findall(r'\bproof\b', full_text, re.I)),
        "matrix": len(re.findall(r'\bmatrix\b', full_text, re.I)),
        "vector": len(re.findall(r'\bvector\b', full_text, re.I)),
        "derivative": len(re.findall(r'\bderivative\b', full_text, re.I)),
        "calculus": len(re.findall(r'\bcalculus\b', full_text, re.I)),
        "optimization": len(re.findall(r'\boptimization\b', full_text, re.I)),
    }
    
    sorted_math = sorted(math_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_math:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Content type assessment
    print("\n" + "="*80)
    print("CONTENT TYPE ASSESSMENT")
    print("="*80)
    
    # Determine focus
    total_frontend = sum(frontend_terms.values())
    total_graph = sum(graph_terms.values())
    total_nn = sum(nn_terms.values())
    total_math = sum(math_terms.values())
    
    print(f"Frontend/Visualization mentions: {total_frontend}")
    print(f"Graph theory mentions: {total_graph}")
    print(f"Neural network mentions: {total_nn}")
    print(f"Mathematical theory mentions: {total_math}")
    
    if total_frontend < 5:
        print("\n❌ MINIMAL frontend/visualization content")
    
    if total_math > total_frontend * 10:
        content_type = "MATHEMATICAL THEORY - Not a frontend guide"
    elif total_nn > 100:
        content_type = "NEURAL NETWORK MATHEMATICS - ML/AI focus"
    else:
        content_type = "MIXED CONTENT"
    
    print(f"\nContent Type: {content_type}")
    
    # Specific frontend graph communication assessment
    print("\n" + "="*80)
    print("FRONTEND GRAPH COMMUNICATION ASSESSMENT")
    print("="*80)
    
    frontend_graph_value = 0
    
    # Check for relevant topics
    if frontend_terms["graph visualization"] > 0:
        print("  ✓ Graph visualization content found")
        frontend_graph_value += 30
    else:
        print("  ❌ No graph visualization content")
    
    if frontend_terms["message passing"] > 0:
        print("  ✓ Message passing mentioned")
        frontend_graph_value += 20
    else:
        print("  ❌ No message passing for node/edge communication")
    
    if frontend_terms["interactive"] > 5:
        print(f"  ✓ Interactive content ({frontend_terms['interactive']} mentions)")
        frontend_graph_value += 15
    else:
        print("  ❌ No interactive visualization content")
    
    if frontend_terms["D3"] > 0 or frontend_terms["SVG"] > 0 or frontend_terms["canvas"] > 0:
        print("  ✓ Web visualization technologies mentioned")
        frontend_graph_value += 20
    else:
        print("  ❌ No web visualization technologies")
    
    if frontend_terms["data flow"] > 0:
        print("  ✓ Data flow concepts present")
        frontend_graph_value += 15
    else:
        print("  ❌ No data flow architecture")
    
    print(f"\nFrontend Graph Value: {frontend_graph_value}/100")
    
    # What this PDF is actually about
    print("\n" + "="*80)
    print("WHAT THIS PDF IS ACTUALLY ABOUT")
    print("="*80)
    
    if total_nn > 100 and total_math > 100:
        actual_content = """
This is a MATHEMATICAL THEORY textbook about neural networks.

Focus:
  • Mathematical foundations of neural networks
  • Theorems and proofs about network behavior
  • Gradient descent, backpropagation algorithms
  • Optimization theory
  • Matrix operations and calculus

NOT about:
  ❌ Frontend visualization
  ❌ Graph UI libraries (D3.js, Cytoscape, etc.)
  ❌ Node/edge data communication in browsers
  ❌ Interactive web applications
  ❌ UI/UX design
"""
    else:
        actual_content = "Mixed or unclear content focus"
    
    print(actual_content)
    
    # Recommendation
    print("="*80)
    print("RECOMMENDATION FOR FRONTEND GRAPH VISUALIZATION")
    print("="*80)
    
    if frontend_graph_value >= 50:
        recommendation = "✅ USEFUL - Contains frontend graph techniques"
    elif frontend_graph_value >= 20:
        recommendation = "⚠️  LIMITED - Some relevant concepts, mostly theory"
    else:
        recommendation = "❌ NOT USEFUL - Wrong domain"
    
    print(f"\n{recommendation}")
    
    if frontend_graph_value < 50:
        print("\nWhat you need instead:")
        print("  • D3.js documentation/tutorials")
        print("  • Cytoscape.js for graph visualization")
        print("  • React Flow or Reaflow for React")
        print("  • Vis.js for network graphs")
        print("  • Force-directed graph tutorials")
        print("  • WebSocket/real-time data communication guides")
        print("  • Graph database visualization (Neo4j, etc.)")
    
    print("\n" + "="*80)
    print(f"Analysis complete: {num_pages} pages, {len(full_text):,} characters")
    print("="*80)
    
    return frontend_graph_value


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Smets B. Mathematics of Neural Networks 2022.pdf"
    score = analyze_neural_networks_pdf(pdf_path)
    
    if score < 20:
        print("\n🎯 VERDICT: This PDF will NOT help with frontend node/edge visualization.")
        print("   It's about AI/ML neural network mathematics, not web graph UIs.")
