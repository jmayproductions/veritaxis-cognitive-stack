using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using Debug = UnityEngine.Debug;

#if UNITY_EDITOR
namespace UnityTesting.Performance
{
    /// <summary>
    /// Framework for benchmarking performance and collecting metrics.
    /// Provides utilities for measuring execution time, memory, and frame rate.
    /// Usage:
    ///   var benchmark = new PerformanceBenchmark("MyOperation");
    ///   benchmark.Measure(() => MyExpensiveOperation());
    ///   benchmark.AssertPerformance(maxMs: 16.0f);
    /// </summary>
    public class PerformanceBenchmark
    {
        public string Name { get; private set; }
        public List<PerformanceMetrics> Measurements { get; private set; }
        
        private Stopwatch stopwatch;
        private long startMemory;
        private int startFrameCount;
        
        public PerformanceBenchmark(string name)
        {
            Name = name;
            Measurements = new List<PerformanceMetrics>();
            stopwatch = new Stopwatch();
        }
        
        /// <summary>
        /// Measure a synchronous operation.
        /// </summary>
        public PerformanceMetrics Measure(Action operation, int iterations = 1)
        {
            if (operation == null)
            {
                throw new ArgumentNullException(nameof(operation));
            }
            
            // Warm up
            operation();
            GC.Collect();
            GC.WaitForPendingFinalizers();
            
            startMemory = GC.GetTotalMemory(false);
            startFrameCount = Time.frameCount;
            
            stopwatch.Restart();
            
            for (int i = 0; i < iterations; i++)
            {
                operation();
            }
            
            stopwatch.Stop();
            
            long endMemory = GC.GetTotalMemory(false);
            int endFrameCount = Time.frameCount;
            
            var metrics = new PerformanceMetrics
            {
                Name = Name,
                ExecutionTimeMs = stopwatch.Elapsed.TotalMilliseconds / iterations,
                MemoryAllocatedBytes = Math.Max(0, endMemory - startMemory),
                FrameCount = endFrameCount - startFrameCount,
                Iterations = iterations
            };
            
            Measurements.Add(metrics);
            
            Debug.Log($"[PerformanceBenchmark] {Name}:
" +
                      $"  Time: {metrics.ExecutionTimeMs:F3}ms
" +
                      $"  Memory: {metrics.MemoryAllocatedKB:F2}KB
" +
                      $"  Frames: {metrics.FrameCount}");
            
            return metrics;
        }
        
        /// <summary>
        /// Measure an async operation (coroutine).
        /// </summary>
        public IEnumerator MeasureAsync(Func<IEnumerator> operation, Action<PerformanceMetrics> onComplete = null)
        {
            if (operation == null)
            {
                throw new ArgumentNullException(nameof(operation));
            }
            
            GC.Collect();
            GC.WaitForPendingFinalizers();
            yield return null;
            
            startMemory = GC.GetTotalMemory(false);
            startFrameCount = Time.frameCount;
            float startTime = Time.realtimeSinceStartup;
            
            yield return operation();
            
            float endTime = Time.realtimeSinceStartup;
            long endMemory = GC.GetTotalMemory(false);
            int endFrameCount = Time.frameCount;
            
            var metrics = new PerformanceMetrics
            {
                Name = Name,
                ExecutionTimeMs = (endTime - startTime) * 1000f,
                MemoryAllocatedBytes = Math.Max(0, endMemory - startMemory),
                FrameCount = endFrameCount - startFrameCount,
                Iterations = 1
            };
            
            Measurements.Add(metrics);
            
            Debug.Log($"[PerformanceBenchmark] {Name} (Async):
" +
                      $"  Time: {metrics.ExecutionTimeMs:F3}ms
" +
                      $"  Memory: {metrics.MemoryAllocatedKB:F2}KB
" +
                      $"  Frames: {metrics.FrameCount}");
            
            onComplete?.Invoke(metrics);
        }
        
        /// <summary>
        /// Assert that performance meets requirements.
        /// </summary>
        public void AssertPerformance(float? maxMs = null, long? maxMemoryKB = null, int? maxFrames = null)
        {
            if (Measurements.Count == 0)
            {
                Assert.Fail($"No measurements recorded for {Name}");
                return;
            }
            
            var latest = Measurements[Measurements.Count - 1];
            
            if (maxMs.HasValue)
            {
                Assert.That(latest.ExecutionTimeMs, Is.LessThan(maxMs.Value),
                    $"Execution time {latest.ExecutionTimeMs:F3}ms exceeds maximum {maxMs.Value}ms");
            }
            
            if (maxMemoryKB.HasValue)
            {
                Assert.That(latest.MemoryAllocatedKB, Is.LessThan(maxMemoryKB.Value),
                    $"Memory allocation {latest.MemoryAllocatedKB:F2}KB exceeds maximum {maxMemoryKB.Value}KB");
            }
            
            if (maxFrames.HasValue)
            {
                Assert.That(latest.FrameCount, Is.LessThanOrEqualTo(maxFrames.Value),
                    $"Frame count {latest.FrameCount} exceeds maximum {maxFrames.Value}");
            }
        }
        
        /// <summary>
        /// Get average metrics across all measurements.
        /// </summary>
        public PerformanceMetrics GetAverage()
        {
            if (Measurements.Count == 0)
            {
                return new PerformanceMetrics { Name = Name };
            }
            
            double totalTime = 0;
            long totalMemory = 0;
            int totalFrames = 0;
            
            foreach (var m in Measurements)
            {
                totalTime += m.ExecutionTimeMs;
                totalMemory += m.MemoryAllocatedBytes;
                totalFrames += m.FrameCount;
            }
            
            int count = Measurements.Count;
            return new PerformanceMetrics
            {
                Name = $"{Name} (Average)",
                ExecutionTimeMs = totalTime / count,
                MemoryAllocatedBytes = totalMemory / count,
                FrameCount = totalFrames / count,
                Iterations = count
            };
        }
        
        /// <summary>
        /// Compare with a baseline benchmark.
        /// </summary>
        public void CompareToBaseline(PerformanceMetrics baseline, float tolerancePercent = 10f)
        {
            if (Measurements.Count == 0)
            {
                Assert.Fail($"No measurements recorded for {Name}");
                return;
            }
            
            var latest = Measurements[Measurements.Count - 1];
            float timeIncrease = ((float)latest.ExecutionTimeMs / (float)baseline.ExecutionTimeMs - 1f) * 100f;
            
            Assert.That(timeIncrease, Is.LessThan(tolerancePercent),
                $"Performance regression: {timeIncrease:F1}% slower than baseline (tolerance: {tolerancePercent}%)");
        }
    }
    
    /// <summary>
    /// Performance metrics data structure.
    /// </summary>
    public class PerformanceMetrics
    {
        public string Name;
        public double ExecutionTimeMs;
        public long MemoryAllocatedBytes;
        public int FrameCount;
        public int Iterations;
        
        public float MemoryAllocatedKB => MemoryAllocatedBytes / 1024f;
        public float MemoryAllocatedMB => MemoryAllocatedKB / 1024f;
        
        public override string ToString()
        {
            return $"{Name}: {ExecutionTimeMs:F3}ms, {MemoryAllocatedKB:F2}KB, {FrameCount} frames";
        }
    }
}
#endif
