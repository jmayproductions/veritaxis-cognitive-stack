"""
Test Script for Universal Ingestor

Complete test of the ingestion pipeline with sample files.
"""

import sys
import time
import tempfile
from pathlib import Path
from typing import Dict, Any

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from ingestor.config import load_config
from ingestor.discovery import FileScanner
from loaders import LoaderManager
from preprocessing import PreprocessingPipeline
from ocr import OCREngine
from ai_enrichment import AIEnrichmentEngine
from safety import SafetyEngine
from storage import StorageEngine, Document
import uuid

def create_test_files(test_dir: Path) -> Dict[str, Path]:
    """Create sample test files."""
    test_dir.mkdir(exist_ok=True)
    files = {}
    
    # Text file
    text_file = test_dir / "sample.txt"
    text_file.write_text("""
    This is a sample text document for testing the Universal Ingestor pipeline.
    
    It contains multiple paragraphs with different types of content:
    - Technical information about data processing
    - Sample email: john.doe@example.com
    - Phone number: (555) 123-4567
    - Some PII that should be detected by safety filters
    
    The document also mentions various entities like Apple Inc., Microsoft Corporation,
    and discusses topics related to artificial intelligence and machine learning.
    
    This content will be processed through:
    1. File discovery and metadata extraction
    2. Content loading and preprocessing  
    3. OCR (if applicable)
    4. AI enrichment with NER and keyphrase extraction
    5. Safety analysis for PII/PHI detection
    6. Chunking and vector storage
    """)
    files['text'] = text_file
    
    # JSON file
    json_file = test_dir / "sample.json"
    json_file.write_text("""
    {
        "title": "Sample Dataset",
        "description": "This is test JSON data for the ingestor",
        "data": {
            "users": [
                {"name": "Alice Johnson", "email": "alice@company.com", "role": "engineer"},
                {"name": "Bob Smith", "email": "bob@company.com", "role": "manager"}
            ],
            "metrics": {
                "total_records": 1000,
                "processing_time": "2.5 minutes",
                "success_rate": 0.98
            }
        },
        "tags": ["machine-learning", "data-processing", "automation"],
        "created": "2024-01-15T10:30:00Z"
    }
    """)
    files['json'] = json_file
    
    # Code file
    code_file = test_dir / "sample.py"
    code_file.write_text("""
    #!/usr/bin/env python3
    \"\"\"
    Sample Python script for testing code ingestion.
    Contains functions, classes, and documentation.
    \"\"\"
    
    import os
    import json
    from typing import List, Dict, Optional
    
    class DataProcessor:
        \"\"\"Processes data for machine learning pipelines.\"\"\"
        
        def __init__(self, config_path: str):
            self.config = self.load_config(config_path)
            self.processed_count = 0
        
        def load_config(self, path: str) -> Dict:
            \"\"\"Load configuration from JSON file.\"\"\"
            with open(path, 'r') as f:
                return json.load(f)
        
        def process_data(self, data: List[Dict]) -> List[Dict]:
            \"\"\"Process a list of data records.\"\"\"
            results = []
            
            for record in data:
                # Apply transformations
                processed = self.transform_record(record)
                results.append(processed)
                self.processed_count += 1
            
            return results
        
        def transform_record(self, record: Dict) -> Dict:
            \"\"\"Transform a single record.\"\"\"
            # Add processing timestamp
            record['processed_at'] = time.time()
            record['processor_version'] = '1.0.0'
            return record
    
    if __name__ == "__main__":
        processor = DataProcessor("config.json")
        sample_data = [{"id": 1, "value": "test"}]
        results = processor.process_data(sample_data)
        print(f"Processed {len(results)} records")
    """)
    files['code'] = code_file
    
    return files

def test_component(name: str, test_func, *args, **kwargs):
    """Test a component and report results."""
    print(f"\n🧪 Testing {name}...")
    start_time = time.time()
    
    try:
        result = test_func(*args, **kwargs)
        elapsed = time.time() - start_time
        
        if result:
            print(f"✅ {name} - SUCCESS ({elapsed:.2f}s)")
            return True
        else:
            print(f"❌ {name} - FAILED ({elapsed:.2f}s)")
            return False
            
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"💥 {name} - ERROR: {e} ({elapsed:.2f}s)")
        return False

def test_file_discovery(config, test_files):
    """Test file discovery."""
    scanner = FileScanner(config)
    
    # Scan test directory
    test_dir = list(test_files.values())[0].parent
    discovered_files = scanner.discover_files([test_dir])
    
    print(f"📁 Discovered {len(discovered_files)} files")
    for file_info in discovered_files:
        print(f"  - {file_info.file_path} ({file_info.file_type}, {file_info.file_size} bytes)")
    
    return len(discovered_files) > 0

def test_content_loading(config, test_files):
    """Test content loading."""
    loader_manager = LoaderManager(config)
    results = {}
    
    for file_type, file_path in test_files.items():
        try:
            content = loader_manager.load_file(file_path)
            results[file_type] = len(content) > 0
            print(f"📄 Loaded {file_type}: {len(content)} characters")
        except Exception as e:
            print(f"❌ Failed to load {file_type}: {e}")
            results[file_type] = False
    
    return all(results.values())

def test_ai_enrichment(config, test_files):
    """Test AI enrichment."""
    try:
        ai_engine = AIEnrichmentEngine(config)
        loader_manager = LoaderManager(config)
        
        # Test with text file
        text_content = loader_manager.load_file(test_files['text'])
        result = ai_engine.enrich_text(text_content)
        
        print(f"🤖 Language detected: {result.language}")
        print(f"🏷️ Entities found: {len(result.entities)}")
        print(f"🔑 Keyphrases found: {len(result.keyphrases)}")
        
        if result.entities:
            print("📝 Sample entities:")
            for entity in result.entities[:3]:
                print(f"  - {entity['text']} ({entity['label']})")
        
        return result.success
        
    except Exception as e:
        print(f"❌ AI enrichment error: {e}")
        return False

def test_safety_analysis(config, test_files):
    """Test safety and governance."""
    try:
        safety_engine = SafetyEngine(config)
        loader_manager = LoaderManager(config)
        
        # Test with text file (contains PII)
        text_content = loader_manager.load_file(test_files['text'])
        result = safety_engine.analyze_safety(text_content)
        
        print(f"🛡️ Content is safe: {result.is_safe}")
        print(f"🆔 PII detected: {len(result.pii_detected)}")
        print(f"🏥 PHI detected: {len(result.phi_detected)}")
        
        if result.pii_detected:
            print("⚠️ PII found:")
            for pii in result.pii_detected:
                print(f"  - {pii['type']}: {pii['text']}")
        
        return result.success
        
    except Exception as e:
        print(f"❌ Safety analysis error: {e}")
        return False

def test_storage_system(config, test_files):
    """Test storage and chunking."""
    try:
        storage_engine = StorageEngine(config)
        loader_manager = LoaderManager(config)
        
        # Create test document
        text_content = loader_manager.load_file(test_files['text'])
        document = Document(
            id=str(uuid.uuid4()),
            file_path=str(test_files['text']),
            file_hash="test_hash_" + str(hash(text_content)),
            content=text_content,
            content_type="text/plain",
            file_size=len(text_content),
            created_at=time.time(),
            processed_at=time.time(),
            metadata={"test": True}
        )
        
        # Store document
        success = storage_engine.store_document(document)
        
        if success:
            print(f"💾 Document stored successfully")
            print(f"📝 Chunks created: {document.chunk_count}")
            
            # Test search
            results = storage_engine.search_similar("artificial intelligence", k=3)
            print(f"🔍 Search results: {len(results)}")
            
            if results:
                print("📊 Top search results:")
                for chunk_id, score in results[:2]:
                    print(f"  - {chunk_id}: {score:.3f}")
        
        return success
        
    except Exception as e:
        print(f"❌ Storage system error: {e}")
        return False

def test_full_pipeline(config, test_files):
    """Test complete end-to-end pipeline."""
    try:
        print("\n🔄 Running full pipeline test...")
        
        # Initialize all components
        scanner = FileScanner(config)
        loader_manager = LoaderManager(config)
        ai_engine = AIEnrichmentEngine(config)
        safety_engine = SafetyEngine(config)
        storage_engine = StorageEngine(config)
        
        # Process one file end-to-end
        test_file = test_files['text']
        
        # 1. Discover
        test_dir = test_file.parent
        discovered = scanner.discover_files([test_dir])
        target_file = next((f for f in discovered if f.file_path == test_file), None)
        
        if not target_file:
            print("❌ File not discovered")
            return False
        
        # 2. Load content
        content = loader_manager.load_file(test_file)
        print(f"📄 Loaded content: {len(content)} chars")
        
        # 3. AI enrichment
        ai_result = ai_engine.enrich_text(content)
        print(f"🤖 AI enrichment: {ai_result.success}")
        
        # 4. Safety analysis
        safety_result = safety_engine.analyze_safety(content)
        print(f"🛡️ Safety analysis: {safety_result.success}")
        
        # 5. Create document
        document = Document(
            id=str(uuid.uuid4()),
            file_path=str(test_file),
            file_hash=target_file.file_hash,
            content=content,
            content_type=target_file.file_type,
            file_size=target_file.file_size,
            created_at=target_file.created_at,
            processed_at=time.time(),
            metadata=target_file.metadata,
            language=ai_result.language,
            entities=ai_result.entities,
            keyphrases=ai_result.keyphrases,
            is_safe=safety_result.is_safe,
            safety_flags=safety_result.pii_detected + safety_result.phi_detected
        )
        
        # 6. Store
        storage_success = storage_engine.store_document(document)
        print(f"💾 Storage: {'✅' if storage_success else '❌'}")
        
        return storage_success
        
    except Exception as e:
        print(f"❌ Full pipeline error: {e}")
        return False

def main():
    """Run comprehensive test suite."""
    print("🚀 Universal Ingestor - Comprehensive Test Suite")
    print("=" * 60)
    
    # Load configuration
    try:
        config = load_config()
        print(f"✅ Configuration loaded successfully")
    except Exception as e:
        print(f"❌ Failed to load configuration: {e}")
        return 1
    
    # Create test files
    with tempfile.TemporaryDirectory() as temp_dir:
        test_dir = Path(temp_dir) / "test_files"
        test_files = create_test_files(test_dir)
        print(f"📁 Created test files in: {test_dir}")
        
        # Run individual component tests
        tests = [
            ("File Discovery", test_file_discovery, config, test_files),
            ("Content Loading", test_content_loading, config, test_files),
            ("AI Enrichment", test_ai_enrichment, config, test_files),
            ("Safety Analysis", test_safety_analysis, config, test_files),
            ("Storage System", test_storage_system, config, test_files),
            ("Full Pipeline", test_full_pipeline, config, test_files),
        ]
        
        results = []
        for test_name, test_func, *args in tests:
            success = test_component(test_name, test_func, *args)
            results.append((test_name, success))
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for _, success in results if success)
        total = len(results)
        
        for test_name, success in results:
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"{status:<8} {test_name}")
        
        print(f"\n🎯 Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("🎉 All tests passed! System is ready for production use.")
            return 0
        else:
            print("⚠️ Some tests failed. Check the logs and dependencies.")
            return 1

if __name__ == "__main__":
    exit(main())