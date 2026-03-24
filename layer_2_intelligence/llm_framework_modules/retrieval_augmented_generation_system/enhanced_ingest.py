"""
Enhanced multi-format ingestion system for Veritaxis RAG
Supports: PDF, TXT, JSON, MD, HTML, DOCX, and more
Preserves folder structure in metadata
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader,
    JSONLoader,
    Docx2txtLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

class EnhancedRAGIngestion:
    def __init__(self, base_dir: str = "veritaxis_rag_system"):
        self.base_dir = Path(base_dir)
        self.vectorstore_path = self.base_dir / "faiss_vectorstore"
        self.log_path = self.base_dir / "ingestion_log.json"
        
        # Initialize embeddings
        print("🔧 Loading HuggingFace embeddings...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        
        # Load or create vectorstore
        if self.vectorstore_path.exists():
            print(f"📂 Loading existing vectorstore from {self.vectorstore_path}")
            self.vectorstore = FAISS.load_local(
                str(self.vectorstore_path),
                self.embeddings,
                allow_dangerous_deserialization=True
            )
        else:
            print("🆕 Creating new vectorstore")
            self.vectorstore = None
        
        # Load ingestion log
        self.ingestion_log = self._load_log()
    
    def _load_log(self) -> Dict:
        """Load ingestion log to track processed files"""
        if self.log_path.exists():
            with open(self.log_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"files": {}, "stats": {"total_files": 0, "total_chunks": 0}}
    
    def _save_log(self):
        """Save ingestion log"""
        with open(self.log_path, 'w', encoding='utf-8') as f:
            json.dump(self.ingestion_log, f, indent=2, ensure_ascii=False)
    
    def _get_file_hash(self, filepath: Path) -> str:
        """Get file hash for change detection"""
        hasher = hashlib.md5()
        with open(filepath, 'rb') as f:
            hasher.update(f.read())
        return hasher.hexdigest()
    
    def _get_folder_hierarchy(self, filepath: Path, base_path: Path) -> Dict[str, str]:
        """Extract folder hierarchy as metadata"""
        relative = filepath.relative_to(base_path)
        parts = list(relative.parts[:-1])  # Exclude filename
        
        metadata = {
            'folder_path': str(Path(*parts)) if parts else 'root',
            'category': parts[0] if len(parts) > 0 else 'uncategorized',
            'subcategory': parts[1] if len(parts) > 1 else None,
            'folder_depth': len(parts)
        }
        
        # Add each folder level as metadata
        for i, part in enumerate(parts):
            metadata[f'folder_level_{i}'] = part
        
        return metadata
    
    def _load_document(self, filepath: Path, base_path: Path) -> List:
        """Load document based on file type"""
        ext = filepath.suffix.lower()
        
        loaders = {
            '.pdf': lambda: PyPDFLoader(str(filepath)),
            '.txt': lambda: TextLoader(str(filepath), encoding='utf-8'),
            '.md': lambda: UnstructuredMarkdownLoader(str(filepath)),
            '.html': lambda: UnstructuredHTMLLoader(str(filepath)),
            '.htm': lambda: UnstructuredHTMLLoader(str(filepath)),
            '.json': lambda: JSONLoader(str(filepath), jq_schema='.', text_content=False),
            '.docx': lambda: Docx2txtLoader(str(filepath)),
            '.doc': lambda: Docx2txtLoader(str(filepath))
        }
        
        if ext not in loaders:
            print(f"⚠️ Unsupported file type: {ext}")
            return []
        
        try:
            loader = loaders[ext]()
            documents = loader.load()
            
            # Get folder hierarchy metadata
            folder_meta = self._get_folder_hierarchy(filepath, base_path)
            
            # Enhance metadata for all pages/chunks
            for doc in documents:
                doc.metadata.update({
                    'source': str(filepath),
                    'filename': filepath.name,
                    'file_type': ext[1:],  # Remove the dot
                    'ingested_at': datetime.now().isoformat(),
                    'file_size': filepath.stat().st_size,
                    'relative_path': str(filepath.relative_to(base_path)),
                    **folder_meta  # Add folder hierarchy
                })
            
            return documents
        except Exception as e:
            print(f"❌ Error loading {filepath}: {e}")
            return []
    
    def ingest_directory(self, directory: str, recursive: bool = True):
        """Ingest all supported files from a directory"""
        dir_path = Path(directory)
        
        if not dir_path.exists():
            print(f"❌ Directory not found: {directory}")
            return
        
        # Find all supported files
        supported_extensions = {'.pdf', '.txt', '.md', '.html', '.htm', '.json', '.docx', '.doc'}
        
        if recursive:
            files = [f for f in dir_path.rglob('*') if f.suffix.lower() in supported_extensions and f.is_file()]
        else:
            files = [f for f in dir_path.glob('*') if f.suffix.lower() in supported_extensions and f.is_file()]
        
        print(f"\n📁 Found {len(files)} files to process in {directory}")
        
        # Text splitter for chunking
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        processed_count = 0
        skipped_count = 0
        chunk_count = 0
        
        for i, filepath in enumerate(files, 1):
            file_hash = self._get_file_hash(filepath)
            file_key = str(filepath.relative_to(dir_path))
            
            # Skip if already processed and unchanged
            if file_key in self.ingestion_log['files']:
                if self.ingestion_log['files'][file_key].get('hash') == file_hash:
                    skipped_count += 1
                    if i % 50 == 0:  # Progress update every 50 files
                        print(f"   Progress: {i}/{len(files)} files checked...")
                    continue
            
            print(f"\n📄 [{i}/{len(files)}] Processing: {filepath.name}")
            print(f"   Folder: {filepath.parent.relative_to(dir_path.parent)}")
            
            # Load document
            documents = self._load_document(filepath, dir_path)
            
            if not documents:
                continue
            
            # Split into chunks
            chunks = text_splitter.split_documents(documents)
            
            if not chunks:
                print(f"⚠️ No chunks created from {filepath.name}")
                continue
            
            # Add to vectorstore
            if self.vectorstore is None:
                self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
            else:
                self.vectorstore.add_documents(chunks)
            
            # Update log
            self.ingestion_log['files'][file_key] = {
                'hash': file_hash,
                'chunks': len(chunks),
                'file_type': filepath.suffix[1:],
                'size': filepath.stat().st_size,
                'folder': str(filepath.parent.relative_to(dir_path)),
                'ingested_at': datetime.now().isoformat()
            }
            
            processed_count += 1
            chunk_count += len(chunks)
            
            print(f"✅ Created {len(chunks)} chunks")
            
            # Save periodically (every 10 files)
            if processed_count % 10 == 0:
                print(f"\n💾 Saving checkpoint... ({processed_count} files processed)")
                self.vectorstore.save_local(str(self.vectorstore_path))
                self._save_log()
        
        # Save vectorstore and log
        if processed_count > 0:
            print(f"\n💾 Saving final vectorstore...")
            self.vectorstore.save_local(str(self.vectorstore_path))
            
            # Update stats
            self.ingestion_log['stats']['total_files'] = len(self.ingestion_log['files'])
            self.ingestion_log['stats']['total_chunks'] = sum(
                f['chunks'] for f in self.ingestion_log['files'].values()
            )
            self.ingestion_log['stats']['last_update'] = datetime.now().isoformat()
            
            self._save_log()
            
            print(f"\n✅ Ingestion complete!")
            print(f"   📊 Processed: {processed_count} new files")
            print(f"   ⏭️  Skipped: {skipped_count} files (unchanged)")
            print(f"   📦 New chunks: {chunk_count}")
            print(f"   📦 Total chunks in DB: {self.ingestion_log['stats']['total_chunks']}")
            print(f"   💾 Vectorstore saved to: {self.vectorstore_path}")
        else:
            print(f"\n✅ No new files to process (skipped {skipped_count} unchanged files)")

    def get_stats(self) -> Dict:
        """Get ingestion statistics"""
        stats = self.ingestion_log.get('stats', {})
        
        # Count by file type
        type_counts = {}
        folder_counts = {}
        
        for file_info in self.ingestion_log.get('files', {}).values():
            # File type stats
            ftype = file_info.get('file_type', 'unknown')
            type_counts[ftype] = type_counts.get(ftype, 0) + 1
            
            # Folder stats
            folder = file_info.get('folder', 'root')
            folder_counts[folder] = folder_counts.get(folder, 0) + 1
        
        stats['by_type'] = type_counts
        stats['by_folder'] = folder_counts
        return stats

if __name__ == "__main__":
    import sys
    
    # Usage: python enhanced_ingest.py <directory_path>
    if len(sys.argv) < 2:
        print("Usage: python enhanced_ingest.py <directory_path>")
        print("\nExample:")
        print("  python enhanced_ingest.py S:\\dev\\Veritaxis\\rag_pipeline\\PDF")
        sys.exit(1)
    
    directory = sys.argv[1]
    
    print("🚀 Veritaxis Enhanced RAG Ingestion System")
    print("=" * 80)
    
    ingestor = EnhancedRAGIngestion()
    
    # Show current stats
    print("\n📊 Current Stats:")
    stats = ingestor.get_stats()
    print(f"   Total files: {stats.get('total_files', 0)}")
    print(f"   Total chunks: {stats.get('total_chunks', 0)}")
    
    if stats.get('by_type'):
        print(f"\n   Files by type:")
        for ftype, count in sorted(stats['by_type'].items()):
            print(f"      {ftype}: {count}")
    
    # Ingest directory
    ingestor.ingest_directory(directory, recursive=True)
    
    # Show final stats
    print("\n" + "=" * 80)
    print("📊 Final Statistics:")
    print("=" * 80)
    final_stats = ingestor.get_stats()
    print(f"\n   Total files in database: {final_stats.get('total_files', 0)}")
    print(f"   Total chunks in database: {final_stats.get('total_chunks', 0)}")
    
    if final_stats.get('by_type'):
        print(f"\n   Files by type:")
        for ftype, count in sorted(final_stats['by_type'].items()):
            print(f"      {ftype}: {count}")
    
    if final_stats.get('by_folder'):
        print(f"\n   Top folders (by file count):")
        for folder, count in sorted(final_stats['by_folder'].items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"      {folder}: {count} files")
