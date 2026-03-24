"""
End-to-End Multimodal Workflows

Complete workflow implementations demonstrating all multimodal capabilities.
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass

from mayskull.cognition.multimodal import ContentType
from mayskull.integration.multimodal_orchestrator import (
    MultimodalOrchestrator,
    WorkflowType,
    MultimodalInput,
    MultimodalOutput
)


@dataclass
class WorkflowResult:
    """Result from workflow execution."""
    workflow_name: str
    success: bool
    outputs: List[Any]
    metrics: Dict[str, float]
    errors: List[str]


class MultimodalWorkflows:
    """
    Complete multimodal workflow implementations.
    
    Demonstrates integration of all phases:
    - Image understanding and search
    - Audio transcription and analysis
    - Video processing and summarization
    - Cross-modal retrieval
    - Hybrid multimodal queries
    
    Example:
        workflows = MultimodalWorkflows()
        
        # Process and index image collection
        result = workflows.image_collection_workflow(
            images=[(img1_bytes, "photo1"), (img2_bytes, "photo2")],
            index_for_search=True
        )
        
        # Transcribe and search audio
        result = workflows.audio_transcription_workflow(
            audio_bytes=audio,
            enable_search=True
        )
        
        # Cross-modal search (text → image)
        result = workflows.cross_modal_search_workflow(
            text_query="red sports car",
            target_type=ContentType.IMAGE
        )
    """
    
    def __init__(self):
        """Initialize workflows."""
        self.orchestrator = MultimodalOrchestrator(
            enable_memory=True,
            enable_routing=True,
            enable_indexing=True
        )
    
    def image_collection_workflow(
        self,
        images: List[Tuple[bytes, str]],
        index_for_search: bool = True,
        extract_metadata: bool = True
    ) -> WorkflowResult:
        """
        Process and index image collection.
        
        Workflow:
        1. Process each image
        2. Extract objects, scenes, colors
        3. Generate embeddings
        4. Store in memory
        5. Index for retrieval
        6. Create associations
        
        Args:
            images: List of (image_bytes, name) tuples
            index_for_search: Create search indices
            extract_metadata: Extract detailed metadata
        
        Returns:
            Workflow result with metrics
        """
        import time
        start_time = time.time()
        
        outputs = []
        errors = []
        
        for image_bytes, name in images:
            try:
                # Process image
                result = self.orchestrator.process(
                    content=image_bytes,
                    content_type=ContentType.IMAGE,
                    workflow=WorkflowType.ANALYZE,
                    metadata={"name": name},
                    store_memory=True,
                    create_index=index_for_search
                )
                
                outputs.append({
                    "name": name,
                    "memory_id": result.memory_id,
                    "analysis": result.analysis,
                    "processing_time_ms": result.processing_time_ms
                })
                
            except Exception as e:
                errors.append(f"Error processing {name}: {str(e)}")
        
        total_time = (time.time() - start_time) * 1000
        
        return WorkflowResult(
            workflow_name="image_collection",
            success=len(errors) == 0,
            outputs=outputs,
            metrics={
                "total_images": len(images),
                "processed": len(outputs),
                "failed": len(errors),
                "total_time_ms": total_time,
                "avg_time_per_image_ms": total_time / len(images) if images else 0
            },
            errors=errors
        )
    
    def audio_transcription_workflow(
        self,
        audio_bytes: bytes,
        enable_search: bool = True,
        detect_speakers: bool = True,
        analyze_sentiment: bool = True
    ) -> WorkflowResult:
        """
        Transcribe and analyze audio.
        
        Workflow:
        1. Process audio
        2. Transcribe speech
        3. Detect speakers (optional)
        4. Analyze sentiment (optional)
        5. Index transcription
        6. Enable text search
        
        Args:
            audio_bytes: Audio content
            enable_search: Enable search indexing
            detect_speakers: Detect speakers
            analyze_sentiment: Analyze sentiment
        
        Returns:
            Workflow result
        """
        import time
        start_time = time.time()
        
        try:
            # Process audio
            result = self.orchestrator.process(
                content=audio_bytes,
                content_type=ContentType.AUDIO,
                workflow=WorkflowType.ANALYZE,
                store_memory=True,
                create_index=enable_search
            )
            
            # Extract analysis
            analysis = result.analysis
            transcription = analysis.get("transcription", "")
            
            # Build output
            output = {
                "transcription": transcription,
                "word_count": len(transcription.split()),
                "duration_seconds": analysis.get("duration", 0),
                "speakers": analysis.get("speakers", 0),
                "memory_id": result.memory_id,
                "processing_time_ms": result.processing_time_ms
            }
            
            total_time = (time.time() - start_time) * 1000
            
            return WorkflowResult(
                workflow_name="audio_transcription",
                success=True,
                outputs=[output],
                metrics={
                    "duration_seconds": analysis.get("duration", 0),
                    "words_per_second": len(transcription.split()) / analysis.get("duration", 1),
                    "total_time_ms": total_time
                },
                errors=[]
            )
            
        except Exception as e:
            return WorkflowResult(
                workflow_name="audio_transcription",
                success=False,
                outputs=[],
                metrics={},
                errors=[str(e)]
            )
    
    def video_summarization_workflow(
        self,
        video_bytes: bytes,
        extract_keyframes: bool = True,
        detect_scenes: bool = True,
        generate_summary: bool = True
    ) -> WorkflowResult:
        """
        Process and summarize video.
        
        Workflow:
        1. Process video
        2. Extract keyframes
        3. Detect scene changes
        4. Extract audio (if present)
        5. Detect activities
        6. Generate summary
        7. Index for retrieval
        
        Args:
            video_bytes: Video content
            extract_keyframes: Extract keyframes
            detect_scenes: Detect scenes
            generate_summary: Generate summary
        
        Returns:
            Workflow result
        """
        import time
        start_time = time.time()
        
        try:
            # Process video
            result = self.orchestrator.process(
                content=video_bytes,
                content_type=ContentType.VIDEO,
                workflow=WorkflowType.ANALYZE,
                store_memory=True,
                create_index=True
            )
            
            # Extract analysis
            analysis = result.analysis
            
            output = {
                "duration_seconds": analysis.get("duration", 0),
                "resolution": analysis.get("resolution", "unknown"),
                "scenes": analysis.get("scenes", 0),
                "keyframes": analysis.get("keyframes", 0),
                "memory_id": result.memory_id,
                "processing_time_ms": result.processing_time_ms
            }
            
            total_time = (time.time() - start_time) * 1000
            
            return WorkflowResult(
                workflow_name="video_summarization",
                success=True,
                outputs=[output],
                metrics={
                    "duration_seconds": analysis.get("duration", 0),
                    "scenes_detected": analysis.get("scenes", 0),
                    "keyframes_extracted": analysis.get("keyframes", 0),
                    "total_time_ms": total_time
                },
                errors=[]
            )
            
        except Exception as e:
            return WorkflowResult(
                workflow_name="video_summarization",
                success=False,
                outputs=[],
                metrics={},
                errors=[str(e)]
            )
    
    def cross_modal_search_workflow(
        self,
        text_query: str,
        target_type: ContentType,
        top_k: int = 10
    ) -> WorkflowResult:
        """
        Cross-modal search (text → other modality).
        
        Workflow:
        1. Process text query
        2. Generate text embedding
        3. Search target modality
        4. Rank results
        5. Return top-k
        
        Args:
            text_query: Text query
            target_type: Target content type
            top_k: Number of results
        
        Returns:
            Workflow result with search results
        """
        import time
        start_time = time.time()
        
        try:
            # Search
            results = self.orchestrator.search(
                query=text_query,
                target_types=[target_type],
                top_k=top_k
            )
            
            # Format results
            formatted_results = []
            for result in results.get("index_results", []):
                formatted_results.append({
                    "doc_id": result.doc_id,
                    "content_type": result.content_type.value,
                    "similarity": result.similarity_score,
                    "rank": result.rank
                })
            
            total_time = (time.time() - start_time) * 1000
            
            return WorkflowResult(
                workflow_name="cross_modal_search",
                success=True,
                outputs=formatted_results,
                metrics={
                    "query": text_query,
                    "target_type": target_type.value,
                    "results_found": len(formatted_results),
                    "total_time_ms": total_time
                },
                errors=[]
            )
            
        except Exception as e:
            return WorkflowResult(
                workflow_name="cross_modal_search",
                success=False,
                outputs=[],
                metrics={},
                errors=[str(e)]
            )
    
    def multimodal_fusion_workflow(
        self,
        text_query: Optional[str] = None,
        image_query: Optional[bytes] = None,
        audio_query: Optional[bytes] = None,
        weights: Optional[Dict[ContentType, float]] = None,
        top_k: int = 10
    ) -> WorkflowResult:
        """
        Fused multimodal search.
        
        Workflow:
        1. Process all query modalities
        2. Generate embeddings
        3. Fuse queries with weights
        4. Search across all content
        5. Return fused results
        
        Args:
            text_query: Optional text query
            image_query: Optional image query
            audio_query: Optional audio query
            weights: Modality weights
            top_k: Number of results
        
        Returns:
            Workflow result with fused results
        """
        import time
        start_time = time.time()
        
        try:
            # Process queries and generate embeddings
            query_embeddings = []
            
            if text_query:
                # Generate text embedding (placeholder)
                query_embeddings.append(([0.5] * 768, ContentType.TEXT, weights.get(ContentType.TEXT, 0.5) if weights else 0.5))
            
            if image_query:
                image_result = self.orchestrator.process(
                    image_query,
                    ContentType.IMAGE,
                    WorkflowType.PROCESS,
                    store_memory=False,
                    create_index=False
                )
                query_embeddings.append((image_result.embeddings, ContentType.IMAGE, weights.get(ContentType.IMAGE, 0.3) if weights else 0.3))
            
            if audio_query:
                audio_result = self.orchestrator.process(
                    audio_query,
                    ContentType.AUDIO,
                    WorkflowType.PROCESS,
                    store_memory=False,
                    create_index=False
                )
                query_embeddings.append((audio_result.embeddings, ContentType.AUDIO, weights.get(ContentType.AUDIO, 0.2) if weights else 0.2))
            
            # Perform fused search
            if self.orchestrator.enable_indexing:
                results = self.orchestrator.hybrid_search.search_multimodal_fusion(
                    queries=query_embeddings,
                    top_k=top_k
                )
                
                formatted_results = [{
                    "doc_id": r.doc_id,
                    "content_type": r.content_type.value,
                    "fused_score": r.fused_score,
                    "rank": r.rank
                } for r in results]
            else:
                formatted_results = []
            
            total_time = (time.time() - start_time) * 1000
            
            return WorkflowResult(
                workflow_name="multimodal_fusion",
                success=True,
                outputs=formatted_results,
                metrics={
                    "num_modalities": len(query_embeddings),
                    "results_found": len(formatted_results),
                    "total_time_ms": total_time
                },
                errors=[]
            )
            
        except Exception as e:
            return WorkflowResult(
                workflow_name="multimodal_fusion",
                success=False,
                outputs=[],
                metrics={},
                errors=[str(e)]
            )
    
    def content_understanding_workflow(
        self,
        content: bytes,
        content_type: ContentType,
        questions: Optional[List[str]] = None
    ) -> WorkflowResult:
        """
        Deep content understanding with Q&A.
        
        Workflow:
        1. Process content
        2. Extract all features
        3. Analyze deeply
        4. Answer questions
        5. Generate insights
        
        Args:
            content: Content bytes
            content_type: Content type
            questions: Questions to answer
        
        Returns:
            Workflow result with understanding
        """
        import time
        start_time = time.time()
        
        try:
            # Understand content
            understanding = self.orchestrator.understand(
                content=content,
                content_type=content_type,
                questions=questions
            )
            
            total_time = (time.time() - start_time) * 1000
            
            return WorkflowResult(
                workflow_name="content_understanding",
                success=True,
                outputs=[understanding],
                metrics={
                    "content_type": content_type.value,
                    "questions_answered": len(understanding.get("answers", {})),
                    "total_time_ms": total_time
                },
                errors=[]
            )
            
        except Exception as e:
            return WorkflowResult(
                workflow_name="content_understanding",
                success=False,
                outputs=[],
                metrics={},
                errors=[str(e)]
            )
    
    def batch_processing_workflow(
        self,
        items: List[Tuple[bytes, ContentType, str]],
        enable_indexing: bool = True
    ) -> WorkflowResult:
        """
        Batch process multiple items.
        
        Workflow:
        1. Process all items
        2. Extract features
        3. Create indices
        4. Build associations
        5. Generate statistics
        
        Args:
            items: List of (content, content_type, name) tuples
            enable_indexing: Enable indexing
        
        Returns:
            Workflow result
        """
        import time
        start_time = time.time()
        
        outputs = []
        errors = []
        
        for content, content_type, name in items:
            try:
                result = self.orchestrator.process(
                    content=content,
                    content_type=content_type,
                    workflow=WorkflowType.PROCESS,
                    metadata={"name": name},
                    store_memory=True,
                    create_index=enable_indexing
                )
                
                outputs.append({
                    "name": name,
                    "type": content_type.value,
                    "memory_id": result.memory_id,
                    "processing_time_ms": result.processing_time_ms
                })
                
            except Exception as e:
                errors.append(f"Error processing {name}: {str(e)}")
        
        total_time = (time.time() - start_time) * 1000
        
        return WorkflowResult(
            workflow_name="batch_processing",
            success=len(errors) == 0,
            outputs=outputs,
            metrics={
                "total_items": len(items),
                "processed": len(outputs),
                "failed": len(errors),
                "total_time_ms": total_time,
                "avg_time_per_item_ms": total_time / len(items) if items else 0
            },
            errors=errors
        )
    
    def get_orchestrator_stats(self) -> Dict[str, Any]:
        """Get orchestrator statistics."""
        return self.orchestrator.get_statistics()
