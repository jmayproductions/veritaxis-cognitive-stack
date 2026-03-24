"""
Multimodal System Usage Examples

Complete examples demonstrating all multimodal capabilities.
"""

from mayskull.cognition.multimodal import ContentType
from mayskull.integration import MultimodalOrchestrator, MultimodalWorkflows, WorkflowType


def example_1_process_image():
    """Example 1: Process a single image."""
    print("=" * 60)
    print("EXAMPLE 1: Process Image")
    print("=" * 60)
    
    # Create orchestrator
    orchestrator = MultimodalOrchestrator()
    
    # Create fake image
    image_bytes = b"\x89PNG\r\n\x1a\n" + b"fake_image_data" * 100
    
    # Process image
    result = orchestrator.process(
        content=image_bytes,
        content_type=ContentType.IMAGE,
        workflow=WorkflowType.ANALYZE,
        metadata={"source": "camera", "location": "beach"},
        store_memory=True,
        create_index=True
    )
    
    print(f"\nProcessed image:")
    print(f"  Memory ID: {result.memory_id}")
    print(f"  Embedding size: {len(result.embeddings)}")
    print(f"  Analysis: {result.analysis}")
    print(f"  Processing time: {result.processing_time_ms:.2f}ms")
    
    return orchestrator


def example_2_search_images():
    """Example 2: Search for similar images."""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Search Images")
    print("=" * 60)
    
    # Setup
    orchestrator = MultimodalOrchestrator()
    
    # Index multiple images
    print("\nIndexing images...")
    for i in range(5):
        image = b"\x89PNG" + f"image_{i}".encode() * 50
        orchestrator.process(
            image,
            ContentType.IMAGE,
            metadata={"name": f"image_{i}.jpg"},
            create_index=True
        )
    
    # Search
    print("\nSearching for similar images...")
    results = orchestrator.search(
        query_embedding=[0.5] * 768,
        target_types=[ContentType.IMAGE],
        top_k=3
    )
    
    print(f"\nFound {len(results['index_results'])} results:")
    for i, result in enumerate(results['index_results'][:3], 1):
        print(f"  {i}. Doc: {result.doc_id}, Score: {result.similarity_score:.3f}")


def example_3_audio_transcription():
    """Example 3: Transcribe audio."""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Audio Transcription")
    print("=" * 60)
    
    workflows = MultimodalWorkflows()
    
    # Create fake audio
    audio_bytes = b"RIFF" + b"speech_audio_data" * 100
    
    # Run transcription workflow
    result = workflows.audio_transcription_workflow(
        audio_bytes=audio_bytes,
        enable_search=True,
        detect_speakers=True,
        analyze_sentiment=True
    )
    
    print(f"\nWorkflow: {result.workflow_name}")
    print(f"Success: {result.success}")
    print(f"Metrics: {result.metrics}")
    if result.outputs:
        print(f"\nTranscription: {result.outputs[0].get('transcription', 'N/A')}")
        print(f"Duration: {result.outputs[0].get('duration_seconds', 0):.2f}s")


def example_4_cross_modal_search():
    """Example 4: Cross-modal search (text → image)."""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Cross-Modal Search")
    print("=" * 60)
    
    workflows = MultimodalWorkflows()
    
    # Index images
    print("\nIndexing image collection...")
    images = [
        (b"\x89PNG" + b"red_car" * 50, "red_car.jpg"),
        (b"\x89PNG" + b"blue_sky" * 50, "blue_sky.jpg"),
        (b"\x89PNG" + b"green_tree" * 50, "green_tree.jpg")
    ]
    
    workflows.image_collection_workflow(images, index_for_search=True)
    
    # Search with text query
    print("\nSearching: 'red sports car'")
    result = workflows.cross_modal_search_workflow(
        text_query="red sports car",
        target_type=ContentType.IMAGE,
        top_k=5
    )
    
    print(f"\nFound {result.metrics['results_found']} results")
    print(f"Search time: {result.metrics['total_time_ms']:.2f}ms")


def example_5_video_processing():
    """Example 5: Process and analyze video."""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Video Processing")
    print("=" * 60)
    
    workflows = MultimodalWorkflows()
    
    # Create fake video
    video_bytes = b"video_header" + b"video_frame_data" * 100
    
    # Run video workflow
    result = workflows.video_summarization_workflow(
        video_bytes=video_bytes,
        extract_keyframes=True,
        detect_scenes=True,
        generate_summary=True
    )
    
    print(f"\nWorkflow: {result.workflow_name}")
    print(f"Success: {result.success}")
    if result.outputs:
        print(f"\nVideo info:")
        print(f"  Duration: {result.outputs[0].get('duration_seconds', 0):.2f}s")
        print(f"  Resolution: {result.outputs[0].get('resolution', 'unknown')}")
        print(f"  Scenes: {result.outputs[0].get('scenes', 0)}")
        print(f"  Keyframes: {result.outputs[0].get('keyframes', 0)}")


def example_6_multimodal_fusion():
    """Example 6: Multimodal query fusion."""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Multimodal Fusion")
    print("=" * 60)
    
    workflows = MultimodalWorkflows()
    
    # Prepare queries
    text_query = "sports car racing"
    image_query = b"\x89PNG" + b"car_image" * 50
    
    # Run fusion workflow
    result = workflows.multimodal_fusion_workflow(
        text_query=text_query,
        image_query=image_query,
        weights={ContentType.TEXT: 0.6, ContentType.IMAGE: 0.4},
        top_k=5
    )
    
    print(f"\nFusion workflow results:")
    print(f"  Modalities used: {result.metrics['num_modalities']}")
    print(f"  Results found: {result.metrics.get('results_found', 0)}")
    print(f"  Processing time: {result.metrics['total_time_ms']:.2f}ms")


def example_7_batch_processing():
    """Example 7: Batch process multimodal content."""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Batch Processing")
    print("=" * 60)
    
    workflows = MultimodalWorkflows()
    
    # Create batch of mixed content
    items = [
        (b"\x89PNG" + b"photo1" * 50, ContentType.IMAGE, "photo1.jpg"),
        (b"\x89PNG" + b"photo2" * 50, ContentType.IMAGE, "photo2.jpg"),
        (b"RIFF" + b"audio1" * 50, ContentType.AUDIO, "audio1.wav"),
        (b"video" + b"clip1" * 50, ContentType.VIDEO, "clip1.mp4"),
        (b"\x89PNG" + b"photo3" * 50, ContentType.IMAGE, "photo3.jpg")
    ]
    
    # Process batch
    result = workflows.batch_processing_workflow(items, enable_indexing=True)
    
    print(f"\nBatch processing results:")
    print(f"  Total items: {result.metrics['total_items']}")
    print(f"  Processed: {result.metrics['processed']}")
    print(f"  Failed: {result.metrics['failed']}")
    print(f"  Total time: {result.metrics['total_time_ms']:.2f}ms")
    print(f"  Avg per item: {result.metrics['avg_time_per_item_ms']:.2f}ms")


def example_8_content_understanding():
    """Example 8: Deep content understanding with Q&A."""
    print("\n" + "=" * 60)
    print("EXAMPLE 8: Content Understanding")
    print("=" * 60)
    
    workflows = MultimodalWorkflows()
    
    # Create content
    image_bytes = b"\x89PNG" + b"test_image" * 100
    
    # Ask questions
    questions = [
        "What objects are visible?",
        "What are the dominant colors?",
        "What is the scene type?"
    ]
    
    # Get understanding
    result = workflows.content_understanding_workflow(
        content=image_bytes,
        content_type=ContentType.IMAGE,
        questions=questions
    )
    
    print(f"\nContent understanding:")
    print(f"  Content type: {result.outputs[0]['content_type']}")
    print(f"\nQuestions & Answers:")
    for question, answer in result.outputs[0].get('answers', {}).items():
        print(f"  Q: {question}")
        print(f"  A: {answer}")


def example_9_statistics():
    """Example 9: Get system statistics."""
    print("\n" + "=" * 60)
    print("EXAMPLE 9: System Statistics")
    print("=" * 60)
    
    workflows = MultimodalWorkflows()
    
    # Process some content
    items = [
        (b"\x89PNG" + b"img" * 50, ContentType.IMAGE, "img1"),
        (b"RIFF" + b"audio" * 50, ContentType.AUDIO, "audio1"),
        (b"video" * 50, ContentType.VIDEO, "video1")
    ]
    workflows.batch_processing_workflow(items, enable_indexing=True)
    
    # Get statistics
    stats = workflows.get_orchestrator_stats()
    
    print(f"\nSystem statistics:")
    print(f"  Total processed: {stats.get('total_processed', 0)}")
    print(f"  Total stored: {stats.get('total_stored', 0)}")
    print(f"  Total indexed: {stats.get('total_indexed', 0)}")
    print(f"\nBy content type:")
    for content_type, count in stats.get('by_content_type', {}).items():
        print(f"    {content_type.value}: {count}")


def example_10_performance_benchmark():
    """Example 10: Run performance benchmarks."""
    print("\n" + "=" * 60)
    print("EXAMPLE 10: Performance Benchmarks")
    print("=" * 60)
    
    from mayskull.integration import MultimodalBenchmarks
    
    benchmarks = MultimodalBenchmarks()
    
    print("\nRunning quick benchmarks...")
    
    # Run individual benchmarks
    img_result = benchmarks.benchmark_image_processing(num_images=20)
    audio_result = benchmarks.benchmark_audio_processing(num_audio=10)
    
    print(f"\nImage Processing:")
    print(f"  Throughput: {img_result.throughput:.2f} images/sec")
    print(f"  Avg time: {img_result.avg_time_ms:.2f}ms per image")
    
    print(f"\nAudio Processing:")
    print(f"  Throughput: {audio_result.throughput:.2f} files/sec")
    print(f"  Avg time: {audio_result.avg_time_ms:.2f}ms per file")


def run_all_examples():
    """Run all examples."""
    print("\n" + "#" * 60)
    print("# MULTIMODAL SYSTEM USAGE EXAMPLES")
    print("#" * 60)
    
    try:
        example_1_process_image()
        example_2_search_images()
        example_3_audio_transcription()
        example_4_cross_modal_search()
        example_5_video_processing()
        example_6_multimodal_fusion()
        example_7_batch_processing()
        example_8_content_understanding()
        example_9_statistics()
        example_10_performance_benchmark()
        
        print("\n" + "#" * 60)
        print("# ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("#" * 60 + "\n")
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_examples()
