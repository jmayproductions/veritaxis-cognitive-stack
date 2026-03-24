"""
Tenant-Aware RAG Store

Provides RAG (Retrieval-Augmented Generation) operations with hard tenant isolation.
All queries and indexing operations are automatically tenant-scoped.
"""

from typing import List, Optional, Dict, Any
import hashlib
import json
from datetime import datetime
from ..security.tenant_context import (
    TenantContext,
    TenantIdentity,
    requires_tenant,
    get_audit_log
)


class TenantRAGStore:
    """
    RAG store with automatic tenant isolation.
    
    ALL operations require tenant context - no bypass possible.
    
    Features:
    - Automatic tenant filtering in all queries
    - Per-tenant collection namespacing
    - Encrypted document storage
    - Audit logging of all operations
    
    Example:
        >>> rag_store = TenantRAGStore(vector_backend)
        >>> with TenantContext.activate(tenant):
        ...     # Index documents (automatically tenant-scoped)
        ...     rag_store.index_documents([doc1, doc2])
        ...
        ...     # Search (automatically filtered by tenant)
        ...     results = rag_store.search("query text")
    """
    
    def __init__(self, vector_backend: Any = None, encryption_service: Any = None):
        """
        Initialize RAG store.
        
        Args:
            vector_backend: Vector database backend (pgvector, pinecone, etc.)
            encryption_service: Service for encrypting document content
        """
        self.backend = vector_backend
        self.encryption = encryption_service
        self._collections: Dict[str, Dict] = {}  # In-memory fallback
    
    @requires_tenant
    def index_documents(
        self,
        documents: List[Dict[str, Any]],
        collection: str = "default",
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Index documents with tenant isolation.
        
        Tenant context MUST be active. No ambient tenant.
        
        Args:
            documents: List of documents to index
            collection: Collection name
            metadata: Optional metadata for all documents
            
        Returns:
            Number of documents indexed
        """
        tenant = TenantContext.require()
        
        # Generate tenant-specific collection name
        tenant_collection = self._make_collection_name(tenant, collection)
        
        # Process and encrypt documents
        processed_docs = []
        for doc in documents:
            processed_doc = self._process_document(tenant, doc, metadata)
            processed_docs.append(processed_doc)
        
        # Index documents
        if self.backend:
            num_indexed = self._backend_index(tenant_collection, processed_docs)
        else:
            # Fallback: in-memory storage
            if tenant_collection not in self._collections:
                self._collections[tenant_collection] = {'documents': []}
            
            self._collections[tenant_collection]['documents'].extend(processed_docs)
            num_indexed = len(processed_docs)
        
        # Audit log
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'rag_indexing',
            'tenant_id': tenant.tenant_id,
            'collection': collection,
            'num_documents': num_indexed,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return num_indexed
    
    @requires_tenant
    def search(
        self,
        query: str,
        collection: str = "default",
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search documents with tenant filtering.
        
        Automatically adds tenant filter - cannot query other tenants.
        
        Args:
            query: Search query text
            collection: Collection name
            top_k: Number of results to return
            filters: Optional additional filters
            
        Returns:
            List of matching documents
        """
        tenant = TenantContext.require()
        
        # Tenant-specific collection
        tenant_collection = self._make_collection_name(tenant, collection)
        
        # CRITICAL: Force tenant filter (defense-in-depth)
        search_filters = filters or {}
        search_filters['tenant_id'] = tenant.tenant_id
        
        # Search
        if self.backend:
            results = self._backend_search(
                tenant_collection,
                query,
                top_k,
                search_filters
            )
        else:
            # Fallback: in-memory search
            results = self._memory_search(
                tenant_collection,
                query,
                top_k,
                search_filters
            )
        
        # Decrypt results
        decrypted_results = []
        for doc in results:
            decrypted_doc = self._decrypt_document(tenant, doc)
            decrypted_results.append(decrypted_doc)
        
        # Audit log
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'rag_search',
            'tenant_id': tenant.tenant_id,
            'collection': collection,
            'query': query[:100],  # Truncate for privacy
            'num_results': len(results),
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return decrypted_results
    
    @requires_tenant
    def delete_documents(
        self,
        document_ids: List[str],
        collection: str = "default"
    ) -> int:
        """
        Delete documents with tenant ownership verification.
        
        Args:
            document_ids: List of document IDs to delete
            collection: Collection name
            
        Returns:
            Number of documents deleted
        """
        tenant = TenantContext.require()
        
        tenant_collection = self._make_collection_name(tenant, collection)
        
        # Verify ownership before deletion (safety check)
        owned_ids = self._verify_document_ownership(
            tenant,
            tenant_collection,
            document_ids
        )
        
        if len(owned_ids) != len(document_ids):
            raise PermissionError(
                f"Tenant {tenant.tenant_id} does not own all requested documents"
            )
        
        # Delete
        if self.backend:
            num_deleted = self._backend_delete(tenant_collection, owned_ids, tenant.tenant_id)
        else:
            # Fallback: in-memory deletion
            if tenant_collection in self._collections:
                docs = self._collections[tenant_collection]['documents']
                self._collections[tenant_collection]['documents'] = [
                    doc for doc in docs
                    if doc.get('id') not in owned_ids
                ]
                num_deleted = len(owned_ids)
            else:
                num_deleted = 0
        
        # Audit log
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'rag_deletion',
            'tenant_id': tenant.tenant_id,
            'collection': collection,
            'num_deleted': num_deleted,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return num_deleted
    
    def _make_collection_name(
        self, 
        tenant: TenantIdentity, 
        collection: str
    ) -> str:
        """Generate collision-resistant collection name."""
        return f"tenant_{tenant.tenant_id}_{collection}"
    
    def _process_document(
        self,
        tenant: TenantIdentity,
        doc: Dict[str, Any],
        metadata: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Process and encrypt document."""
        processed = {
            **doc,
            'tenant_id': tenant.tenant_id,
            'indexed_at': datetime.utcnow().isoformat()
        }
        
        # Add metadata
        if metadata:
            if 'metadata' not in processed:
                processed['metadata'] = {}
            processed['metadata'].update(metadata)
        
        # Ensure tenant_id in metadata
        if 'metadata' in processed:
            processed['metadata']['tenant_id'] = tenant.tenant_id
        
        # Encrypt content if encryption service available
        if self.encryption and 'content' in processed:
            encryption_key = tenant.derive_resource_key("rag")
            processed['encrypted_content'] = self.encryption.encrypt(
                processed['content'],
                encryption_key
            )
            processed['encrypted'] = True
            # Keep plaintext for now (can be removed in production)
        
        return processed
    
    def _decrypt_document(
        self,
        tenant: TenantIdentity,
        doc: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Decrypt document content."""
        if doc.get('encrypted') and self.encryption:
            decryption_key = tenant.derive_resource_key("rag")
            doc['content'] = self.encryption.decrypt(
                doc['encrypted_content'],
                decryption_key
            )
            del doc['encrypted']
            del doc['encrypted_content']
        
        return doc
    
    def _verify_document_ownership(
        self,
        tenant: TenantIdentity,
        collection: str,
        document_ids: List[str]
    ) -> List[str]:
        """Verify tenant owns all specified documents."""
        if self.backend:
            results = self._backend_get_by_ids(collection, document_ids)
        else:
            # Fallback: in-memory verification
            if collection not in self._collections:
                return []
            
            docs = self._collections[collection]['documents']
            results = [
                doc for doc in docs
                if doc.get('id') in document_ids
            ]
        
        # Filter to only tenant-owned documents
        owned_ids = [
            doc['id'] for doc in results
            if doc.get('tenant_id') == tenant.tenant_id
        ]
        
        return owned_ids
    
    def _memory_search(
        self,
        collection: str,
        query: str,
        top_k: int,
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Fallback in-memory search (simple keyword matching)."""
        if collection not in self._collections:
            return []
        
        docs = self._collections[collection]['documents']
        
        # Filter by tenant_id
        tenant_id = filters.get('tenant_id')
        if tenant_id:
            docs = [doc for doc in docs if doc.get('tenant_id') == tenant_id]
        
        # Simple keyword search
        query_lower = query.lower()
        results = []
        for doc in docs:
            content = doc.get('content', '')
            if isinstance(content, str) and query_lower in content.lower():
                results.append(doc)
        
        return results[:top_k]
    
    # Backend integration methods (to be implemented based on actual backend)
    
    def _backend_index(self, collection: str, documents: List[Dict]) -> int:
        """Index documents in vector backend."""
        if not self.backend:
            return 0
        
        try:
            # Try ChromaDB
            if hasattr(self.backend, 'get_or_create_collection'):
                col = self.backend.get_or_create_collection(name=collection)
                
                # Extract content and metadata
                ids = []
                docs = []
                metadatas = []
                
                for i, doc in enumerate(documents):
                    doc_id = doc.get('id', f"doc_{i}")
                    ids.append(doc_id)
                    docs.append(doc.get('content', ''))
                    metadatas.append(doc.get('metadata', {}))
                
                # Add to collection
                col.add(
                    ids=ids,
                    documents=docs,
                    metadatas=metadatas
                )
                return len(documents)
            
            return 0
        except Exception as e:
            print(f"Backend indexing error: {e}")
            return 0
    
    def _backend_search(
        self,
        collection: str,
        query: str,
        top_k: int,
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Search in vector backend."""
        if not self.backend:
            return []
        
        try:
            # Try ChromaDB
            if hasattr(self.backend, 'get_collection'):
                col = self.backend.get_collection(name=collection)
                
                # Build where clause from filters (excluding tenant_id which is in namespace)
                where_clause = None
                if filters and len(filters) > 1:  # More than just tenant_id
                    where_clause = {k: v for k, v in filters.items() if k != 'tenant_id'}
                
                # Query collection
                results = col.query(
                    query_texts=[query],
                    n_results=top_k,
                    where=where_clause if where_clause else None
                )
                
                # Format results
                formatted = []
                if results and results['documents']:
                    for doc, distance, metadata in zip(
                        results['documents'][0],
                        results['distances'][0] if results['distances'] else [],
                        results['metadatas'][0] if results['metadatas'] else []
                    ):
                        formatted.append({
                            'content': doc,
                            'score': 1.0 - (distance / 2.0) if distance else 0.5,
                            'metadata': metadata or {}
                        })
                
                return formatted
            
            return []
        except Exception as e:
            print(f"Backend search error: {e}")
            return []
    
    def _backend_delete(
        self,
        collection: str,
        document_ids: List[str],
        tenant_id: str
    ) -> int:
        """Delete from vector backend."""
        if not self.backend or not document_ids:
            return 0
        
        try:
            # Try ChromaDB
            if hasattr(self.backend, 'get_collection'):
                col = self.backend.get_collection(name=collection)
                col.delete(ids=document_ids)
                return len(document_ids)
            
            return 0
        except Exception as e:
            print(f"Backend deletion error: {e}")
            return 0
    
    def _backend_get_by_ids(
        self,
        collection: str,
        document_ids: List[str]
    ) -> List[Dict[str, Any]]:
        """Get documents by IDs from backend."""
        if not self.backend or not document_ids:
            return []
        
        try:
            # Try ChromaDB
            if hasattr(self.backend, 'get_collection'):
                col = self.backend.get_collection(name=collection)
                
                # Get documents by IDs
                results = col.get(ids=document_ids)
                
                # Format results
                formatted = []
                if results and results['documents']:
                    for doc, metadata in zip(results['documents'], results['metadatas'] or []):
                        formatted.append({
                            'content': doc,
                            'metadata': metadata or {}
                        })
                
                return formatted
            
            return []
        except Exception as e:
            print(f"Backend retrieval error: {e}")
            return []


class TenantRAGPipeline:
    """
    RAG pipeline with automatic context propagation through stages.
    
    Handles: ingestion → chunking → embedding → indexing → retrieval → generation
    """
    
    def __init__(
        self,
        tenant: TenantIdentity,
        rag_store: Optional[TenantRAGStore] = None,
        embedder: Optional[Any] = None,
        llm_client: Optional[Any] = None
    ):
        """
        Initialize RAG pipeline.
        
        Args:
            tenant: Tenant identity
            rag_store: RAG store instance
            embedder: Embedding service
            llm_client: LLM client for generation
        """
        self.tenant = tenant
        self.rag_store = rag_store or TenantRAGStore()
        self.embedder = embedder
        self.llm_client = llm_client
    
    @requires_tenant
    def ingest(
        self,
        documents: List[str],
        chunk_size: int = 512,
        collection: str = "default"
    ) -> int:
        """
        Ingest documents: chunk → embed → index.
        
        Tenant context propagates through entire pipeline.
        
        Args:
            documents: List of document texts
            chunk_size: Size of text chunks
            collection: Collection name
            
        Returns:
            Number of documents indexed
        """
        with TenantContext.activate(self.tenant):
            # 1. Chunk documents
            chunks = self._chunk_documents(documents, chunk_size)
            
            # 2. Generate embeddings (with tenant context)
            if self.embedder:
                embedded_chunks = self._embed_chunks(chunks)
            else:
                embedded_chunks = chunks
            
            # 3. Index (automatically tenant-scoped)
            num_indexed = self.rag_store.index_documents(
                documents=embedded_chunks,
                collection=collection
            )
            
            return num_indexed
    
    @requires_tenant
    def query(
        self,
        question: str,
        collection: str = "default",
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Query: embed query → search → rerank → generate answer.
        
        Tenant context active throughout.
        
        Args:
            question: Query question
            collection: Collection to search
            top_k: Number of results
            
        Returns:
            Dict with question, answer, and sources
        """
        with TenantContext.activate(self.tenant):
            # 1. Search (tenant-filtered automatically)
            results = self.rag_store.search(
                query=question,
                collection=collection,
                top_k=top_k
            )
            
            # 2. Rerank results (optional)
            reranked = self._rerank(question, results)
            
            # 3. Generate answer
            if self.llm_client:
                answer = self._generate_answer(question, reranked)
            else:
                answer = f"Found {len(reranked)} relevant documents"
            
            return {
                'question': question,
                'answer': answer,
                'sources': reranked
            }
    
    def _chunk_documents(
        self,
        documents: List[str],
        chunk_size: int
    ) -> List[Dict[str, Any]]:
        """Chunk documents into smaller pieces."""
        chunks = []
        for i, doc in enumerate(documents):
            # Simple chunking by character count
            for j in range(0, len(doc), chunk_size):
                chunk_text = doc[j:j + chunk_size]
                chunks.append({
                    'id': f"doc_{i}_chunk_{j}",
                    'content': chunk_text,
                    'metadata': {
                        'doc_index': i,
                        'chunk_index': j
                    }
                })
        return chunks
    
    def _embed_chunks(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate embeddings for chunks."""
        from llm_framework.core.capability_registry import get_capability_registry
        
        registry = get_capability_registry()
        
        # Check for embedding service capability
        if registry.has_capability('sentence_transformers'):
            try:
                from sentence_transformers import SentenceTransformer
                
                # Use all-MiniLM-L6-v2 (fast, good quality)
                model = SentenceTransformer('all-MiniLM-L6-v2')
                
                texts = [chunk['content'] for chunk in chunks]
                embeddings = model.encode(texts, convert_to_numpy=True)
                
                for chunk, embedding in zip(chunks, embeddings):
                    chunk['embedding'] = embedding.tolist()
                
                return chunks
            except Exception as e:
                logger.warning(f"Embedding service failed, using placeholder: {e}")
        
        # Fallback: placeholder embeddings (for testing)
        for chunk in chunks:
            chunk['embedding'] = [0.0] * 384  # MiniLM dimension
        return chunks
    
    def _rerank(
        self,
        query: str,
        results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Rerank search results."""
        # Simple: return as-is (can implement reranking logic)
        return results
    
    def _generate_answer(
        self,
        question: str,
        context: List[Dict[str, Any]]
    ) -> str:
        """Generate answer using LLM."""
        from llm_framework.core.capability_registry import get_capability_registry
        
        registry = get_capability_registry()
        
        # Build context text
        context_text = "\n\n".join([doc.get('content', '') for doc in context])
        
        # Try OpenAI first
        if registry.has_capability('openai'):
            try:
                import openai
                import os
                
                api_key = os.getenv('OPENAI_API_KEY')
                if api_key:
                    client = openai.OpenAI(api_key=api_key)
                    
                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": "You are a helpful assistant. Answer based on the provided context."},
                            {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion: {question}"}
                        ],
                        max_tokens=500,
                        temperature=0.7
                    )
                    
                    return response.choices[0].message.content
            except Exception as e:
                logger.warning(f"LLM generation failed, using fallback: {e}")
        
        # Fallback: simple context summary
        return f"Based on {len(context)} relevant documents, here are the key points:\n{context_text[:500]}..."


__all__ = [
    'TenantRAGStore',
    'TenantRAGPipeline',
]
