#!/usr/bin/env python3
"""
Test OCR extraction on a single PDF
"""
from engines.document_ingestion import DocumentIngestionEngine, ContentType
from pathlib import Path
import sys

# Get first cookbook
cookbook_dir = Path("data/cookbooks")
pdf_files = sorted(list(cookbook_dir.glob("*.pdf")))

if not pdf_files:
    print("No PDF files found!")
    sys.exit(1)

# Test first file
test_file = pdf_files[0]
print(f"Testing OCR extraction on: {test_file.name}")
print(f"File size: {test_file.stat().st_size / 1024 / 1024:.2f} MB")
print("="*60)

engine = DocumentIngestionEngine()

try:
    result = engine.ingest_file(str(test_file), ContentType.GENERAL)
    
    print(f"\n{'='*60}")
    print("EXTRACTION RESULTS")
    print(f"{'='*60}")
    print(f"Document ID: {result.doc_id}")
    print(f"Word Count: {result.metadata.word_count}")
    print(f"Recipes Found: {len(result.recipes)}")
    print(f"Techniques Found: {len(result.techniques)}")
    print(f"\nFirst 500 chars of text:")
    print(result.raw_text[:500])
    
    if result.recipes:
        print(f"\n{'='*60}")
        print("SAMPLE RECIPE")
        print(f"{'='*60}")
        recipe = result.recipes[0]
        print(f"Title: {recipe.get('title', 'N/A')}")
        print(f"Ingredients: {len(recipe.get('ingredients', []))}")
        print(f"Instructions: {len(recipe.get('instructions', []))}")
    
    if result.techniques:
        print(f"\n{'='*60}")
        print("SAMPLE TECHNIQUES")
        print(f"{'='*60}")
        for i, tech in enumerate(result.techniques[:3], 1):
            print(f"{i}. {tech.get('name', 'N/A')}")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
