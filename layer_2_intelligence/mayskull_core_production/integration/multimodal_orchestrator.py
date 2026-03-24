"""
Multimodal Orchestrator

Unified orchestration layer integrating all multimodal phases:
- Phase 3.1: MultimodalCore (processing)
- Phase 3.2: MultimodalMemory (storage)
- Phase 3.3: MultimodalRouting (routing)
- Phase 3.4: MultimodalTools (tools)
- Phase 3.5: MultimodalRAG (retrieval)

Provides high-level APIs for complete multimodal workflows.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum
from uuid import uuid4

# Phase 3.1: Core processors from mayskull.multimodal
from mayskull.multimodal import (
    ModalityType,
    ImageProcessor,
    AudioProcessor,
    VideoProcessor,
    ModalFusionEngine,
    MultimodalInput,
    ProcessedModal
)

# Phase 3.3: Routing from mayskull.cognition.multimodal
from mayskull.cognition.multimodal import (
    ContentType,
    ModalityClassifier,
    CapabilityMatcher,
    ModalRouter,
    ModalFallback
)
from mayskull.cognition.multimodal.modal_classifier import ModalityInfo

# Phase 3.2: Memory - Use fallback stubs if not available
try:
    from mayskull.memory.multimodal import (
        MultimodalMemory,
        CrossModalAssociator
    )
except ImportError:
    # Fallback: Create stub classes
    class MultimodalMemory:
        """Stub for multimodal memory (Phase 3.2 - in progress)"""
        def __init__(self): pass
        def store(self, *args, **kwargs): return None
        def retrieve(self, *args, **kwargs): return []
    
    class CrossModalAssociator:
        """Stub for cross-modal association (Phase 3.2 - in progress)"""
        def __init__(self): pass
        def associate(self, *args, **kwargs): return None

# Phase 3.4: Tools - Use fallback stubs if not available  
try:
    from mayskull.tools.multimodal import (
        VisionTools,
        AudioTools,
        VideoTools,
        ModalityConverter
    )
except ImportError:
    # Fallback: Create stub classes
    class VisionTools:
        """Stub for vision tools (Phase 3.4 - in progress)"""
        def __init__(self): pass
    
    class AudioTools:
        """Stub for audio tools (Phase 3.4 - in progress)"""
        def __init__(self): pass
    
    class VideoTools:
        """Stub for video tools (Phase 3.4 - in progress)"""
        def __init__(self): pass
    
    class ModalityConverter:
        """Stub for modality converter (Phase 3.4 - in progress)"""
        def __init__(self): pass
        def convert(self, *args, **kwargs): return None

# Phase 3.5: RAG - Use fallback stubs if not available
try:
    from mayskull.rag.multimodal import (
        MultimodalIndexer,
        MultimodalRAG
    )
except ImportError:
    # Fallback: Create stub classes
    class MultimodalIndexer:
        """Stub for multimodal indexer (Phase 3.5 - in progress)"""
        def __init__(self): pass
        def index(self, *args, **kwargs): return None
        def search(self, *args, **kwargs): return []
    
    class MultimodalRAG:
        """Stub for multimodal RAG (Phase 3.5 - in progress)"""
        def __init__(self): pass
        def retrieve_and_generate(self, *args, **kwargs): return None


class WorkflowType(Enum):
    """Types of multimodal workflows."""
    PROCESS = "process"                    # Process single content
    ANALYZE = "analyze"                    # Deep analysis
    SEARCH = "search"                      # Search similar
    CONVERT = "convert"                    # Convert modality
    UNDERSTAND = "understand"              # Full understanding
    QUERY = "query"                        # Answer questions


@dataclass
class MultimodalInput:
    """Input for multimodal processing."""
    content: bytes
    content_type: ContentType
    metadata: Optional[Dict[str, Any]] = None
    context: Optional[str] = None


@dataclass
class MultimodalOutput:
    """Output from multimodal processing."""
    content_type: ContentType
    processed_content: Any
    embeddings: List[float]
    analysis: Dict[str, Any]
    memory_id: Optional[str]
    search_results: Optional[List[Any]]
    routing_decision: Optional[Dict[str, Any]]
    processing_time_ms: float


class MultimodalOrchestrator:
    """
    Unified multimodal orchestrator.
    
    Integrates all multimodal components into cohesive workflows:
    - Process content through all phases
    - Store in memory with cross-modal associations
    - Route to optimal providers
    - Apply tools for enhancement
    - Index for retrieval
    - Search across modalities
    
    Example:
        orchestrator = MultimodalOrchestrator()
        
        # Process image
        result = orchestrator.process(
            content=image_bytes,
            content_type=ContentType.IMAGE,
            workflow=WorkflowType.UNDERSTAND
        )
        
        # Search similar
        results = orchestrator.search(
            query="red sports car",
            target_types=[ContentType.IMAGE],
            top_k=5
        )
        
        # Convert modality
        text = orchestrator.convert(
            content=image_bytes,
            source_type=ContentType.IMAGE,
            target_type=ContentType.TEXT
        )
    """
    
    def __init__(
        self,
        enable_memory: bool = True,
        enable_routing: bool = True,
        enable_indexing: bool = True
    ):
        """
        Initialize orchestrator.
        
        Args:
            enable_memory: Enable memory storage
            enable_routing: Enable routing
            enable_indexing: Enable RAG indexing
        """
        import logging
        logger = logging.getLogger(__name__)
        
        # Phase 3.1: Core processors with error handling
        try:
            self.image_processor = ImageProcessor()
            self.image_processor.initialize()
        except Exception as e:
            logger.warning(f"Image processor initialization failed: {e}")
            self.image_processor = None
        
        try:
            self.audio_processor = AudioProcessor()
            self.audio_processor.initialize()
        except Exception as e:
            logger.warning(f"Audio processor initialization failed: {e}")
            self.audio_processor = None
        
        try:
            self.video_processor = VideoProcessor()
            self.video_processor.initialize()
        except Exception as e:
            logger.warning(f"Video processor initialization failed: {e}")
            self.video_processor = None
        
        try:
            self.fusion_engine = ModalFusionEngine()
        except Exception as e:
            logger.warning(f"Fusion engine initialization failed: {e}")
            self.fusion_engine = None
        
        # Phase 3.2: Memory (optional)
        self.enable_memory = enable_memory
        if enable_memory:
            self.memory = MultimodalMemory()
            self.associator = CrossModalAssociator()
        
        # Phase 3.3: Routing (optional)
        self.enable_routing = enable_routing
        if enable_routing:
            self.classifier = ModalityClassifier()
            self.capability_matcher = CapabilityMatcher()
            self.router = ModalRouter(self.classifier, self.capability_matcher)
            self.fallback = ModalFallback()
        
        # Phase 3.4: Tools with error handling
        try:
            self.vision_tools = VisionTools()
        except Exception as e:
            logger.warning(f"Vision tools initialization failed: {e}")
            self.vision_tools = None
        
        try:
            self.audio_tools = AudioTools()
        except Exception as e:
            logger.warning(f"Audio tools initialization failed: {e}")
            self.audio_tools = None
        
        try:
            self.video_tools = VideoTools()
        except Exception as e:
            logger.warning(f"Video tools initialization failed: {e}")
            self.video_tools = None
        
        try:
            self.converter = ModalityConverter()
        except Exception as e:
            logger.warning(f"Modality converter initialization failed: {e}")
            self.converter = None
        
        # Phase 3.5: RAG (optional)
        self.enable_indexing = enable_indexing
        if enable_indexing:
            self.indexer = MultimodalIndexer()
            self.rag = MultimodalRAG()
        
        # Statistics
        self._stats = {
            "total_processed": 0,
            "by_content_type": {},
            "by_workflow": {},
            "total_stored": 0,
            "total_indexed": 0
        }
    
    def process(
        self,
        content: bytes,
        content_type: ContentType,
        workflow: WorkflowType = WorkflowType.PROCESS,
        metadata: Optional[Dict[str, Any]] = None,
        store_memory: bool = True,
        create_index: bool = True
    ) -> MultimodalOutput:
        """
        Process multimodal content through complete pipeline.
        
        Args:
            content: Content bytes
            content_type: Content type
            workflow: Workflow type
            metadata: Optional metadata
            store_memory: Store in memory
            create_index: Create RAG index
        
        Returns:
            Multimodal output with all processing results
        """
        import time
        start_time = time.time()
        
        # Input validation
        if not content:
            raise ValueError("Content cannot be empty")
        if not isinstance(content, bytes):
            raise TypeError(f"Content must be bytes, got {type(content)}")
        if content_type not in [ContentType.IMAGE, ContentType.AUDIO, ContentType.VIDEO, ContentType.TEXT]:
            raise ValueError(f"Unsupported content type: {content_type}")
        
        self._stats["total_processed"] += 1
        self._stats["by_content_type"][content_type] = \
            self._stats["by_content_type"].get(content_type, 0) + 1
        self._stats["by_workflow"][workflow] = \
            self._stats["by_workflow"].get(workflow, 0) + 1
        
        # Generate UUID for processors
        input_id = uuid4()
        
        # Phase 3.1: Process content with error handling
        processed_modal = None
        embeddings = [0.0] * 768  # Default embedding
        
        try:
            if content_type == ContentType.IMAGE:
                if self.image_processor is None:
                    raise RuntimeError("Image processor not initialized")
                processed_modal = self.image_processor.process(content, input_id)
                embeddings = processed_modal.embedding.vector if processed_modal.embedding else embeddings
            elif content_type == ContentType.AUDIO:
                if self.audio_processor is None:
                    raise RuntimeError("Audio processor not initialized")
                processed_modal = self.audio_processor.process(content, input_id)
                embeddings = processed_modal.embedding.vector if processed_modal.embedding else embeddings
            elif content_type == ContentType.VIDEO:
                if self.video_processor is None:
                    raise RuntimeError("Video processor not initialized")
                processed_modal = self.video_processor.process(content, input_id)
                embeddings = processed_modal.embedding.vector if processed_modal.embedding else embeddings
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Content processing failed for {content_type}: {e}")
            # Continue with default embeddings
        
        # Phase 3.4: Apply tools for analysis
        analysis = self._analyze_content(content, content_type)
        
        # Phase 3.3: Routing decision (if enabled)
        routing_decision = None
        if self.enable_routing:
            modality_info = ModalityInfo(
                primary_type=content_type,
                requires_processing=True,
                confidence=1.0,
                metadata=metadata or {}
            )
            routing_decision = self.router.route(modality_info, ["provider1"])
        
        # Phase 3.2: Store in memory (if enabled)
        memory_id = None
        if self.enable_memory and store_memory:
            memory_id = self._store_in_memory(
                content,
                content_type,
                embeddings,
                analysis,
                metadata
            )
            self._stats["total_stored"] += 1
        
        # Phase 3.5: Index for retrieval (if enabled)
        if self.enable_indexing and create_index:
            self._create_index(
                content,
                content_type,
                embeddings,
                analysis,
                metadata
            )
            self._stats["total_indexed"] += 1
        
        processing_time = (time.time() - start_time) * 1000
        
        return MultimodalOutput(
            content_type=content_type,
            processed_content=processed_modal if processed_modal else {},
            embeddings=embeddings,
            analysis=analysis,
            memory_id=memory_id,
            search_results=None,
            routing_decision=routing_decision,
            processing_time_ms=processing_time
        )
    
    def search(
        self,
        query: Optional[str] = None,
        query_embedding: Optional[List[float]] = None,
        query_content: Optional[bytes] = None,
        query_type: Optional[ContentType] = None,
        target_types: Optional[List[ContentType]] = None,
        top_k: int = 10,
        search_memory: bool = True,
        search_index: bool = True
    ) -> Dict[str, List[Any]]:
        """
        Search across memory and index.
        
        Args:
            query: Text query
            query_embedding: Query embedding
            query_content: Query content bytes
            query_type: Query content type
            target_types: Target content types
            top_k: Number of results
            search_memory: Search memory
            search_index: Search RAG index
        
        Returns:
            Search results from memory and index
        """
        results = {
            "memory_results": [],
            "index_results": []
        }
        
        # Generate embedding if needed
        if query_embedding is None and query_content is not None:
            if query_type == ContentType.IMAGE:
                processed = self.image_processor.process(query_content)
            elif query_type == ContentType.AUDIO:
                processed = self.audio_processor.process(query_content)
            elif query_type == ContentType.VIDEO:
                processed = self.video_processor.process(query_content)
            else:
                processed = {"embedding": [0.0] * 768}
            query_embedding = processed.get("embedding", [0.0] * 768)
        elif query_embedding is None:
            query_embedding = [0.0] * 768
        
        # Search memory (Phase 3.2)
        if self.enable_memory and search_memory:
            if target_types and ContentType.IMAGE in target_types:
                memory_results = self.memory_retriever.search_images(
                    query_embedding,
                    top_k=top_k
                )
                results["memory_results"].extend(memory_results)
        
        # Search index (Phase 3.5)
        if self.enable_indexing and search_index:
            from mayskull.rag.multimodal import RetrievalConfig
            
            index_results = self.rag_retriever.retrieve(
                query_embedding=query_embedding,
                query_type=query_type,
                target_types=target_types,
                config=RetrievalConfig(top_k=top_k)
            )
            results["index_results"].extend(index_results)
        
        return results
    
    def convert(
        self,
        content: bytes,
        source_type: ContentType,
        target_type: ContentType,
        strategy: Optional[str] = None
    ) -> Any:
        """
        Convert content between modalities.
        
        Args:
            content: Source content
            source_type: Source content type
            target_type: Target content type
            strategy: Conversion strategy
        
        Returns:
            Converted content
        """
        from mayskull.tools.multimodal import ConversionConfig, ConversionStrategy
        
        # Map target type to strategy
        if strategy is None:
            if target_type == ContentType.TEXT:
                strategy = ConversionStrategy.EXTRACT_TEXT
            else:
                strategy = ConversionStrategy.DESCRIBE
        
        config = ConversionConfig(strategy=strategy)
        
        result = self.converter.convert(
            content=content,
            source_type=source_type,
            config=config
        )
        
        return result.text
    
    def understand(
        self,
        content: bytes,
        content_type: ContentType,
        questions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Deeply understand multimodal content.
        
        Args:
            content: Content bytes
            content_type: Content type
            questions: Optional questions to answer
        
        Returns:
            Understanding results
        """
        # Process content
        output = self.process(
            content=content,
            content_type=content_type,
            workflow=WorkflowType.UNDERSTAND
        )
        
        # Get detailed analysis
        understanding = {
            "content_type": content_type.value,
            "analysis": output.analysis,
            "embeddings": output.embeddings,
            "answers": {}
        }
        
        # Answer questions using analysis
        if questions:
            for question in questions:
                # Simple keyword matching for demo
                answer = self._answer_question(question, output.analysis)
                understanding["answers"][question] = answer
        
        return understanding
    
    def query(
        self,
        query: str,
        context_content: Optional[List[Tuple[bytes, ContentType]]] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Query multimodal content.
        
        Args:
            query: Query string
            context_content: Optional context documents
            top_k: Number of results
        
        Returns:
            Query results
        """
        # Search relevant content
        search_results = self.search(
            query=query,
            top_k=top_k
        )
        
        # Build response
        response = {
            "query": query,
            "results": search_results,
            "context_used": len(context_content) if context_content else 0
        }
        
        return response
    
    def batch_process(
        self,
        items: List[Tuple[bytes, ContentType]],
        workflow: WorkflowType = WorkflowType.PROCESS
    ) -> List[MultimodalOutput]:
        """
        Process multiple items in batch.
        
        Args:
            items: List of (content, content_type) tuples
            workflow: Workflow type
        
        Returns:
            List of processing results
        """
        results = []
        for content, content_type in items:
            result = self.process(content, content_type, workflow)
            results.append(result)
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get orchestrator statistics.
        
        Returns:
            Statistics dictionary
        """
        stats = self._stats.copy()
        
        if self.enable_memory:
            stats["memory_stats"] = {
                "images": len(self.image_memory._memories),
                "audio": len(self.audio_memory._memories),
                "video": len(self.video_memory._memories)
            }
        
        if self.enable_indexing:
            index_stats = self.indexer.get_statistics()
            stats["index_stats"] = {
                "total_documents": index_stats.total_documents,
                "by_type": {k.value: v for k, v in index_stats.by_content_type.items()}
            }
        
        return stats
    
    def _analyze_content(
        self,
        content: bytes,
        content_type: ContentType
    ) -> Dict[str, Any]:
        """Analyze content using appropriate tools."""
        analysis = {}
        
        try:
            if content_type == ContentType.IMAGE:
                # Use vision tools
                image_analysis = self.vision_tools.analyze_image(content)
                analysis = {
                    "detected_objects": [obj.label for obj in image_analysis.objects] if hasattr(image_analysis, 'objects') else [],
                    "scene": image_analysis.scene_classification if hasattr(image_analysis, 'scene_classification') else None,
                    "colors": image_analysis.dominant_colors if hasattr(image_analysis, 'dominant_colors') else [],
                    "dimensions": image_analysis.dimensions if hasattr(image_analysis, 'dimensions') else None
                }
            
            elif content_type == ContentType.AUDIO:
                # Use audio tools
                audio_analysis = self.audio_tools.analyze_audio(content)
                analysis = {
                    "transcription": audio_analysis.transcription.full_text if audio_analysis.transcription else "",
                    "speakers": len(audio_analysis.speakers) if audio_analysis.speakers else 0,
                    "duration": audio_analysis.duration_seconds if hasattr(audio_analysis, 'duration_seconds') else 0,
                    "classifications": audio_analysis.classifications if hasattr(audio_analysis, 'classifications') else []
                }
            
            elif content_type == ContentType.VIDEO:
                # Use video tools
                video_analysis = self.video_tools.analyze_video(content)
                analysis = {
                    "duration": video_analysis.metadata.duration_seconds if video_analysis.metadata else 0,
                    "resolution": f"{video_analysis.metadata.width}x{video_analysis.metadata.height}" if video_analysis.metadata else "unknown",
                    "scenes": len(video_analysis.scenes) if video_analysis.scenes else 0,
                    "keyframes": len(video_analysis.keyframes) if video_analysis.keyframes else 0
                }
        except Exception as e:
            # Fallback for analysis failures
            analysis = {"error": str(e), "analysis_available": False}
        
        return analysis
    
    def _store_in_memory(
        self,
        content: bytes,
        content_type: ContentType,
        embeddings: List[float],
        analysis: Dict[str, Any],
        metadata: Optional[Dict[str, Any]]
    ) -> str:
        """Store content in memory."""
        if content_type == ContentType.IMAGE:
            memory_id = self.image_memory.store_image(
                image_data=content,
                embedding=embeddings,
                metadata=metadata or {}
            )
        elif content_type == ContentType.AUDIO:
            memory_id = self.audio_memory.store_audio(
                audio_data=content,
                embedding=embeddings,
                metadata=metadata or {}
            )
        elif content_type == ContentType.VIDEO:
            memory_id = self.video_memory.store_video(
                video_data=content,
                embedding=embeddings,
                metadata=metadata or {}
            )
        else:
            memory_id = f"mem_{hash(content) % 1000000}"
        
        return memory_id
    
    def _create_index(
        self,
        content: bytes,
        content_type: ContentType,
        embeddings: List[float],
        analysis: Dict[str, Any],
        metadata: Optional[Dict[str, Any]]
    ):
        """Create RAG index for content."""
        # Extract keywords from analysis
        keywords = set()
        tags = set()
        
        if content_type == ContentType.IMAGE:
            keywords.update(analysis.get("detected_objects", []))
            tags.update(analysis.get("scene", []))
        elif content_type == ContentType.AUDIO:
            transcription = analysis.get("transcription", "")
            keywords.update(word.lower() for word in transcription.split() if len(word) > 3)
        
        # Index document
        self.indexer.index_document(
            content=content,
            content_type=content_type,
            embedding=embeddings,
            metadata=analysis,
            keywords=keywords,
            tags=tags
        )
    
    def _answer_question(
        self,
        question: str,
        analysis: Dict[str, Any]
    ) -> str:
        """Answer question based on analysis."""
        question_lower = question.lower()
        
        # Simple keyword-based answering
        if "color" in question_lower:
            colors = analysis.get("colors", [])
            if colors:
                return f"Dominant colors: {', '.join(colors[:3])}"
        
        if "object" in question_lower or "what" in question_lower:
            objects = analysis.get("detected_objects", [])
            if objects:
                return f"Detected objects: {', '.join(objects[:5])}"
        
        if "scene" in question_lower or "where" in question_lower:
            scene = analysis.get("scene", [])
            if scene:
                return f"Scene: {scene[0] if isinstance(scene, list) else scene}"
        
        if "duration" in question_lower or "long" in question_lower:
            duration = analysis.get("duration")
            if duration:
                return f"Duration: {duration} seconds"
        
        return "Information not available in analysis"
