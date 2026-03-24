"""
Performance Benchmarks for Multimodal System

Benchmarks processing speed, memory usage, and scalability.
"""

import time
import psutil
import os
from typing import Dict, List, Any
from dataclasses import dataclass

from mayskull.cognition.multimodal import ContentType
from mayskull.integration.multimodal_orchestrator import MultimodalOrchestrator, WorkflowType
from mayskull.integration.end_to_end_workflows import MultimodalWorkflows


@dataclass
class BenchmarkResult:
    """Result from benchmark."""
    name: str
    total_time_ms: float
    avg_time_ms: float
    throughput: float  # items/second
    memory_mb: float
    success_rate: float


class MultimodalBenchmarks:
    """
    Performance benchmarks for multimodal system.
    
    Measures:
    - Processing speed per modality
    - Memory usage
    - Scalability
    - Search performance
    - Batch processing efficiency
    
    Example:
        benchmarks = MultimodalBenchmarks()
        
        # Run all benchmarks
        results = benchmarks.run_all_benchmarks()
        
        # Print results
        for result in results:
            print(f"{result.name}: {result.avg_time_ms:.2f}ms")
    """
    
    def __init__(self):
        """Initialize benchmarks."""
        self.orchestrator = MultimodalOrchestrator()
        self.workflows = MultimodalWorkflows()
        self.process = psutil.Process(os.getpid())
    
    def benchmark_image_processing(
        self,
        num_images: int = 100,
        image_size: int = 1000
    ) -> BenchmarkResult:
        """
        Benchmark image processing speed.
        
        Args:
            num_images: Number of images to process
            image_size: Size multiplier for images
        
        Returns:
            Benchmark result
        """
        # Get initial memory
        mem_before = self.process.memory_info().rss / 1024 / 1024
        
        # Generate test images
        images = [
            b"\x89PNG\r\n\x1a\n" + b"fake_image_data" * image_size
            for _ in range(num_images)
        ]
        
        # Benchmark processing
        start_time = time.time()
        successes = 0
        
        for image in images:
            try:
                self.orchestrator.process(
                    image,
                    ContentType.IMAGE,
                    WorkflowType.PROCESS,
                    store_memory=False,
                    create_index=False
                )
                successes += 1
            except:
                pass
        
        total_time = (time.time() - start_time) * 1000
        
        # Get final memory
        mem_after = self.process.memory_info().rss / 1024 / 1024
        
        return BenchmarkResult(
            name="image_processing",
            total_time_ms=total_time,
            avg_time_ms=total_time / num_images,
            throughput=num_images / (total_time / 1000),
            memory_mb=mem_after - mem_before,
            success_rate=successes / num_images
        )
    
    def benchmark_audio_processing(
        self,
        num_audio: int = 50,
        audio_size: int = 1000
    ) -> BenchmarkResult:
        """
        Benchmark audio processing speed.
        
        Args:
            num_audio: Number of audio files
            audio_size: Size multiplier
        
        Returns:
            Benchmark result
        """
        mem_before = self.process.memory_info().rss / 1024 / 1024
        
        # Generate test audio
        audio_files = [
            b"RIFF" + b"fake_audio_data" * audio_size
            for _ in range(num_audio)
        ]
        
        # Benchmark
        start_time = time.time()
        successes = 0
        
        for audio in audio_files:
            try:
                self.orchestrator.process(
                    audio,
                    ContentType.AUDIO,
                    WorkflowType.PROCESS,
                    store_memory=False,
                    create_index=False
                )
                successes += 1
            except:
                pass
        
        total_time = (time.time() - start_time) * 1000
        mem_after = self.process.memory_info().rss / 1024 / 1024
        
        return BenchmarkResult(
            name="audio_processing",
            total_time_ms=total_time,
            avg_time_ms=total_time / num_audio,
            throughput=num_audio / (total_time / 1000),
            memory_mb=mem_after - mem_before,
            success_rate=successes / num_audio
        )
    
    def benchmark_video_processing(
        self,
        num_videos: int = 20,
        video_size: int = 1000
    ) -> BenchmarkResult:
        """
        Benchmark video processing speed.
        
        Args:
            num_videos: Number of videos
            video_size: Size multiplier
        
        Returns:
            Benchmark result
        """
        mem_before = self.process.memory_info().rss / 1024 / 1024
        
        # Generate test videos
        videos = [
            b"video_header" + b"fake_video_data" * video_size
            for _ in range(num_videos)
        ]
        
        # Benchmark
        start_time = time.time()
        successes = 0
        
        for video in videos:
            try:
                self.orchestrator.process(
                    video,
                    ContentType.VIDEO,
                    WorkflowType.PROCESS,
                    store_memory=False,
                    create_index=False
                )
                successes += 1
            except:
                pass
        
        total_time = (time.time() - start_time) * 1000
        mem_after = self.process.memory_info().rss / 1024 / 1024
        
        return BenchmarkResult(
            name="video_processing",
            total_time_ms=total_time,
            avg_time_ms=total_time / num_videos,
            throughput=num_videos / (total_time / 1000),
            memory_mb=mem_after - mem_before,
            success_rate=successes / num_videos
        )
    
    def benchmark_indexing_speed(
        self,
        num_documents: int = 100
    ) -> BenchmarkResult:
        """
        Benchmark indexing speed.
        
        Args:
            num_documents: Number of documents to index
        
        Returns:
            Benchmark result
        """
        mem_before = self.process.memory_info().rss / 1024 / 1024
        
        # Generate test documents
        documents = [
            (b"\x89PNG" + b"img" * 100, ContentType.IMAGE)
            for _ in range(num_documents)
        ]
        
        # Benchmark
        start_time = time.time()
        successes = 0
        
        for content, content_type in documents:
            try:
                self.orchestrator.process(
                    content,
                    content_type,
                    store_memory=False,
                    create_index=True
                )
                successes += 1
            except:
                pass
        
        total_time = (time.time() - start_time) * 1000
        mem_after = self.process.memory_info().rss / 1024 / 1024
        
        return BenchmarkResult(
            name="indexing_speed",
            total_time_ms=total_time,
            avg_time_ms=total_time / num_documents,
            throughput=num_documents / (total_time / 1000),
            memory_mb=mem_after - mem_before,
            success_rate=successes / num_documents
        )
    
    def benchmark_search_speed(
        self,
        num_queries: int = 100
    ) -> BenchmarkResult:
        """
        Benchmark search speed.
        
        Args:
            num_queries: Number of search queries
        
        Returns:
            Benchmark result
        """
        # Index some documents first
        for i in range(50):
            self.orchestrator.process(
                b"\x89PNG" + b"img" * 100,
                ContentType.IMAGE,
                create_index=True,
                store_memory=False
            )
        
        mem_before = self.process.memory_info().rss / 1024 / 1024
        
        # Benchmark search
        start_time = time.time()
        successes = 0
        
        for _ in range(num_queries):
            try:
                results = self.orchestrator.search(
                    query_embedding=[0.5] * 768,
                    target_types=[ContentType.IMAGE],
                    top_k=10
                )
                successes += 1
            except:
                pass
        
        total_time = (time.time() - start_time) * 1000
        mem_after = self.process.memory_info().rss / 1024 / 1024
        
        return BenchmarkResult(
            name="search_speed",
            total_time_ms=total_time,
            avg_time_ms=total_time / num_queries,
            throughput=num_queries / (total_time / 1000),
            memory_mb=mem_after - mem_before,
            success_rate=successes / num_queries
        )
    
    def benchmark_batch_processing(
        self,
        batch_size: int = 50
    ) -> BenchmarkResult:
        """
        Benchmark batch processing efficiency.
        
        Args:
            batch_size: Size of batch
        
        Returns:
            Benchmark result
        """
        mem_before = self.process.memory_info().rss / 1024 / 1024
        
        # Generate batch
        batch = [
            (b"\x89PNG" + b"img" * 100, ContentType.IMAGE)
            for _ in range(batch_size)
        ]
        
        # Benchmark
        start_time = time.time()
        
        try:
            results = self.orchestrator.batch_process(batch, WorkflowType.PROCESS)
            successes = len(results)
        except:
            successes = 0
        
        total_time = (time.time() - start_time) * 1000
        mem_after = self.process.memory_info().rss / 1024 / 1024
        
        return BenchmarkResult(
            name="batch_processing",
            total_time_ms=total_time,
            avg_time_ms=total_time / batch_size,
            throughput=batch_size / (total_time / 1000),
            memory_mb=mem_after - mem_before,
            success_rate=successes / batch_size
        )
    
    def benchmark_memory_scaling(
        self,
        max_items: int = 500,
        step: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Benchmark memory usage scaling.
        
        Args:
            max_items: Maximum items to test
            step: Step size
        
        Returns:
            List of memory measurements
        """
        measurements = []
        
        for num_items in range(step, max_items + 1, step):
            # Clear orchestrator
            self.orchestrator = MultimodalOrchestrator()
            
            # Measure initial
            mem_before = self.process.memory_info().rss / 1024 / 1024
            
            # Process items
            for i in range(num_items):
                self.orchestrator.process(
                    b"\x89PNG" + b"img" * 100,
                    ContentType.IMAGE,
                    store_memory=True,
                    create_index=True
                )
            
            # Measure final
            mem_after = self.process.memory_info().rss / 1024 / 1024
            
            measurements.append({
                "num_items": num_items,
                "memory_mb": mem_after - mem_before,
                "memory_per_item_kb": ((mem_after - mem_before) * 1024) / num_items
            })
        
        return measurements
    
    def benchmark_workflow_performance(self) -> Dict[str, BenchmarkResult]:
        """
        Benchmark all workflow types.
        
        Returns:
            Dictionary of workflow benchmark results
        """
        results = {}
        
        # Image collection workflow
        images = [(b"\x89PNG" + b"img" * 100, f"img{i}") for i in range(20)]
        start = time.time()
        self.workflows.image_collection_workflow(images, index_for_search=True)
        time_ms = (time.time() - start) * 1000
        
        results["image_collection"] = BenchmarkResult(
            name="image_collection_workflow",
            total_time_ms=time_ms,
            avg_time_ms=time_ms / len(images),
            throughput=len(images) / (time_ms / 1000),
            memory_mb=0,
            success_rate=1.0
        )
        
        # Audio transcription workflow
        start = time.time()
        self.workflows.audio_transcription_workflow(
            b"RIFF" + b"audio" * 100,
            enable_search=True
        )
        time_ms = (time.time() - start) * 1000
        
        results["audio_transcription"] = BenchmarkResult(
            name="audio_transcription_workflow",
            total_time_ms=time_ms,
            avg_time_ms=time_ms,
            throughput=1 / (time_ms / 1000),
            memory_mb=0,
            success_rate=1.0
        )
        
        # Video summarization workflow
        start = time.time()
        self.workflows.video_summarization_workflow(
            b"video" + b"data" * 100,
            extract_keyframes=True
        )
        time_ms = (time.time() - start) * 1000
        
        results["video_summarization"] = BenchmarkResult(
            name="video_summarization_workflow",
            total_time_ms=time_ms,
            avg_time_ms=time_ms,
            throughput=1 / (time_ms / 1000),
            memory_mb=0,
            success_rate=1.0
        )
        
        return results
    
    def run_all_benchmarks(self) -> List[BenchmarkResult]:
        """
        Run all benchmarks.
        
        Returns:
            List of all benchmark results
        """
        results = []
        
        print("Running image processing benchmark...")
        results.append(self.benchmark_image_processing(num_images=50))
        
        print("Running audio processing benchmark...")
        results.append(self.benchmark_audio_processing(num_audio=30))
        
        print("Running video processing benchmark...")
        results.append(self.benchmark_video_processing(num_videos=10))
        
        print("Running indexing benchmark...")
        results.append(self.benchmark_indexing_speed(num_documents=50))
        
        print("Running search benchmark...")
        results.append(self.benchmark_search_speed(num_queries=50))
        
        print("Running batch processing benchmark...")
        results.append(self.benchmark_batch_processing(batch_size=30))
        
        return results
    
    def print_results(self, results: List[BenchmarkResult]):
        """
        Print benchmark results.
        
        Args:
            results: List of benchmark results
        """
        print("\n" + "=" * 80)
        print("MULTIMODAL SYSTEM PERFORMANCE BENCHMARKS")
        print("=" * 80)
        
        for result in results:
            print(f"\n{result.name.upper()}")
            print("-" * 40)
            print(f"  Total Time:    {result.total_time_ms:>10.2f} ms")
            print(f"  Avg Time:      {result.avg_time_ms:>10.2f} ms")
            print(f"  Throughput:    {result.throughput:>10.2f} items/sec")
            print(f"  Memory:        {result.memory_mb:>10.2f} MB")
            print(f"  Success Rate:  {result.success_rate * 100:>10.1f}%")
        
        print("\n" + "=" * 80)


def run_benchmarks():
    """Run all benchmarks and print results."""
    benchmarks = MultimodalBenchmarks()
    results = benchmarks.run_all_benchmarks()
    benchmarks.print_results(results)
    return results


if __name__ == "__main__":
    run_benchmarks()
