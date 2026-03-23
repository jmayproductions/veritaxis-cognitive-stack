"""
Analyze PyTorch Computer Vision PDF
Focus: Does this add to existing computer_vision folder capabilities?
"""

import PyPDF2
import re
from collections import Counter

def analyze_pytorch_cv_pdf(pdf_path):
    """Analyze PyTorch CV book for computer vision module value"""
    
    print("="*80)
    print("PYTORCH COMPUTER VISION - Module Enhancement Analysis")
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
    
    # PyTorch/Deep Learning terms
    print("\n" + "="*80)
    print("PYTORCH & DEEP LEARNING")
    print("="*80)
    
    pytorch_terms = {
        "PyTorch": len(re.findall(r'\bPyTorch\b', full_text, re.I)),
        "neural network": len(re.findall(r'\bneural network\b', full_text, re.I)),
        "deep learning": len(re.findall(r'\bdeep learning\b', full_text, re.I)),
        "CNN": len(re.findall(r'\bCNN\b', full_text)),
        "convolutional": len(re.findall(r'\bconvolutional\b', full_text, re.I)),
        "transformer": len(re.findall(r'\btransformer\b', full_text, re.I)),
        "ResNet": len(re.findall(r'\bResNet\b', full_text)),
        "YOLO": len(re.findall(r'\bYOLO\b', full_text)),
        "training": len(re.findall(r'\btraining\b', full_text, re.I)),
    }
    
    sorted_pytorch = sorted(pytorch_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_pytorch:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Computer Vision tasks
    print("\n" + "="*80)
    print("COMPUTER VISION TASKS")
    print("="*80)
    
    cv_tasks = {
        "object detection": len(re.findall(r'\bobject detection\b', full_text, re.I)),
        "image classification": len(re.findall(r'\bimage classification\b', full_text, re.I)),
        "segmentation": len(re.findall(r'\bsegmentation\b', full_text, re.I)),
        "face recognition": len(re.findall(r'\bface recognition\b', full_text, re.I)),
        "face detection": len(re.findall(r'\bface detection\b', full_text, re.I)),
        "tracking": len(re.findall(r'\btracking\b', full_text, re.I)),
        "pose estimation": len(re.findall(r'\bpose estimation\b', full_text, re.I)),
        "OCR": len(re.findall(r'\bOCR\b', full_text)),
        "text detection": len(re.findall(r'\btext detection\b', full_text, re.I)),
        "anomaly detection": len(re.findall(r'\banomaly detection\b', full_text, re.I)),
    }
    
    sorted_cv = sorted(cv_tasks.items(), key=lambda x: x[1], reverse=True)
    
    for task, count in sorted_cv:
        if count > 0:
            print(f"  {task:25s} {count:4d} mentions")
    
    # OSINT-relevant CV applications
    print("\n" + "="*80)
    print("OSINT-RELEVANT CV APPLICATIONS")
    print("="*80)
    
    osint_cv = {
        "face recognition": len(re.findall(r'\bface recognition\b', full_text, re.I)),
        "person detection": len(re.findall(r'\bperson detection\b', full_text, re.I)),
        "surveillance": len(re.findall(r'\bsurveillance\b', full_text, re.I)),
        "video analysis": len(re.findall(r'\bvideo analysis\b', full_text, re.I)),
        "scene analysis": len(re.findall(r'\bscene analysis\b', full_text, re.I)),
        "license plate": len(re.findall(r'\blicense plate\b', full_text, re.I)),
        "weapon detection": len(re.findall(r'\bweapon detection\b', full_text, re.I)),
        "crowd analysis": len(re.findall(r'\bcrowd analysis\b', full_text, re.I)),
        "activity recognition": len(re.findall(r'\bactivity recognition\b', full_text, re.I)),
    }
    
    sorted_osint_cv = sorted(osint_cv.items(), key=lambda x: x[1], reverse=True)
    
    osint_cv_found = False
    for task, count in sorted_osint_cv:
        if count > 0:
            print(f"  {task:25s} {count:4d} mentions")
            osint_cv_found = True
    
    if not osint_cv_found:
        print("  ❌ No OSINT-specific CV applications found")
    
    # Performance optimization (key for production)
    print("\n" + "="*80)
    print("PERFORMANCE OPTIMIZATION")
    print("="*80)
    
    performance_terms = {
        "optimization": len(re.findall(r'\boptimization\b', full_text, re.I)),
        "performance": len(re.findall(r'\bperformance\b', full_text, re.I)),
        "inference": len(re.findall(r'\binference\b', full_text, re.I)),
        "GPU": len(re.findall(r'\bGPU\b', full_text)),
        "CUDA": len(re.findall(r'\bCUDA\b', full_text)),
        "quantization": len(re.findall(r'\bquantization\b', full_text, re.I)),
        "pruning": len(re.findall(r'\bpruning\b', full_text, re.I)),
        "deployment": len(re.findall(r'\bdeployment\b', full_text, re.I)),
        "real-time": len(re.findall(r'\breal-time\b', full_text, re.I)),
    }
    
    sorted_performance = sorted(performance_terms.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_performance:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Practical implementation
    print("\n" + "="*80)
    print("PRACTICAL IMPLEMENTATION")
    print("="*80)
    
    implementation = {
        "code": len(re.findall(r'\bcode\b', full_text, re.I)),
        "example": len(re.findall(r'\bexample\b', full_text, re.I)),
        "implementation": len(re.findall(r'\bimplementation\b', full_text, re.I)),
        "tutorial": len(re.findall(r'\btutorial\b', full_text, re.I)),
        "step-by-step": len(re.findall(r'\bstep-by-step\b', full_text, re.I)),
        "project": len(re.findall(r'\bproject\b', full_text, re.I)),
    }
    
    sorted_impl = sorted(implementation.items(), key=lambda x: x[1], reverse=True)
    
    for term, count in sorted_impl:
        if count > 0:
            print(f"  {term:25s} {count:4d} mentions")
    
    # Value assessment
    print("\n" + "="*80)
    print("VALUE ASSESSMENT FOR COMPUTER_VISION FOLDER")
    print("="*80)
    
    cv_value = 0
    
    # Core CV capabilities
    if cv_tasks["object detection"] > 10:
        print("  ✓ Object detection techniques")
        cv_value += 20
    
    if cv_tasks["face recognition"] > 5 or cv_tasks["face detection"] > 5:
        print("  ✓ Face detection/recognition (OSINT-relevant)")
        cv_value += 15
    
    if cv_tasks["segmentation"] > 10:
        print("  ✓ Image segmentation methods")
        cv_value += 10
    
    if cv_tasks["tracking"] > 5:
        print("  ✓ Object tracking (surveillance-relevant)")
        cv_value += 10
    
    # Performance focus (critical for production)
    if performance_terms["performance"] > 20:
        print("  ✓ Performance optimization focus")
        cv_value += 15
    
    if performance_terms["deployment"] > 5:
        print("  ✓ Deployment strategies")
        cv_value += 10
    
    if performance_terms["real-time"] > 5:
        print("  ✓ Real-time processing techniques")
        cv_value += 10
    
    # Practical code
    if implementation["code"] > 50 and implementation["example"] > 30:
        print("  ✓ Code-heavy with examples")
        cv_value += 10
    
    print(f"\nComputer Vision Value: {cv_value}/100")
    
    # OSINT applications
    print("\n" + "="*80)
    print("OSINT COMPUTER VISION APPLICATIONS")
    print("="*80)
    
    osint_applications = []
    
    if cv_tasks["face recognition"] > 5:
        osint_applications.append("Face recognition - Identify persons of interest")
    
    if cv_tasks["object detection"] > 10:
        osint_applications.append("Object detection - Identify weapons, vehicles, items")
    
    if cv_tasks["tracking"] > 5:
        osint_applications.append("Object tracking - Follow targets across video")
    
    if cv_tasks["OCR"] > 3 or cv_tasks["text detection"] > 3:
        osint_applications.append("OCR/Text extraction - Read documents, signs, plates")
    
    if cv_tasks["anomaly detection"] > 3:
        osint_applications.append("Anomaly detection - Identify unusual patterns")
    
    if osint_cv["surveillance"] > 2:
        osint_applications.append("Surveillance analysis - Process surveillance footage")
    
    if osint_cv["activity recognition"] > 2:
        osint_applications.append("Activity recognition - Detect suspicious behaviors")
    
    if osint_applications:
        for i, app in enumerate(osint_applications, 1):
            print(f"{i}. {app}")
    else:
        print("  ⚠️  Limited OSINT-specific applications")
    
    # Recommendation
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    
    if cv_value >= 70:
        recommendation = "✅ HIGHLY RECOMMENDED - Strong CV module enhancement"
    elif cv_value >= 50:
        recommendation = "✅ RECOMMENDED - Good additions to CV folder"
    elif cv_value >= 30:
        recommendation = "⚠️  MODERATE VALUE - Some useful techniques"
    else:
        recommendation = "❌ LIMITED VALUE - Consider alternatives"
    
    print(f"\n{recommendation}")
    print(f"Value Score: {cv_value}/100")
    
    # Specific modules to build
    print("\n" + "="*80)
    print("POTENTIAL CV MODULES TO BUILD")
    print("="*80)
    
    if cv_value >= 50:
        print("\nSuggested PyTorch CV modules:")
        
        modules = []
        
        if cv_tasks["face recognition"] > 5:
            modules.append("1. Face Recognition System - Identify persons from images/video")
        
        if cv_tasks["object detection"] > 10:
            modules.append("2. Object Detector - Detect weapons, vehicles, items of interest")
        
        if cv_tasks["tracking"] > 5:
            modules.append("3. Multi-Object Tracker - Track targets across video frames")
        
        if cv_tasks["OCR"] > 3:
            modules.append("4. Document OCR - Extract text from images (IDs, documents)")
        
        if cv_tasks["anomaly detection"] > 3:
            modules.append("5. Visual Anomaly Detector - Flag unusual visual patterns")
        
        if cv_tasks["segmentation"] > 10:
            modules.append("6. Scene Segmentation - Segment images into meaningful regions")
        
        for module in modules[:6]:
            print(f"  {module}")
    else:
        print("\n⚠️  Consider building basic CV modules first")
        print("   Focus on practical OSINT applications")
    
    # Integration potential
    print("\n" + "="*80)
    print("INTEGRATION WITH EXISTING MODULES")
    print("="*80)
    
    print("\nPotential integrations:")
    print("  • forensic modules → Add visual evidence analysis")
    print("  • surveillance_pattern_analyzer → Add computer vision capabilities")
    print("  • influence_mapper → Add profile picture/image analysis")
    print("  • profile_generator → Add visual behavioral analysis")
    
    print("\n" + "="*80)
    print(f"Analysis complete: {num_pages} pages, {len(full_text):,} characters")
    print("="*80)
    
    return {
        "cv_value": cv_value,
        "osint_applications": len(osint_applications),
        "recommendation": recommendation
    }


if __name__ == "__main__":
    pdf_path = r"S:\dev\Veritaxis\logic\taxist\rag_pipeline\raw_pdf\Siddiqui M. Performance Computer Vision Solutions with PyTorch 2.0 ...2025.pdf"
    result = analyze_pytorch_cv_pdf(pdf_path)
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"CV Module Value: {result['cv_value']}/100")
    print(f"OSINT Applications: {result['osint_applications']}")
    print(f"\n{result['recommendation']}")
